#!/usr/bin/env python3
from __future__ import annotations

import argparse
import glob
import gzip
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.observability import conditions as C  # noqa: E402

CONTRACT = "gsd-conditions-reading-1"
MEANS = ("d_s", "d_V", "d_B", "d_w", "reach", "mean_degree", "giant_fraction", "kappa", "triangles_per_node")
JUDGE_N, CONFIRM_N = 4096, 16384
EARLY_SIZES = (64, 256, 1024, 4096)
KINETIC = ("beta", "locality", "swap")
ALIKE, OTHER = "alike", "other"


def _rows(root: Path, name: str):
    path = Path(root) / "tables" / name
    if not path.is_file():
        return
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def _json(value):
    if isinstance(value, str) and value[:1] in "{[":
        return json.loads(value)
    return value if isinstance(value, (dict, list)) else {}


def focus_of(root: Path) -> dict:
    path = Path(root) / "focus.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def campaign_laws(root: Path, campaigns: set[str]) -> dict[str, dict[str, dict]]:
    out: dict[str, dict[str, dict]] = {campaign: {} for campaign in campaigns}
    for row in _rows(root, "laws.ndjson.gz"):
        campaign = str(row.get("campaign_id"))
        if campaign in out:
            out[campaign][str(row["candidate_id"])] = {"code": row.get("code"), "spec": _json(row.get("spec"))}
    return out


def seeds_of(root: Path, campaigns: set[str]) -> dict[tuple, list[dict]]:
    out: dict[tuple, list[dict]] = defaultdict(list)
    for row in _rows(root, "chains.ndjson.gz"):
        campaign = str(row.get("campaign_id"))
        if campaign not in campaigns or not row.get("ran"):
            continue
        edges, accepted = row.get("final_edges"), row.get("accepted_moves")
        moved = None if not edges or accepted is None else float(accepted) / float(edges)
        out[(campaign, str(row["candidate_id"]), str(row["chain"]), int(row["n"]))].append(
            {"moved": moved, "capped": bool(row.get("ended_at_cap")), "seconds": float(row.get("seconds") or 0.0),
             "degree": row.get("final_mean_degree")})
    return out


def _side(cell: dict, seeds: list[dict]) -> dict:
    each = [seed["moved"] for seed in seeds if seed["moved"] is not None]
    side = {key: {"mean": cell.get(key)} for key in MEANS}
    degrees = [float(seed["degree"]) for seed in seeds if isinstance(seed.get("degree"), (int, float))]
    if len(degrees) > 1 and side["mean_degree"]["mean"] is not None:
        mean = sum(degrees) / len(degrees)
        spread = (sum((d - mean) ** 2 for d in degrees) / (len(degrees) - 1)) ** 0.5
        side["mean_degree"]["se"] = spread / len(degrees) ** 0.5
    side["moved"] = {"median": cell.get("moved"), "values": each, "seeds": len(each), "of": len(seeds)}
    side["ended_at_cap"] = {"seeds": sum(1 for seed in seeds if seed["capped"]), "of": len(seeds)}
    return side


def load(root: Path, campaigns: list[str]) -> dict[str, dict[str, dict]]:
    root = Path(root)
    wanted = {str(campaign) for campaign in campaigns if campaign is not None}
    known = campaign_laws(root, wanted)
    seeds = seeds_of(root, wanted)
    out: dict[str, dict[str, dict]] = {}
    for campaign in sorted(wanted):
        reports = sorted(glob.glob(str(root / f"campaign_{campaign}_reports_*" / "28-decision-engine.json")))
        out[campaign] = {}
        if not reports:
            continue
        every = (json.loads(Path(reports[-1]).read_text(encoding="utf-8")).get("body") or {}).get("every_chain") or {}
        columns = every.get("value_columns") or []
        for law, entry in (every.get("laws") or {}).items():
            by_n: dict[int, dict] = defaultdict(dict)
            cost: dict[int, float] = defaultdict(float)
            for start, table in (entry.get("values") or {}).items():
                for row in table:
                    cell = dict(zip(columns, row, strict=True))
                    n = int(cell["n"])
                    found = seeds.get((campaign, law, start, n)) or []
                    by_n[n][start] = _side(cell, found)
                    cost[n] += sum(seed["seconds"] for seed in found)
            rungs = [{"n": n, **{k: v for k, v in by_n[n].items() if k in C.TWINS},
                      "more_given": {k: v for k, v in by_n[n].items() if k not in C.TWINS}} for n in sorted(by_n)]
            held = (known.get(campaign) or {}).get(law) or {}
            out[campaign][law] = {"code": held.get("code"), "spec": held.get("spec") or {}, "chains": {"rungs": rungs},
                                  "seconds": dict(cost)}
    return out


