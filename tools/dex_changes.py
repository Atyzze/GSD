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
from graph_scale_dynamics.operations import dex_changes as DC  # noqa: E402

CONTRACT = "gsd-dex-changes-reading-1"


def read(path) -> dict:
    part = D.read_part(path)
    return DC.view(part, name=part.get("name"))


def reading(before, after) -> dict:
    return dict(DC.between(read(before), read(after)), reading=CONTRACT, before=str(before), after=str(after))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="What changed between two dexes: laws, zones, sizes read, classes, bytes.")
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    found = reading(args.before, args.after)
    for line in found["words"]:
        print(line)
    for row in found["class_changed"][:20]:
        if row["was"] is not None:
            print(f"  {row['code']}: {row['was']} -> {row['now']}")
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, sort_keys=True, default=str) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
