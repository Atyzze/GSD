#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.operations import dex_history as DH  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/dex_history.py: see docs/TOOLS.md")
    parser.add_argument("dex", help="a dex.json, a dex folder or its .tar.zst")
    parser.add_argument("--json", help="write the whole tree here")
    parser.add_argument("--classes", type=int, default=20, help="how many classes to print, in the order they became known")
    args = parser.parse_args(argv)
    found = DH.of_path(Path(args.dex))
    name = Path(args.dex).name
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    laws = found["laws"].values()
    dated = sum(f["dated_by_source"] for f in laws)
    runs = sum(f["runs"] for f in laws)
    print(f"{name}: {len(found['laws'])} laws, {runs} runs from {found['first_utc']} to {found['last_utc']}; "
          f"{runs - dated} runs carry their own time, {dated} are dated by the bundle or dex they came in")
    print(f"{len(found['classes'])} classes, in the order they became known:")
    for name_, utc, count in DH.classes_in_order(found)[:args.classes]:
        print(f"  {utc}  {count:>4} law{'s' if count != 1 else ' '}  {name_}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