def conditions_of(entry: dict | None, n: int = JUDGE_N, refs: dict | None = None) -> dict | None:
    if not entry:
        return None
    kept = entry.setdefault("_conditions", {})
    if n not in kept:
        kept[n] = C.of_chains(entry["chains"], n, wanted=C.wanted_degree(entry.get("spec")), refs=refs)
    return kept[n]


def family_of(spec: dict) -> str:
    from graph_scale_dynamics.operations import dex_groups
    return dex_groups.family_of(spec)


def grouped(laws: dict[str, dict], recorded: dict[str, int] | None = None, refs: dict | None = None) -> dict:
    found = {law: conditions_of(entry, JUDGE_N, refs) for law, entry in laws.items()}
    found = {law: value for law, value in found.items() if value}
    families = {law: family_of(laws[law]["spec"]) for law in found if laws[law].get("spec")}
    return C.consolidated(found, families, recorded or {})


def classes_reading(laws: dict[str, dict], recorded: dict[str, int] | None = None, refs: dict | None = None) -> dict:
    found = grouped(laws, recorded, refs)
    conds = {law: conditions_of(entry, JUDGE_N, refs) for law, entry in laws.items()}
    roles: Counter = Counter(C.role(c) for c in conds.values() if c)
    thinned = sum(1 for c in conds.values() if c and C.role(c) == C.KEEPS and C.moves_a_kept_lattice(c))
    by_role_classes: Counter = Counter(entry["role"] for entry in found["classes"])
    scores: dict[str, Counter] = defaultdict(Counter)
    for law, c in conds.items():
        if c:
            scores[C.role(c)][int((recorded or {}).get(law) or 0)] += 1
    largest = sorted(found["classes"], key=lambda entry: -entry["laws"])[:8]
    twins_above = sorted(
        ((laws[law].get("code"), name, c["starts"][name]["d"], c["starts"][name]["did"])
         for law, c in conds.items() if c for name in C.TWINS
         if name in c["starts"] and c["starts"][name]["state"] == C.IS_ANOTHER), key=lambda row: str(row[0]))
    return {"laws": len(laws), "read": sum(1 for c in conds.values() if c), "roles": dict(roles),
            "keepers_that_move_a_kept_lattice": thinned, "classes": len(found["classes"]),
            "classes_by_role": dict(by_role_classes), "zones": len(found["zones"]), "offered": found["offered"],
            "parked": found["parked"], "alone": found["alone"],
            "offered_by_role": dict(Counter(z["role"] for z in found["zones"] if z["parked"] is None)),
            "offered_laws": sum(len(z["laws"]) for z in found["zones"] if z["parked"] is None),
            "largest": [[entry["name"], entry["laws"]] for entry in largest],
            "recorded_scores_by_role": {r: sorted(found_scores.items(), reverse=True) for r, found_scores in scores.items()},
            "twins_reading_above_a_line": twins_above, "grouped": found}


def searches_of(root: Path, focus: dict, known: dict[str, dict[str, dict]]) -> list[dict]:
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import zone_search as Z
    held = [d for d in focus.get("done") or [] if (d.get("search") or {}).get("lines")]
    current = focus.get("current") or {}
    if (current.get("search") or {}).get("lines"):
        held.append(current)
    out = []
    for entry in held:
        spec = ((known.get(str(entry["of"])) or {}).get(str(entry["law"])) or {}).get("spec")
        lines = Z.lines_for(spec) if spec else {}
        search = entry["search"]
        steps = []
        for key, line in (search.get("lines") or {}).items():
            for step in (line.get("steps") or {}).values():
                law = step.get("law")
                if law is None and key in lines:
                    child = Z.stepped(spec, tuple(lines[key]["path"]), int(line["sign"]), float(step["at"]))
                    law = None if child is None else dsl.fingerprint(dsl.normalize(child))
                steps.append({"line": key, "param": line.get("param"), "at": float(step["at"]), "law": law,
                              "verdict": step.get("verdict"), "curves": (step.get("curves") or {}).get("alike"),
                              "light": step.get("light") if not isinstance(step.get("light"), dict)
                              else step["light"].get("alike")})
        out.append({"label": entry.get("label"), "law": str(entry["law"]), "of": str(entry["of"]), "stage": entry.get("stage"),
                    "search": search, "steps": steps})
    return out


