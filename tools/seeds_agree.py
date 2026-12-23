#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import seeds_agree as SA  # noqa: E402
from tools import study_194_reading as S194  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/seeds_agree.py: see docs/TOOLS.md")
    parser.add_argument("log", type=Path, help="a folder's log: its .zip or its folder")
    parser.add_argument("--named", type=int, metavar="N", help="name every split start at this size")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    rows = SA.counted(SA.words(S194.table(args.log, "chains")))
    for row in rows:
        print(f"campaign {row['campaign']} N={row['n']:,}: {row['split']:,} of {row['starts']:,} starts split ({row['split'] / row['starts']:.1%}); of {row['laws']:,} laws with all eight starts "
              f"{row['laws_split']:,} hold one" + (": " + ", ".join(f"{pair} {count}" for pair, count in list(row["between"].items())[:4]) if row["between"] else ""))
        if args.named == row["n"]:
            for law, start, by in row["named"]:
                print(f"  {law[:12]} {start}: " + ", ".join(f"seed {seed} {word}" for seed, word in by.items()))
    if args.json:
        args.json.write_text(json.dumps({"contract": SA.CONTRACT, "said": SA.SAID, "rows": rows}, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
