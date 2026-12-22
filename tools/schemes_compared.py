#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.observability import conditions as C  # noqa: E402
from graph_scale_dynamics.observability import schemes as S  # noqa: E402
from tools import conditions_reading as R  # noqa: E402

CONTRACT = "gsd-schemes-compared-1"
JUDGE_N, CONFIRM_N = 4096, 16384
SIZES = (64, 256, 1024, 4096, 16384)
HELD_AT_LEAST, SAME_CLASS_AT_LEAST = 0.70, 0.95
CURVES_IN_VERDICT_BEFORE = "gsd-zone-search-5"


def gathered(root: Path) -> dict:
    root = Path(root)
    focus = R.focus_of(root)
    camps = focus.get("campaigns") or {}
    dex_id = (focus.get("dex_check") or {}).get("campaign")
    held = {str(d.get("of")) for d in focus.get("done") or [] if (d.get("search") or {}).get("lines")}
    loaded = R.load(root, [c for c in (dex_id, camps.get("E"), camps.get("S"), camps.get("N")) if c is not None]
                    + sorted(held))
    known = {campaign: {law: {"spec": entry["spec"]} for law, entry in laws.items()} for campaign, laws in loaded.items()}
    for campaign, laws in R.campaign_laws(root, set(loaded)).items():
        for law, entry in laws.items():
            known[campaign].setdefault(law, entry)
    recorded = {law: (entry or {}).get("score") for law, entry in ((focus.get("dex_check") or {}).get("laws") or {}).items()}
    return {"study": str(focus.get("study")), "focus": focus, "loaded": loaded, "dex": loaded.get(str(dex_id)) or {},
            "dex_campaign": str(dex_id), "points": loaded.get(str(camps.get("E"))) or {}, "recorded": recorded,
            "searches": R.searches_of(root, focus, known), "refs": C.references()}


class Readings:
    def __init__(self, refs: dict | None):
        self.refs, self.kept = refs, {}

    def of(self, scheme: str, entry: dict | None, n: int) -> dict | None:
        if not entry:
            return None
        key = (id(entry), S.scheme(scheme)["reader"], int(n))
        if key not in self.kept:
            found = S.conditions(scheme, entry["chains"], int(n), wanted=C.wanted_degree(entry.get("spec")), refs=self.refs)
            self.kept[key] = None if not found else {"conditions": found, "numbers": S.numbers_of(entry["chains"], int(n))}
        return self.kept[key]

    def by_size(self, scheme: str, entry: dict) -> dict[int, dict]:
        out = {}
        for rung in entry["chains"]["rungs"]:
            found = self.of(scheme, entry, int(rung["n"]))
            if found:
                out[int(rung["n"])] = {"conditions": found["conditions"]["starts"], "numbers": found["numbers"]["starts"]}
        return out


def recorded_curves(search: dict, step: dict) -> bool | None:
    if step.get("curves") is not None:
        return bool(step["curves"])
    if str(search.get("contract") or "") < CURVES_IN_VERDICT_BEFORE and step.get("verdict") in (S.ALIKE, S.OTHER):
        return step["verdict"] == S.ALIKE
    return None


def verdict_of(scheme: str, readings: Readings, centre: dict | None, other: dict | None, n: int,
               curves: bool | None = None) -> str | None:
    if S.scheme(scheme)["judge"] == "curves":
        return None if curves is None else S.ALIKE if curves else S.OTHER
    a, b = readings.of(scheme, centre, n), readings.of(scheme, other, n)
    if not a or not b:
        return None
    return S.judged(scheme, a, b)[0]


def steps_reading(scheme: str, found: dict, readings: Readings) -> dict:
    tally: Counter = Counter()
    first_other = []
    points = found["points"]
    for entry in found["searches"]:
        centre = points.get(entry["law"])
        per_line: dict[str, list] = defaultdict(list)
        for step in entry["steps"]:
            if step["verdict"] not in (S.ALIKE, S.OTHER):
                continue
            mine = verdict_of(scheme, readings, centre, points.get(step["law"]) if step["law"] else None, JUDGE_N,
                              recorded_curves(entry["search"], step))
            if mine is None:
                tally["not read"] += 1
                continue
            tally[mine] += 1
            tally["as recorded"] += mine == step["verdict"]
            per_line[step["line"]].append((step["at"], mine))
        for key, steps in per_line.items():
            others = [at for at, mine in steps if mine == S.OTHER]
            first_other.append({"zone": entry["label"], "line": key, "first_other": min(others) if others else None})
    judged = tally[S.ALIKE] + tally[S.OTHER]
    return {"judged": judged, "alike": tally[S.ALIKE], "other": tally[S.OTHER], "not_read": tally["not read"],
            "as_recorded": tally["as recorded"], "lines": len(first_other),
            "lines_with_a_change": sum(1 for line in first_other if line["first_other"] is not None)}