def kinetic(param: str | None) -> bool:
    return str(param) in KINETIC


def replay(found: list[dict], points: dict[str, dict], refs: dict | None = None) -> dict:
    tally: Counter = Counter()
    by_kind: Counter = Counter()
    lines = []
    other_start: Counter = Counter()
    for entry in found:
        centre = conditions_of(points.get(entry["law"]), JUDGE_N, refs)
        per_line: dict[str, list] = defaultdict(list)
        for step in entry["steps"]:
            if step["verdict"] not in (ALIKE, OTHER):
                tally["bought ahead and never judged"] += 1
                continue
            theirs = conditions_of(points.get(step["law"]), JUDGE_N, refs) if step["law"] else None
            same, _why = C.alike(centre, theirs) if centre and theirs else (None, "")
            if same is None:
                tally["no reading of the centre or the step"] += 1
                continue
            mine = ALIKE if same else OTHER
            tally[(step["verdict"], mine)] += 1
            by_kind[("kinetic" if kinetic(step["param"]) else "coupling", step["verdict"], mine)] += 1
            if step["verdict"] == ALIKE and mine == OTHER:
                for change in C.differing(centre, theirs):
                    other_start["a lattice" if C.lattice(change["start"]) else C.said(change["start"])] += 1
            per_line[step["line"]].append((step["at"], step["verdict"], mine))
        for key, steps in per_line.items():
            line = (entry["search"].get("lines") or {}).get(key) or {}
            steps.sort()
            first_curves = min((at for at, verdict, _mine in steps if verdict == OTHER), default=None)
            first_mine = min((at for at, _verdict, mine in steps if mine == OTHER), default=None)
            lines.append({"zone": entry["label"], "line": key, "steps": len(steps), "curves_first_other": first_curves,
                          "conditions_first_other": first_mine, "edge": [line.get("lo"), line.get("hi")],
                          "kinetic": kinetic(line.get("param"))})
    judged = sum(count for key, count in tally.items() if isinstance(key, tuple))
    where: Counter = Counter()
    for line in lines:
        a, b = line["curves_first_other"], line["conditions_first_other"]
        where["no change by either" if a is None and b is None else "a change by the curves only" if b is None
              else "a change by the conditions only" if a is None else "the same step" if a == b
              else "the conditions' first change nearer the centre" if b < a else "the curves' first change nearer the centre"] += 1
    return {"searches": len(found), "steps": sum(len(entry["steps"]) for entry in found), "judged": judged,
            "agree": tally[(ALIKE, ALIKE)] + tally[(OTHER, OTHER)],
            "curves_alike_conditions_other": tally[(ALIKE, OTHER)], "curves_other_conditions_alike": tally[(OTHER, ALIKE)],
            "not_judged": {k: v for k, v in tally.items() if not isinstance(k, tuple)},
            "by_kind": {" ".join(key): count for key, count in sorted(by_kind.items())},
            "the_start_that_differs_where_the_curves_say_alike": dict(other_start),
            "lines": lines, "lines_by_where_the_first_change_falls": dict(where)}


