#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def spec(args) -> int:
    from graph_scale_dynamics.operations import dex, zone_bench
    part = dex.read_part(args.dex)
    if args.rebuild:
        part = zone_bench.rebuilt(part, ROOT, sources=[args.source] if args.source else None)
    zones = None
    if args.of_class:
        from tools.dex import register_of
        zones = zone_bench.zones_of_class(register_of(args.dex), args.of_class)
    found = zone_bench.spec_of(part, zone=args.zone, law=args.law, to_n=args.to, source=args.source,
                               central=args.central, zones=zones, of_class=args.of_class, sample=args.sample)
    Path(args.out).write_text(json.dumps(found, indent=1, sort_keys=True, default=str) + "\n", encoding="utf-8")
    laws = f"{len(found['laws'])} law" + ("s" if len(found["laws"]) != 1 else "")
    what = (f"a sample of {laws}" if found.get("sample")
            else f"class {found['class']}, {len(found['zones'])} zones, {laws}" if found.get("class")
            else f"zone {found['zone']}, {laws}" if found.get("zone") else f"law {found['law'][:12]}")
    print(f"{what}: {len(found['jobs'])} runs, {len(found['executions'])} ways of running, "
          f"{found['without_execution']} chains the dex records no execution of; written to {args.out}")
    return 0 if found["jobs"] else 1


def run(args) -> int:
    from graph_scale_dynamics.operations import zone_bench
    held = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    found = zone_bench.run(held, args.engine or ["python"], sizes=args.n or None,
                           how=zone_bench.ON_ITS_BRANCH if args.branch else zone_bench.TODAY)
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    print(zone_bench.words(found))
    for engine, kept in found["engines"].items():
        for result in kept["results"]:
            if result.get("apart"):
                print(f"  {engine} law {result['law'][:12]} N={result['n']:,} seed {result['seed']}: "
                      f"{result['apart'][:3]}")
    return 0 if all(kept["to_the_bit"] == kept["ran"] for kept in found["engines"].values()) else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools/zone_benchmark.py", description="see docs/TOOLS.md")
    sub = parser.add_subparsers(dest="command", required=True)
    made = sub.add_parser("spec", help="a zone's laws (or a named law) and every run the dex records of them, "
                                       "with how each was run: a spec that needs no database")
    made.add_argument("dex")
    made.add_argument("--zone", type=int)
    made.add_argument("--class", dest="of_class", help="every zone of a class the dex's register finds, by its name")
    made.add_argument("--law")
    made.add_argument("--to", type=int, help="the largest size to take")
    made.add_argument("--source", help="only the runs of this source (a folder or bundle the dex names)")
    made.add_argument("--central", action="store_true", help="only the zone's central law")
    made.add_argument("--sample", type=int, help="this many laws, spread evenly over every law the dex records runs of")
    made.add_argument("--rebuild", action="store_true",
                      help="for a dex written before 934: rebuild how each run was made from its study's design in "
                           "this tree, where the campaign is one the design makes; the run's reading checks the rebuild")
    made.add_argument("--out", required=True)
    ran = sub.add_parser("run", help="run a spec's runs again on each engine named and compare every chain with the "
                                     "record, to the bit")
    ran.add_argument("spec")
    ran.add_argument("--engine", action="append", help="python, rust, c or asm; repeat for more than one")
    ran.add_argument("--n", type=int, action="append", help="only this size; repeat for more than one")
    ran.add_argument("--branch", action="store_true",
                     help="run each run to the record's own length on its own branch, no rule deciding where it ends")
    ran.add_argument("--json")
    args = parser.parse_args(argv)
    if args.command == "spec" and args.zone is None and not args.law and not args.of_class and not args.sample:
        parser.error("name a --zone, a --class, a --law or a --sample")
    try:
        return {"spec": spec, "run": run}[args.command](args)
    except ValueError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