def edges_reading(scheme: str, found: dict, readings: Readings) -> dict:
    rows = []
    points = found["points"]
    for entry in found["searches"]:
        centre = points.get(entry["law"])
        for key, edge in (entry["search"].get("edges") or {}).items():
            lo, hi = points.get(edge.get("lo_law") or entry["law"]), points.get(edge.get("hi_law"))
            curves4 = None if edge.get("held") is None else True
            inside4 = verdict_of(scheme, readings, centre, lo, JUDGE_N, curves4)
            outside4 = verdict_of(scheme, readings, centre, hi, JUDGE_N, None if curves4 is None else False)
            an_edge = None if inside4 is None or outside4 is None else inside4 == S.ALIKE and outside4 == S.OTHER
            held = None
            if an_edge:
                if S.scheme(scheme)["judge"] == "curves":
                    held = edge.get("curves") if edge.get("curves") is not None else edge.get("held")
                else:
                    inside, outside = (verdict_of(scheme, readings, centre, side, CONFIRM_N) for side in (lo, hi))
                    held = None if inside is None or outside is None else inside == S.ALIKE and outside == S.OTHER
            rows.append({"zone": entry["label"], "line": key, "param": edge.get("param"), "an_edge": an_edge, "held": held})
    edges = [row for row in rows if row["an_edge"]]
    read = [row for row in edges if row["held"] is not None]
    held = sum(1 for row in read if row["held"])
    return {"recorded": len(rows), "an_edge_at_4096": len(edges), "read_at_16384": len(read), "held": held,
            "share": round(held / len(read), 3) if read else None, "rows": rows}


def classes_reading(scheme: str, found: dict, readings: Readings) -> dict:
    conds = {law: (readings.of(scheme, entry, JUDGE_N) or {}).get("conditions") for law, entry in found["dex"].items()}
    conds = {law: value for law, value in conds.items() if value}
    families = {law: R.family_of(found["dex"][law]["spec"]) for law in conds if found["dex"][law].get("spec")}
    best = {law: int(found["recorded"].get(law) or 0) for law in conds}
    zones = S.zoned(scheme, conds, families, best)
    roles: Counter = Counter(C.role(c) for c in conds.values())
    largest = sorted(zones["zones"], key=lambda zone: -len(zone["laws"]))[:1]
    return {"laws": len(conds), "roles": {role: roles[role] for role in C.ROLES if roles[role]},
            "classes": len(zones["classes"]), "zones": len(zones["zones"]), "offered": zones["offered"],
            "parked_laws": zones["parked"]["laws"], "alone": zones["alone"],
            "largest_offered": next(([zone["name"], len(zone["laws"])] for zone in sorted(
                zones["zones"], key=lambda z: -len(z["laws"])) if zone["parked"] is None), None),
            "largest": [largest[0]["name"], len(largest[0]["laws"])] if largest else None}


def second_reading(scheme: str, found: dict, readings: Readings) -> dict:
    campaigns = sorted(found["loaded"])
    laws: dict[str, list] = defaultdict(list)
    for campaign in campaigns:
        for law, entry in found["loaded"][campaign].items():
            laws[law].append((campaign, entry))
    pairs = same_class = starts = same_state = 0
    moved = []
    for law, held in laws.items():
        read = [(campaign, readings.of(scheme, entry, JUDGE_N)) for campaign, entry in held]
        numbers = [r["numbers"]["starts"] for _campaign, r in read if r]
        read = [(campaign, r["conditions"]) for campaign, r in read if r]
        if len(read) < 2:
            continue
        a, b = read[0][1], read[1][1]
        b = S.steadied(scheme, dict(b, numbers=numbers[1]), dict(a, numbers=numbers[0]))
        pairs += 1
        ka, kb = S.class_of(scheme, a), S.class_of(scheme, b)
        same_class += ka == kb
        for name in C.compared(a, b):
            starts += 1
            same_state += a["starts"][name]["state"] == b["starts"][name]["state"]
        if ka != kb:
            moved.append([held[0][1].get("code") or law[:12], S.class_name(ka), S.class_name(kb)])
    return {"laws_read_twice": pairs, "same_class": same_class,
            "share": round(same_class / pairs, 3) if pairs else None, "starts": starts, "same_state": same_state,
            "moved": moved[:12]}


