#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import certified_census as C  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/certified_census.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle, its .tar.zst or its folder")
    parser.add_argument("--write", help="write the census into the tree's committed readings under this file name")
    args = parser.parse_args(argv)
    found = C.of_bundle(Path(args.bundle))
    if args.write:
        committed.path(args.write).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    for row in found["by_regime_and_n"]:
        print(f"{row['regime']:<17} N={row['n']:>9,}  {row['sizes']:>5} sizes  certified {100 * row['certified']:5.1f}%"
              f"  completed only {100 * row['completed_only']:5.1f}%")
    print(json.dumps(found["classed"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
