from __future__ import annotations

import collections
import gzip
import json
from pathlib import Path

CONTRACT = "gsd-study-compare-2"
CRITERION = "study_186_criterion_2.json"
DIGITS = 12
RECORD = "study_185_record.json"
DECIDED = ("action", "rule", "next_n", "at_n")
RUNG_IDENTITY = ("analysis_version", "campaign_id", "law", "n", "science", "source", "study", "via")
TABLE = Path("tables") / "decisions.ndjson.gz"


def _order(row: dict) -> str:
    return str(row.get("decision_id") or "")


def _rows(path: Path):
    if not Path(path).is_file():
        return
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def part_of(path, tree) -> dict:
    from graph_scale_dynamics.operations import dex, zone_bench
    return zone_bench.rebuilt(dex.read_part(path), tree)


def own(rows, study: str | None):
    return [row for row in rows or [] if study is None or str(row.get("study")) == str(study)]


def same(a, b, digits: int | None = DIGITS) -> bool:
    import math
    if digits is None or not all(isinstance(v, float) for v in (a, b)):
        return a == b
    return math.isclose(a, b, rel_tol=10.0 ** -digits, abs_tol=10.0 ** -digits)


def chains(new: dict, was: dict, *, new_study: str | None = None, was_study: str | None = None) -> dict:
    from graph_scale_dynamics.operations import zone_bench
    held = {}
    for row in own(was.get("chains"), was_study):
        if row.get("run") and row.get("ran", True):
            held.setdefault((str(row["law"]), int(row["n"]), int(row["seed"]), str(row["chain"]), str(row["run"])), row)
    compared, apart = 0, []
    for row in own(new.get("chains"), new_study):
        key = (str(row["law"]), int(row["n"]), int(row["seed"]), str(row["chain"]), str(row.get("run")))
        if not row.get("run") or not row.get("ran", True) or key not in held:
            continue
        compared += 1
        differ = [name for name in zone_bench.DIGEST
                  if zone_bench.digest(row).get(name) != zone_bench.digest(held[key]).get(name)]
        if differ:
            apart.append({"law": key[0], "n": key[1], "seed": key[2], "start": key[3], "what": differ})
    return {"compared": compared, "same": compared - len(apart), "apart": apart[:40], "apart_count": len(apart)}


def _sources_by_run(part: dict) -> dict[tuple, frozenset]:
    out: dict[tuple, set] = collections.defaultdict(set)
    for row in part.get("chains") or []:
        if row.get("run"):
            out[(str(row["law"]), int(row["n"]), str(row.get("source")), str(row.get("campaign_id")))].add(
                (int(row["seed"]), str(row["run"])))
    return {key: frozenset(value) for key, value in out.items()}


def rungs(new: dict, was: dict, *, new_study: str | None = None, was_study: str | None = None,
          digits: int | None = DIGITS) -> dict:
    runs_new, runs_was = _sources_by_run(new), _sources_by_run(was)
    was_rungs = collections.defaultdict(list)
    for row in own(was.get("rungs"), was_study):
        was_rungs[(str(row["law"]), int(row["n"]))].append(row)
    compared, apart = 0, []
    for row in own(new.get("rungs"), new_study):
        law, n = str(row["law"]), int(row["n"])
        mine = runs_new.get((law, n, str(row.get("source")), str(row.get("campaign_id"))))
        if not mine:
            continue
        alike = [other for other in was_rungs.get((law, n), [])
                 if runs_was.get((law, n, str(other.get("source")), str(other.get("campaign_id")))) == mine
                 and other.get("seeds") == row.get("seeds")
                 and other.get("analysis_version") == row.get("analysis_version")]
        ours = [other for other in alike if (other.get("source"), other.get("campaign_id"))
                == (row.get("source"), row.get("campaign_id"))]
        match = (ours or alike or [None])[0]
        if match is None:
            continue
        compared += 1
        keys = sorted((set(row) & set(match)) - set(RUNG_IDENTITY))
        differ = [key for key in keys if not same(row[key], match[key], digits)]
        if differ:
            apart.append({"law": law, "n": n, "what": differ[:8]})
    return {"compared": compared, "same": compared - len(apart), "apart": apart[:40], "apart_count": len(apart)}


def read_by(part: dict, study: str | None, n: int) -> set[str] | None:
    if study is None:
        return None
    return {str(row["law"]) for row in own(part.get("rungs"), study) if int(row["n"]) == int(n)}


def numbers(new: dict, was: dict, n: int = 4096, *, was_study: str | None = None) -> dict:
    compared, apart = 0, []
    only = read_by(was, was_study, n)
    for law, entry in sorted((new.get("laws") or {}).items()):
        if only is not None and law not in only:
            continue
        mine = entry.get("conditions") or {}
        theirs = ((was.get("laws") or {}).get(law) or {}).get("conditions") or {}
        if int(mine.get("n") or 0) != n or int(theirs.get("n") or 0) != n:
            continue
        for start, held in sorted((theirs.get("numbers") or {}).items()):
            compared += 1
            if (mine.get("numbers") or {}).get(start) != held:
                apart.append({"law": law, "start": start})
    return {"compared": compared, "same": compared - len(apart), "apart": apart[:40], "apart_count": len(apart)}