def forecast_reading(scheme: str, found: dict, readings: Readings) -> dict:
    refs = found["refs"]
    out: dict[str, dict] = {}
    late_laws = []
    in_force = S.scheme(scheme)["forecaster"]
    for which, laws, target in (("the dex, to 4,096", found["dex"], JUDGE_N), ("the searches' points, to 16,384",
                                                                           found["points"], CONFIRM_N)):
        out[which] = {}
        for by in S.names("forecaster"):
            told: Counter = Counter()
            starts = late = 0
            for law, entry in laws.items():
                by_n = readings.by_size(scheme, entry)
                if target not in by_n:
                    continue
                wanted = C.wanted_degree(entry.get("spec"))
                off = S.late_starts(scheme, by_n, target, by=by, wanted=wanted, refs=refs)
                if off and by == in_force:
                    late_laws.append([entry.get("code") or law[:12], target, off])
                for start in by_n[target]["conditions"]:
                    starts += 1
                    late += start in off
                    told[S.told_from(scheme, by_n, start, target, by=by, wanted=wanted, refs=refs)] += 1
            running, rows = 0, []
            for size in sorted(n for n in told if n is not None):
                running += told[size]
                rows.append([size, running, round(running / starts, 3) if starts else None])
            out[which][by] = {"starts": starts, "told_from_or_before": rows, "never_told": told[None], "late": late,
                              "late_share": round(late / starts, 3) if starts else None}
    return {"by_target": out, "in_force": in_force, "late_laws": len(late_laws),
            "late": sorted(late_laws, key=lambda row: -len(row[2]))[:20]}


def settled_reading(scheme: str, found: dict, readings: Readings) -> dict:
    table: dict[str, Counter] = defaultdict(Counter)
    for entry in found["dex"].values():
        by_n = readings.by_size(scheme, entry)
        if JUDGE_N not in by_n:
            continue
        for start, cell in by_n[JUDGE_N]["conditions"].items():
            since = JUDGE_N
            for size in sorted((n for n in by_n if n < JUDGE_N), reverse=True):
                if (by_n[size]["conditions"].get(start) or {}).get("state") != cell["state"]:
                    break
                since = size
            table[cell["state"]][since] += 1
    return {state: {str(n): table[state][n] for n in sorted(table[state])} for state in C.STATES if table[state]}


def shapes_reading(scheme: str, found: dict, readings: Readings) -> dict | None:
    if S.scheme(scheme)["shaper"] == "none":
        return None
    by_size: dict[int, Counter] = defaultdict(Counter)
    clumped_then: Counter = Counter()
    for entry in found["dex"].values():
        sized = readings.by_size(scheme, entry)
        for n, held in sized.items():
            for start, word in S.shapes(scheme, {"starts": held["numbers"]}).items():
                by_size[n][word or "no edges"] += 1
                if n == 1024 and word == S.CLUMPS and JUDGE_N in sized and start in sized[JUDGE_N]["conditions"]:
                    clumped_then[sized[JUDGE_N]["conditions"][start]["state"]] += 1
    return {"by_size": {str(n): dict(by_size[n]) for n in sorted(by_size)},
            "clumped_at_1024_then_at_4096": dict(clumped_then)}


def scores_reading(scheme: str, found: dict, readings: Readings) -> dict:
    rows = []
    for law, entry in found["dex"].items():
        top = readings.of(scheme, entry, JUDGE_N)
        if not top:
            continue
        below = readings.of(scheme, entry, 1024)
        held = dict(top["conditions"], below=None if not below else {"n": 1024, "states": {
            start: cell["state"] for start, cell in below["conditions"]["starts"].items()}})
        frozen, makes = (S.of("scorer", name)({"recorded": found["recorded"].get(law), "conditions": held}) for name in ("frozen", "makes"))
        rows.append({"code": entry.get("code") or law[:12], "frozen": frozen["score"], "makes": makes["score"], "parts": makes["parts"],
                     "role": C.role(top["conditions"])})
    by_role: dict[str, list] = defaultdict(list)
    for row in rows:
        by_role[row["role"]].append(row["makes"])
    top = sorted(rows, key=lambda row: (-row["makes"], row["code"]))[:10]
    return {"laws": len(rows), "makes_of": S.MAKES_OF,
            "makes_by_role": {role: {"laws": len(values), "least": min(values), "most": max(values),
                                     "zero": sum(1 for v in values if not v)} for role, values in by_role.items()},
            "frozen_27_and_makes_zero": sum(1 for row in rows if (row["frozen"] or 0) >= 27 and not row["makes"]),
            "top": [[row["code"], row["makes"], row["frozen"], row["parts"]] for row in top]}