def edges_reading(found: list[dict], points: dict[str, dict], refs: dict | None = None) -> dict:
    rows = []
    across: Counter = Counter()
    for entry in found:
        centre4, centre16 = (conditions_of(points.get(entry["law"]), n, refs) for n in (JUDGE_N, CONFIRM_N))
        for edge in (entry["search"].get("edges") or {}).values():
            lo, hi = points.get(edge.get("lo_law") or entry["law"]), points.get(edge.get("hi_law"))
            lo4, hi4 = conditions_of(lo, JUDGE_N, refs), conditions_of(hi, JUDGE_N, refs)
            lo16, hi16 = conditions_of(lo, CONFIRM_N, refs), conditions_of(hi, CONFIRM_N, refs)
            at4 = None if not lo4 or not hi4 else not C.alike(lo4, hi4)[0]
            still = None if not lo16 or not hi16 else not C.alike(lo16, hi16)[0]
            held = None
            if centre16 and lo16 and hi16:
                held = bool(C.alike(centre16, lo16)[0]) and C.alike(centre16, hi16)[0] is False
            centre_edge = None if not centre4 or not lo4 or not hi4 else (
                bool(C.alike(centre4, lo4)[0]) and C.alike(centre4, hi4)[0] is False)
            rows.append({"zone": entry["label"], "param": edge.get("param"), "curves_held": edge.get("held"),
                         "conditions_edge_at_4096": at4, "centre_edge_at_4096": centre_edge,
                         "change_still_at_16384": still, "conditions_held": held})
            if at4:
                for change in C.differing(lo4, hi4):
                    across[("a lattice" if C.lattice(change["start"]) else C.said(change["start"]),
                            change["was"], change["now"])] += 1
    yes = [row for row in rows if row["conditions_edge_at_4096"]]
    no = [row for row in rows if row["conditions_edge_at_4096"] is False]
    by_param: dict[str, list[int]] = {}
    for row in rows:
        cell = by_param.setdefault(str(row["param"]), [0, 0, 0, 0])
        cell[0] += 1
        cell[1] += bool(row["curves_held"])
        cell[2] += bool(row["conditions_edge_at_4096"])
        cell[3] += bool(row["conditions_held"])
    coupling = [row for row in yes if not kinetic(row["param"])]
    return {"edges": len(rows), "curves_held": sum(1 for row in rows if row["curves_held"]),
            "a_condition_changes": {"edges": len(yes), "curves_held": sum(1 for row in yes if row["curves_held"]),
                                    "change_still_at_16384": sum(1 for row in yes if row["change_still_at_16384"]),
                                    "conditions_held": sum(1 for row in yes if row["conditions_held"]),
                                    "read_at_16384": sum(1 for row in yes if row["conditions_held"] is not None)},
            "no_condition_changes": {"edges": len(no), "curves_held": sum(1 for row in no if row["curves_held"])},
            "on_a_coupling": {"edges": len(coupling), "conditions_held": sum(1 for row in coupling if row["conditions_held"]),
                              "read_at_16384": sum(1 for row in coupling if row["conditions_held"] is not None)},
            "by_parameter": {param: {"edges": cell[0], "curves_held": cell[1], "a_condition_changes": cell[2],
                                     "conditions_held": cell[3]} for param, cell in sorted(by_param.items())},
            "what_changes": [[*key, count] for key, count in across.most_common(8)], "rows": rows}


def early_reading(sets: list[dict[str, dict]], refs: dict | None = None) -> dict:
    cells = []
    laws: Counter = Counter()
    for laws_of in sets:
        for entry in laws_of.values():
            now = conditions_of(entry, JUDGE_N, refs)
            if not now:
                continue
            by_n = {int(r["n"]): C.sides_of(r) for r in entry["chains"]["rungs"]}
            early = False
            for name, cell in now["starts"].items():
                if not C.lattice(name) or cell["did"] == C.UNREAD:
                    continue
                untouched = {n: C.untouched((by_n.get(n) or {}).get(name)) for n in EARLY_SIZES if n in by_n}
                cells.append((C.kept(cell), cell["did"] == C.UNTOUCHED, untouched, name))
                early = early or bool(untouched.get(C.EARLY_N))
            laws[("some lattice untouched at 1,024" if early else "none untouched at 1,024",
                  "keeper" if C.role(now) == C.KEEPS else "other")] += 1
    rows = []
    for n in EARLY_SIZES:
        zero = [cell for cell in cells if cell[2].get(n)]
        rows.append({"n": n, "untouched_there": len(zero), "kept_at_4096": sum(1 for cell in zero if cell[0]),
                     "untouched_at_4096": sum(1 for cell in zero if cell[1]),
                     "by_lattice": dict(Counter(cell[3] for cell in zero))})
    return {"lattice_starts": len(cells), "kept": sum(1 for cell in cells if cell[0]),
            "untouched": sum(1 for cell in cells if cell[1]), "by_size": rows,
            "laws": {" / ".join(key): count for key, count in sorted(laws.items())}}