def words(new: dict, record: dict, *, read_here: set[str] | None = None) -> dict:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.observability import schemes as S
    letters = record["letters"]
    compared, apart, classes, carried = 0, [], 0, 0
    for law, held in sorted((record.get("laws") or {}).items()):
        if read_here is not None and law not in read_here:
            carried += 1
            continue
        found = ((new.get("laws") or {}).get(law) or {}).get("conditions") or {}
        if int(found.get("n") or 0) != int(held.get("n") or 0) or len(found.get("starts") or {}) != len(C.ORDER):
            continue
        compared += 1
        at = "".join(letters.get(str((found["starts"].get(name) or {}).get("state")), "?") for name in C.ORDER)
        above = found.get("above") or {}
        up = ("".join(letters.get(str((above.get("states") or {}).get(name)), "?") for name in C.ORDER)
              if above.get("read") else None)
        name = S.class_name(S.class_of("916", found))
        what = [label for label, mine, theirs in (("words", at, held.get("words")),
                                                  ("above", up, held.get("above") if up is not None else None),
                                                  ("class_916", name, held.get("class_916"))) if mine != theirs]
        classes += name == held.get("class_916")
        if what:
            apart.append({"law": law, "what": what, "here": {"words": at, "above": up, "class_916": name},
                          "record": {k: held.get(k) for k in ("words", "above", "class_916")}})
    return {"compared": compared, "same": compared - len(apart), "classes_916_same": classes,
            "of": len(record.get("laws") or {}), "carried_from_older_builds": carried, "apart": apart[:40],
            "apart_count": len(apart)}


def decisions(new_root: Path, was_root: Path) -> dict:
    from graph_scale_dynamics.decisions.replay import replay
    replayed: dict[tuple, list] = collections.defaultdict(list)
    recorded_was: dict[tuple, list] = collections.defaultdict(list)
    unreplayed = 0
    was_rows = sorted(_rows(Path(was_root) / TABLE), key=_order)
    for row in was_rows:
        key = (str(row.get("campaign_id")), str(row.get("candidate_id")), int(row.get("at_n") or 0))
        recorded_was[key].append({name: row.get(name) for name in DECIDED})
        inputs = row.get("inputs_json")
        if not inputs:
            unreplayed += 1
            replayed[key].append(None)
            continue
        again = replay(json.loads(inputs) if isinstance(inputs, str) else inputs)
        replayed[key].append({name: getattr(again, name) for name in DECIDED})
    mine: dict[tuple, list] = collections.defaultdict(list)
    new_rows = sorted(_rows(Path(new_root) / TABLE), key=_order)
    for row in new_rows:
        mine[(str(row.get("campaign_id")), str(row.get("candidate_id")), int(row.get("at_n") or 0))].append(
            {name: row.get(name) for name in DECIDED})
    compared, apart = 0, []
    for key in sorted(set(mine) & set(replayed)):
        compared += 1
        if mine[key] != replayed[key]:
            apart.append({"campaign_id": key[0], "law": key[1], "at_n": key[2], "here": mine[key],
                          "was": replayed[key]})
    moved = sum(1 for key, held in recorded_was.items() if held != replayed[key])
    return {"compared": compared, "same": compared - len(apart),
            "was_replayed": sum(1 for held in replayed.values() for one in held if one is not None),
            "was_without_inputs": unreplayed, "was_otherwise_on_these_rules": moved, "apart": apart[:40],
            "apart_count": len(apart)}


def zones(new: dict, was: dict) -> dict:
    from graph_scale_dynamics.operations import seed_edges as E
    def keyed(part):
        return {(str((zone.get("class") or {}).get("name")), tuple(zone.get("terms") or [])): zone
                for zone in part.get("zones") or [] if (zone.get("class") or {}).get("name")}
    mine, theirs = keyed(new), keyed(was)
    both = sorted(set(mine) & set(theirs))
    centres = [key for key in both if E.key_of(mine[key]) != E.key_of(theirs[key])]
    edges = E.compare([theirs[key] for key in both], [mine[key] for key in both], n=4096)
    far = [dict(line, zone=zone["zone"]) for zone in edges["zones"] for line in zone["edges"]
           if line["verdict"] not in (E.LAW, E.UNREAD)]
    return {"compared": len(both), "centres_same": len(both) - len(centres),
            "centres_apart": [{"class": key[0], "terms": list(key[1])} for key in centres][:40],
            "edges": edges["counts"], "edges_further": far[:40], "edges_further_count": len(far)}


def compared(new_bundle: Path, new_dex, was_bundle: Path, was_dex, tree, record: dict, *,
             new_study: str | None = "186", was_study: str | None = "185", digits: int | None = DIGITS) -> dict:
    new, was = part_of(new_dex, tree), part_of(was_dex, tree)
    return {"contract": CONTRACT,
            "new": {"dex": new.get("name"), "bundle": Path(new_bundle).name, "study": new_study},
            "was": {"dex": was.get("name"), "bundle": Path(was_bundle).name, "study": was_study}, "digits": digits,
            "P1": chains(new, was, new_study=new_study, was_study=was_study),
            "P2": {"numbers": numbers(new, was, was_study=was_study),
                   "rungs": rungs(new, was, new_study=new_study, was_study=was_study, digits=digits)},
            "P3": words(new, record, read_here=read_by(was, was_study, 4096)),
            "P4": decisions(new_bundle, was_bundle), "P5": zones(new, was)}


def judged(found: dict) -> dict:
    holds = {"P1": found["P1"]["compared"] > 0 and not found["P1"]["apart_count"],
             "P2": (found["P2"]["numbers"]["compared"] + found["P2"]["rungs"]["compared"]) > 0
                   and not found["P2"]["numbers"]["apart_count"] and not found["P2"]["rungs"]["apart_count"],
             "P3": found["P3"]["compared"] > 0 and not found["P3"]["apart_count"],
             "P4": found["P4"]["compared"] > 0 and not found["P4"]["apart_count"],
             "P5": found["P5"]["compared"] > 0 and found["P5"]["centres_same"] == found["P5"]["compared"]
                   and not found["P5"]["edges_further_count"]}
    return dict(found, holds=holds, passes=all(holds.values()), failing=[k for k, v in holds.items() if not v])