def compared(root: Path, schemes: list[str] | None = None) -> dict:
    found = gathered(root)
    readings = Readings(found["refs"])
    names = schemes or sorted(S.SCHEMES)
    out = {"contract": CONTRACT, "schemes": S.CONTRACT, "study": found["study"], "searches": len(found["searches"]),
           "bars": {"edges_held_at_least": HELD_AT_LEAST, "same_class_at_least": SAME_CLASS_AT_LEAST}, "by_scheme": {}}
    for name in names:
        held = S.described(name)
        edges = edges_reading(name, found, readings)
        again = second_reading(name, found, readings)
        passes = {"edges": None if edges["share"] is None else edges["share"] >= HELD_AT_LEAST,
                  "class": None if again["share"] is None else again["share"] >= SAME_CLASS_AT_LEAST}
        out["by_scheme"][name] = {"parts": {kind: held["parts"][kind]["name"] for kind in S.KINDS}, "said": held["said"],
                                  "steps": steps_reading(name, found, readings), "edges": edges,
                                  "classes": classes_reading(name, found, readings), "second_reading": again,
                                  "forecast": forecast_reading(name, found, readings),
                                  "settled_from": settled_reading(name, found, readings),
                                  "shapes": shapes_reading(name, found, readings),
                                  "scores": scores_reading(name, found, readings), "passes": passes}
    return out


def render(found: dict) -> str:
    lines = [f"# Study {found['study']} under every scheme ({found['schemes']}), {found['searches']} searches replayed, "
             f"no run", ""]
    head = ("scheme", "judge", "steps alike / other", "as recorded", "edges at 4,096", "held at 16,384",
            "classes", "zones offered", "laws parked", "same class twice")
    lines.append("| " + " | ".join(head) + " |")
    lines.append("|" + "---|" * len(head))
    for name, row in found["by_scheme"].items():
        steps, edges, classes, again = row["steps"], row["edges"], row["classes"], row["second_reading"]
        lines.append("| " + " | ".join(str(x) for x in (
            name, row["parts"]["judge"], f"{steps['alike']} / {steps['other']}", f"{steps['as_recorded']} of {steps['judged']}",
            f"{edges['an_edge_at_4096']} of {edges['recorded']}",
            f"{edges['held']} of {edges['read_at_16384']}" + (f" ({edges['share']:.0%})" if edges["share"] is not None else ""),
            classes["classes"], classes["offered"], classes["parked_laws"],
            f"{again['same_class']} of {again['laws_read_twice']}"
            + (f" ({again['share']:.0%})" if again["share"] is not None else ""))) + " |")
    for name, row in found["by_scheme"].items():
        classes, forecast, scores = row["classes"], row["forecast"], row["scores"]
        lines += ["", f"## {name}: {row['said']}", "",
                  "parts: " + ", ".join(f"{kind} {part}" for kind, part in row["parts"].items()),
                  f"the dex: {classes['laws']} laws, {classes['roles']}; its largest zone offered: {classes['largest_offered']}",
                  f"a law read twice on the same seeds: {row['second_reading']['same_state']} of "
                  f"{row['second_reading']['starts']} starts in the same state; classes that moved: "
                  f"{row['second_reading']['moved'] or 'none'}"]
        for which, cells in forecast["by_target"].items():
            for by, cell in cells.items():
                lines.append(f"told by the {by} forecaster, {which}: {cell['starts']} starts; told from N or before: "
                             + ", ".join(f"{n:,}: {count} ({share:.0%})" for n, count, share in cell["told_from_or_before"])
                             + f"; never told {cell['never_told']}; the size below told it wrong on {cell['late']}"
                             + (f" ({cell['late_share']:.0%})" if cell["late_share"] is not None else ""))
        lines.append(f"late laws by the {forecast['in_force']} forecaster: {forecast['late_laws']}; the first: "
                     + "; ".join(f"{code} at {n:,} ({', '.join(starts)})" for code, n, starts in forecast["late"][:6]))
        lines.append("a start's state at 4,096 held since N: " + "; ".join(
            f"{state}: {cells}" for state, cells in row["settled_from"].items()))
        if row["shapes"]:
            lines.append(f"shapes by size: {row['shapes']['by_size']}")
            lines.append(f"clumped at 1,024, then at 4,096: {row['shapes']['clumped_at_1024_then_at_4096']}")
        lines.append(f"the second score (of {scores['makes_of']:g}) by role: {scores['makes_by_role']}; laws recorded at 27 "
                     f"that make nothing: {scores['frozen_27_and_makes_zero']}")
        lines.append("its top: " + "; ".join(f"{code} {makes:g} (recorded {frozen})" for code, makes, frozen, _parts
                                             in scores["top"][:8]))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/schemes_compared.py: see docs/TOOLS.md")
    parser.add_argument("bundle", type=Path, nargs="?", help="a study bundle, unpacked or its .tar.zst")
    parser.add_argument("--scheme", action="append", help="a scheme to replay; every scheme when left out")
    parser.add_argument("--list", action="store_true", help="the parts and schemes there are")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    if args.list or args.bundle is None:
        print(json.dumps(S.catalogue(), indent=1))
        return 0
    from tools.replay_bundle import study_root
    root = args.bundle if args.bundle.is_dir() else study_root(args.bundle)
    found = compared(root, args.scheme)
    if args.json:
        args.json.write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    print(render(found))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
