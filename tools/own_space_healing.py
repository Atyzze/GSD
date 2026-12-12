#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def _criterion(name: str | None = None) -> dict:
    from graph_scale_dynamics.research import own_space_healing as H
    return json.loads((READINGS / (name or H.CRITERION)).read_text(encoding="utf-8"))


def known(args) -> int:
    from graph_scale_dynamics.research import own_space_healing as H
    found = H.known_answers(_criterion(args.criterion), args.engine, sizes=args.n or None, cases=args.case or None)
    Path(args.out).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(f"{len(found['runs'])} runs on {args.engine}: {args.out}")
    return 0


def judge(args) -> int:
    from graph_scale_dynamics.research import own_space_healing as H
    runs = json.loads(Path(args.runs).read_text(encoding="utf-8"))
    found = H.judged(runs, _criterion(args.criterion))
    for name, case in found["cases"].items():
        for check in case["checks"]:
            print(f"{name}: {'holds' if check['holds'] else 'FAILS'}: {check['says'][:90]}")
            for damage, length, word, end in check["words"]:
                print(f"    {damage} at {length} sweeps: {word} (distance {end})")
    print("every check holds" if found["holds"] else "a check fails")
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    return 0 if found["holds"] else 1


def priced(args) -> int:
    from graph_scale_dynamics.research import own_space_healing as H
    rows = H.laws_to_price(Path(args.dex))
    if args.central:
        from graph_scale_dynamics.research import own_space_screen as S
        centres = {centre["law"] for centre in S.centres(S.classed(args.dex)[1])}
        rows = [row for row in rows if row["law"] in centres]
    read_seconds = {int(k): float(v) for k, v in (json.loads(args.read_seconds) if args.read_seconds else {}).items()}
    found = H.price(rows, sizes=tuple(args.size or (4096, 16384)), seeds=args.seeds, read_seconds=read_seconds,
                    probes_at=H.LONG if args.probes_once else None)
    for n, held in sorted(found["sizes"].items()):
        print(f"N={n:,}: {held['laws']} laws, {held['starts']} starts, {held['core_hours']:,} core-hours")
    if args.json:
        Path(args.json).write_text(json.dumps(dict(found, laws=rows), indent=1) + "\n", encoding="utf-8")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools/own_space_healing.py", description="see docs/TOOLS.md")
    sub = parser.add_subparsers(dest="command", required=True)
    made = sub.add_parser("known", help="run the criterion's known answers")
    made.add_argument("--engine", default="rust")
    made.add_argument("--n", type=int, action="append")
    made.add_argument("--case", action="append")
    made.add_argument("--out", required=True)
    made.add_argument("--criterion", help="a criterion's file name in the readings folder (default: the one in force)")
    made = sub.add_parser("judge", help="read the known answers' runs against the committed criterion")
    made.add_argument("runs")
    made.add_argument("--json")
    made.add_argument("--criterion", help="a criterion's file name in the readings folder (default: the one in force)")
    made = sub.add_parser("price", help="the core-hours healing would take on a dex's classed laws")
    made.add_argument("dex")
    made.add_argument("--size", type=int, action="append")
    made.add_argument("--seeds", type=int, default=3)
    made.add_argument("--read-seconds", help='a reading\'s seconds by N, as JSON: {"4096": 6.0}')
    made.add_argument("--central", action="store_true", help="each class's central law alone")
    made.add_argument("--probes-once", action="store_true", help="the probes read at each arm's long end alone")
    made.add_argument("--json")
    args = parser.parse_args(argv)
    try:
        return {"known": known, "judge": judge, "price": priced}[args.command](args)
    except ValueError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
