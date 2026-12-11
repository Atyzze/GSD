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
from graph_scale_dynamics.research import compression as K  # noqa: E402


def classed(path) -> dict:
    part = D.read_part(path)
    dex = D.merge([part], science=dict(part.get("science") or {}),
                  made_by={"study": part.get("study"), "folder": "tools/class_rules.py"})
    return D.with_classes(D.with_trails(dex))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools/class_rules.py")
    parser.add_argument("dex", nargs="+", help="a dex (or a study bundle) whose classes are read")
    parser.add_argument("--most", type=int, default=K.MOST_RULES, help="the most rules grown")
    parser.add_argument("--no-starts", action="store_true", help="leave out each start's word")
    parser.add_argument("--one-a-zone", action="store_true",
                        help="read one law of each zone (its central law where classed), so a searched zone's "
                             "points, near copies of one law, count once")
    parser.add_argument("--behaviours", type=int, default=12, help="the behaviours listed, largest first")
    parser.add_argument("--json", help="write every reading to this file")
    args = parser.parse_args(argv)
    found = {}
    for path in args.dex:
        reading = K.reading(classed(path), most=args.most, starts=not args.no_starts, one_a_zone=args.one_a_zone)
        found[D.name_of(path)] = reading
        print(f"{D.name_of(path)}: {reading['said']}")
        for row in reading.get("points") or []:
            if row["rules"] in (1, 2, 4, 8, 12, 16, 24, 32, 48) or row is reading["points"][-1]:
                apart = row.get("held_out_by_zone")
                print(f"  {row['rules']:>3} rules: {row['share']:.1%} of the laws told, {row['held_out']:.1%} held out"
                      + (f", {apart:.1%} held out by zone" if apart is not None else ""))
        merged = reading.get("behaviours")
        if merged:
            print(f"  behaviours: {merged['count']} ({merged['single']} of one), {merged['two_ways']} starts read two ways")
            for row in merged["points"]:
                if row["rules"] in (1, 2, 4, 8, 12, 16, 24, 32, 48) or row is merged["points"][-1]:
                    print(f"  {row['rules']:>3} rules: {row['share']:.1%} of the laws' behaviours told, "
                          f"{row['held_out']:.1%} held out, {row['held_out_by_zone']:.1%} held out by zone")
            for one in merged["behaviours"][:args.behaviours]:
                print(f"  {one['name']:>4} {one['laws']:>4} laws, classes {' '.join(one['classes'])}: "
                      + ", ".join(f"{start} {word}" for start, word in one["words"].items()))
        for branch in reading.get("branches") or []:
            print(f"  {branch['class']:>5} {branch['right']:>4} of {branch['laws']:>4} laws "
                  f"({branch['of_class']:.0%} of its class) by {branch['conditions']} condition(s): {branch['rule']}")
        for start, row in (reading.get("starts") or {}).items():
            ninety = row["needed"]["90%"] or {}
            print(f"  start {start:>10}: {row['words']} words, the most common {row['most_common']:.0%}; "
                  f"90% told by {ninety.get('rules', '-')} rules ({ninety.get('held_out', 0):.0%} held out)")
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, sort_keys=True, default=str) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
