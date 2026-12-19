#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from graph_scale_dynamics.research import landscape  # noqa: E402


def table(made: dict) -> list[str]:
    out = ["", f"{'N':>9}  {'laws':>5} {'moved':>6}   {'by new seeds alone':>18}   {'starts':>6} {'moved':>6}"]
    for n, at in made["by_n"].items():
        found, chance = at["words"], at["words"]["chance"]
        out.append(f"{int(n):>9,}  {found['laws']:>5} {found['laws_moved']:>6}   {chance['laws_moved']:>9} of {chance['laws']:>5}   "
                   f"{found['starts']:>6} {found['starts_moved']:>6}")
    return out if made["by_n"] else []


def difference_lines(made: dict) -> list[str]:
    found = made.get("difference")
    if not found:
        return []
    code = lambda law: (made.get("codes", {}).get(law) or [law[:12]])[0]
    out = [""]
    out += [f"  in the later dex alone: {one['from'] or one['law'][:12]}, read to N={one['read_to'] or 0:,}, class {one['class']}"
            for one in found["laws_in"]]
    out += [f"  in the earlier dex alone: {one['from'] or one['law'][:12]}, {one['why']}" for one in found["laws_out"]]
    out += [f"  read deeper: {code(one['law'])}, N={one['from'] or 0:,} to N={one['to']:,}" for one in found["deeper"]]
    out += [f"  another class: {code(one['law'])}, {one['was']} to {one['now']}" for one in found["classes"]]
    out += [f"  ends otherwise: {code(one['law'])} at N={one['n']:,} from {one['start']}: {one['was']} to {one['now']}" for one in found["words"]]
    out += [f"  moved: {code(one['law'])} at N={one['n']:,} from {one['start']}, {one['probe']} {one['was'][0]:.4g} ({one['was'][1]:.2g}) "
            f"to {one['now'][0]:.4g} ({one['now'][1]:.2g})" for one in found["numbers"]]
    return out if len(out) > 1 else []


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Did anything change in the landscape between two dexes, before and after a change of the rules?")
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--json", type=Path, help="write the whole comparison here")
    args = parser.parse_args(argv)
    made = landscape.read(args.before, args.after)
    print(made["headline"])
    for line in [*made["lines"], *table(made)]:
        print(line)
    for one in made.get("moved") or []:
        starts = ", ".join(f"{start}: {was or 'at rest'} to {now}" for start, was, now in one["starts"])
        print(f"  {(made['codes'].get(one['law']) or [one['law'][:12]])[0]} at N={one['n']:,}: {starts}")
    for one in made.get("longer") or []:
        starts = ", ".join(f"{start}: {was} to {now}" for start, was, now in one["starts"])
        print(f"  not counted, {one['ran'][0]:,} and {one['ran'][1]:,} moves a node: "
              f"{(made['codes'].get(one['law']) or [one['law'][:12]])[0]} at N={one['n']:,}: {starts}")
    for line in difference_lines(made):
        print(line)
    if args.json:
        args.json.write_text(json.dumps(made, indent=1, default=str), encoding="utf-8")
    return 3 if made["verdict"]["state"] == landscape.BROKEN else 0


if __name__ == "__main__":
    raise SystemExit(main())
