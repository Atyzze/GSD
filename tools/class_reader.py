#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.classes import checked as K  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/class_reader.py: see docs/TOOLS.md")
    parser.add_argument("dex", help="a dex.json")
    parser.add_argument("--table", default=str(ROOT / "calibration" / "seed_table.json"))
    parser.add_argument("--orders", type=int, default=30)
    parser.add_argument("--draws", type=int, default=20)
    parser.add_argument("--write", metavar="NAME", help="write the reading into the tree's readings under this name")
    args = parser.parse_args(argv)
    dex = json.loads(Path(args.dex).read_text(encoding="utf-8"))
    found = K.measured(dex, json.loads(Path(args.table).read_text(encoding="utf-8")), orders=args.orders,
                       draws=args.draws)
    found["dex"] = {"made_utc": dex.get("made_utc"), "contract": dex.get("contract"), "zones": len(dex.get("zones") or [])}
    if args.write:
        committed.path(args.write).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in found.items() if key not in ("outcomes", "largest_classes")}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