def deeper_reading(points: dict[str, dict], refs: dict | None = None) -> dict:
    pairs: Counter = Counter()
    twins = []
    for entry in points.values():
        a, b = conditions_of(entry, JUDGE_N, refs), conditions_of(entry, CONFIRM_N, refs)
        if not a or not b:
            continue
        for name in C.compared(a, b):
            x, y = a["starts"][name], b["starts"][name]
            if C.lattice(name):
                pairs[("untouched" if x["did"] == C.UNTOUCHED else x["state"],
                       "untouched" if y["did"] == C.UNTOUCHED else y["state"])] += 1
            elif x["state"] == C.IS_ANOTHER:
                twins.append({"code": entry.get("code"), "start": C.said(name), "at_4096": [x["did"], x["d"]],
                              "at_16384": [y["did"], y["state"], y["d"]]})
    out: dict[str, dict] = defaultdict(dict)
    for (first, then), count in sorted(pairs.items(), key=lambda kv: -kv[1]):
        out[first][then] = count
    return {"lattice_starts_from_4096_to_16384": dict(out), "twins_reading_above_a_line_at_4096": twins}


def time_reading(focus: dict, points: dict[str, dict], refs: dict | None = None) -> dict:
    spent: Counter = Counter()
    zones: Counter = Counter()
    for zone in focus.get("zones") or []:
        found = conditions_of(points.get(str(zone.get("centre"))), JUDGE_N, refs)
        which = "not read" if not found else C.role(found)
        spent[which] += float((zone.get("cost") or {}).get("core_hours") or 0.0)
        zones[which] += 1
    kinds = {str(z.get("label")): (C.role(found) if (found := conditions_of(points.get(str(z.get("centre"))), JUDGE_N, refs))
                                   else "not read") for z in focus.get("zones") or []}
    waiting: Counter = Counter(kinds.get(str(p.get("by", "")).replace("zone ", ""), "not a zone's") for p in focus.get("pushed") or [])
    pushed = [{"label": d.get("label"), "by": d.get("by"), "role": kinds.get(str(d.get("by", "")).replace("zone ", "")),
               "since": d.get("since"), "ended": d.get("ended_utc"), "at_n": d.get("at_n"), "rule": d.get("rule")}
              for d in focus.get("pushed_done") or []]
    return {"zones_by_the_centre_s_role": dict(zones),
            "core_hours_by_the_centre_s_role": {k: round(v, 1) for k, v in spent.most_common()},
            "push_list_by_the_zone_s_role": dict(waiting), "pushed": pushed}


def read(root: Path) -> dict:
    root = Path(root)
    focus = focus_of(root)
    camps = focus.get("campaigns") or {}
    dex_id = (focus.get("dex_check") or {}).get("campaign")
    wanted = [dex_id, camps.get("E"), camps.get("S"), camps.get("N")]
    held = {str(d.get("of")) for d in focus.get("done") or [] if (d.get("search") or {}).get("lines")}
    loaded = load(root, [c for c in wanted if c is not None] + sorted(held))
    refs = C.references()
    dex = loaded.get(str(dex_id)) or {}
    points = loaded.get(str(camps.get("E"))) or {}
    recorded = {law: int((entry or {}).get("score") or 0) for law, entry in ((focus.get("dex_check") or {}).get("laws") or {}).items()}
    known = {campaign: {law: {"spec": entry["spec"]} for law, entry in laws.items()} for campaign, laws in loaded.items()}
    for campaign, laws in campaign_laws(root, set(loaded)).items():
        for law, entry in laws.items():
            known[campaign].setdefault(law, entry)
    found = searches_of(root, focus, known)
    control = [{"code": entry.get("code"), "class": C.class_name(C.class_of(c)), "said": C.words(c)}
               for entry in (loaded.get(str(camps.get("S"))) or {}).values() if (c := conditions_of(entry, JUDGE_N, refs))]
    return {"contract": CONTRACT, "conditions": C.CONTRACT, "study": str(focus.get("study")), "rule": C.rule(),
            "dex": classes_reading(dex, recorded, refs), "points": classes_reading(points, None, refs),
            "seeds_campaign": control, "replay": replay(found, points, refs), "edges": edges_reading(found, points, refs),
            "early": early_reading([dex, points], refs), "deeper": deeper_reading(points, refs),
            "time": time_reading(focus, points, refs)}


