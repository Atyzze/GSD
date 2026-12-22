#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import range_edges as E  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools/range_edges_reading.py")
    parser.add_argument("bundle", help="a study bundle's folder, or its .tar.zst")
    parser.add_argument("--json", help="write the reading to this file")
    args = parser.parse_args(argv)
    from tools import read_bundle as RB
    found = E.reading(RB.unpacked(Path(args.bundle), RB.scratch_dir("gsd-range-edges-")))
    print(f"study {found['study']}: {found['said']}")
    print("  where the hours go, by part and size (share of all)")
    for part, share in found["split"]["parts"].items():
        sizes = " ".join(f"{int(n):>6,}:{value:5.1%}" for n, value in share["by_n"].items())
        print(f"  {part:>24} {share['all']:6.1%}  {sizes}")
    edges = found["edges"]
    if edges.get("options"):
        print(f"  the edge search: {edges['laws']:,} laws stepped, {edges['read_again']:,} read again at "
              f"N={E.CONFIRM_N:,}; a law to N={E.JUDGE_N:,} {edges['seconds_a_law']['to_judge']} s, at "
              f"N={E.CONFIRM_N:,} {edges['seconds_a_law']['at_confirm']} s")
        for name, option in edges["options"].items():
            print(f"  {name}: {'saves' if option['saves'] >= 0 else 'costs'} {abs(option['saves']):.1%} of all hours"
                  f"{' (a quarter or more)' if option['worth_it'] else ''}; loses {option['loses']}")
    answer = found["responses"]
    print(f"  readings along lines judged alike: {answer['lines']}; by probe {answer['by_probe']}")
    for one in answer["shown"]:
        print(f"    {one['law']} {one['line']} {one['start']} {one['probe']}: {one['centre']} at the centre, "
              f"{one['read']} at {one['at']} ({one['errors']} errors)")
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
