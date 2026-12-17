#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.operations import dex as D  # noqa: E402
from graph_scale_dynamics.research import early_gate as G  # noqa: E402

CRITERION = ROOT / "graph_scale_dynamics" / "resources" / "readings" / "study_193_dex_gates_criterion.json"


def dex_of(path: str) -> dict:
    part = D.read_part(Path(path))
    dex = D.merge([part], science=dict(part.get("science") or {}),
                  made_by={"study": part.get("study"), "folder": "tools/early_gate.py"})
    return D.with_classes(D.with_trails(dex))


def rows_of(path: str) -> list[dict]:
    found = Path(path)
    if found.is_dir() and (found / "tables" / "runs.ndjson.gz").exists():
        return G.rows_of_bundle(found)
    return G.rows_of_dex(dex_of(path))


def read_of(path: str) -> tuple[list[dict], list[dict] | None]:
    found = Path(path)
    if found.is_dir() and (found / "tables" / "runs.ndjson.gz").exists():
        return G.rows_of_bundle(found), None
    dex = dex_of(path)
    return G.rows_of_dex(dex), G.classed_laws(dex)


def laws_in(path: str | None) -> set[str]:
    return set() if not path else {str(entry["law"]) for entry in dex_of(path).get("laws") or []}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools/early_gate.py")
    parser.add_argument("read", nargs="+", help="a study bundle's folder (every law's words) or a dex")
    parser.add_argument("--json", help="write every reading to this file")
    parser.add_argument("--criterion", default=str(CRITERION),
                        help="the committed bars of the dex's keys (study_193_dex_gates_criterion.json, G1 to G4)")
    parser.add_argument("--leave-out", default=None,
                        help="a dex whose laws the dex's keys are not judged on (the dex they were found on)")
    args = parser.parse_args(argv)
    criterion = json.loads(Path(args.criterion).read_text(encoding="utf-8")) if Path(args.criterion).exists() else None
    left = laws_in(args.leave_out)
    found = {}
    for path in args.read:
        rows, laws = read_of(path)
        reading = G.reading(rows)
        dex_keys = G.dex_reading([row for row in rows if row["law"] not in left], criterion,
                                 None if laws is None else [law for law in laws if law["law"] not in left])
        dex_keys["left_out"] = len(left)
        found[D.name_of(path)] = dict(reading, dex_keys=dex_keys)
        print(f"{D.name_of(path)}: {reading['said']}")
        for one in reading["settings"]:
            print(f"  {one['key']:>12} {one['hits']:>3} laws {one['agree']:.0%} alike: held {one['held']:>5,} "
                  f"({one['held_share']:.0%}), {one['spared']:.0%} of the hours spared, {one['misses']:>3} missed, "
                  f"{one['hidden_words']} words hidden")
        later = reading.get("deferred") or {}
        if later:
            print(f"  deferring at {later['key']} {later['hits']} {later['agree']:.0%}: {later['held']:,} of {later['laws']:,} "
                  f"laws queued last, {later['hours']:,} core-hours at 4,096 and above; the {later['let_on']:,} let on read "
                  f"{later['sooner_median']:.1%} of the hours sooner (median), {later['sooner_mean']:.1%} (mean)")
            for share, seen in later["read_by"].items():
                print(f"    by {share} of the hours: {seen['now']:.0%} of them read in the study's order, "
                      f"{seen['deferred']:.0%} deferring")
        for miss in reading["chosen"]["missed"]:
            print(f"  missed {miss['law'][:16]}: told {'|'.join(miss['told'])}; read {'|'.join(miss['read'])}")
        print("  the dex's keys, measured only:")
        print(f"  {dex_keys['laws']:,} laws judged, {len(left):,} of the dex left out named by --leave-out")
        for one in dex_keys["settings"]:
            print(f"  {one['key']:>20} {one['hits']:>3} laws {one['agree']:.0%} alike: held {one['held']:>5,} "
                  f"({one['held_share']:.0%}), {one['spared']:.0%} of the hours spared, {one['misses']:>3} missed, "
                  f"{one['grew']:>3} grew; let on {one['let_on']:>4,}, {one['stopped_grew']:>3} of the "
                  f"{one['stopped']:,} it stops grew")
        print("  the twins at 1,024, each pattern: laws, quiet at 4,096, grew, the first grower's place, hours")
        for one in dex_keys["patterns"]:
            print(f"  {'|'.join(one['twins']):>20} {one['laws']:>5,} {one['quiet']:>5,} {one['grew']:>4,} "
                  f"{one['first_grower'] or '-':>5} {one['hours_share']:>6.1%}")
        paper = dex_keys.get("paper")
        if paper:
            print(f"  on paper: {paper['kept']} of {paper['penalised']} classed laws that penalise induced squares keep "
                  f"the triangular lattice; they are {paper['found']} of its {paper['keepers']} keepers")
        kept = dex_keys.get("kept")
        if kept:
            print(f"  kept lattices: {kept['kept_at_1024']} starts on {kept['laws']} laws kept at 1,024; "
                  + "; ".join(f"{seen['kept']} of {seen['read']} kept at {int(size):,}" for size, seen in kept["sizes"].items()))
        for name, verdict in (dex_keys.get("verdicts") or {}).items():
            print(f"  {name} {verdict['verdict']}: {verdict['said']}")
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, sort_keys=True, default=str) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