def render(found: dict) -> str:
    dex, points, again, edges, early = found["dex"], found["points"], found["replay"], found["edges"], found["early"]
    said = C.ROLE_WORDS
    lines = [f"# Study {found['study']} by the conditions of its starts ({found['conditions']})", "",
             "## 1. The dex by class, at N=4,096",
             f"{dex['read']} of {dex['laws']} laws read; " + "; ".join(
                 f"{said[r]}: {dex['roles'].get(r, 0)}" for r in C.ROLES if dex["roles"].get(r)),
             f"of the keepers, {dex['keepers_that_move_a_kept_lattice']} move a lattice they keep",
             f"{dex['classes']} classes: " + "; ".join(f"{said[r]}: {n}" for r, n in dex["classes_by_role"].items()),
             "largest: " + "; ".join(f"{name}: {n}" for name, n in dex["largest"]),
             f"{dex['zones']} zones (a class inside a term set); {dex['offered']} offered to the search holding "
             f"{dex['offered_laws']} laws ({dex['offered_by_role']}); parked: {dex['parked']}",
             "recorded score by role: " + "; ".join(f"{said[r]}: {rows}" for r, rows in dex["recorded_scores_by_role"].items()),
             f"twins reading above a line: {dex['twins_reading_above_a_line'] or 'none'}",
             f"the searches' {points['read']} points: " + "; ".join(
                 f"{said[r]}: {points['roles'].get(r, 0)}" for r in C.ROLES if points["roles"].get(r)),
             f"twins reading above a line among them: {points['twins_reading_above_a_line'] or 'none'}",
             "the seeds campaign's laws: " + ("; ".join(f"{row['code']}: {row['class']}" for row in found["seeds_campaign"])
                                              or "none read"), "",
             "## 2. Every step judged again by the conditions of all eight starts",
             f"{again['judged']} of {again['steps']} steps judged by both ({again['not_judged']}): they agree on "
             f"{again['agree']}; the curves alike and the conditions other {again['curves_alike_conditions_other']}; the "
             f"curves other and the conditions alike {again['curves_other_conditions_alike']}",
             f"by the line's kind: {again['by_kind']}",
             f"where the curves say alike and a start's condition differs, the start: "
             f"{again['the_start_that_differs_where_the_curves_say_alike']}",
             f"each line's first change, {len(again['lines'])} lines: {again['lines_by_where_the_first_change_falls']}", "",
             "## 3. The edges",
             f"{edges['edges']} found at N=4,096 by the curves, {edges['curves_held']} held by them at 16,384",
             f"a start's condition changes across {edges['a_condition_changes']['edges']}: the change is still there at 16,384 "
             f"on {edges['a_condition_changes']['change_still_at_16384']}, the inside like the centre and the outside "
             f"not on {edges['a_condition_changes']['conditions_held']} of {edges['a_condition_changes']['read_at_16384']} "
             f"read there; the curves held {edges['a_condition_changes']['curves_held']} of them",
             f"of those on a coupling: {edges['on_a_coupling']['conditions_held']} of "
             f"{edges['on_a_coupling']['read_at_16384']} held by the conditions",
             f"no condition changes across {edges['no_condition_changes']['edges']}; the curves held "
             f"{edges['no_condition_changes']['curves_held']} of them",
             f"by parameter: {edges['by_parameter']}", f"what changes: {edges['what_changes']}", "",
             "## 4. A kept lattice told early",
             f"{early['lattice_starts']} lattice starts read at N=4,096: {early['kept']} kept, {early['untouched']} untouched"]
    for row in early["by_size"]:
        lines.append(f"untouched at N={row['n']:,}: {row['untouched_there']}; kept at 4,096: {row['kept_at_4096']}; "
                     f"untouched at 4,096: {row['untouched_at_4096']}; {row['by_lattice']}")
    lines += [f"laws: {early['laws']}", "",
              "## 5. From 4,096 to 16,384", f"{found['deeper']['lattice_starts_from_4096_to_16384']}",
              f"twins reading above a line at 4,096: {found['deeper']['twins_reading_above_a_line_at_4096'] or 'none'}", "",
              "## 6. Where the search's time went, and the push list",
              f"zones by their centre's role: {found['time']['zones_by_the_centre_s_role']}; core-hours: "
              f"{found['time']['core_hours_by_the_centre_s_role']}",
              f"central laws waiting for the push, by their zone's role: {found['time']['push_list_by_the_zone_s_role']}",
              f"pushed: {found['time']['pushed']}"]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/conditions_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", type=Path, help="a study bundle, unpacked or its .tar.zst")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    from tools.replay_bundle import study_root
    root = args.bundle if args.bundle.is_dir() else study_root(args.bundle)
    found = read(root)
    if args.json:
        args.json.write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    print(render(found))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
