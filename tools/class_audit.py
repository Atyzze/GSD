#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import class_audit as A  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/class_audit.py: see docs/TOOLS.md")
    parser.add_argument("dex", help="a dex.json")
    parser.add_argument("--table", default=str(ROOT / "calibration" / "seed_table.json"))
    parser.add_argument("--trials", type=int, default=200)
    parser.add_argument("--draws", type=int, default=20)
    parser.add_argument("--orders", type=int, default=30)
    args = parser.parse_args(argv)
    found = A.audit(A.load(args.dex), A.load(args.table), trials=args.trials, draws=args.draws, orders=args.orders)
    print(json.dumps(found, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
