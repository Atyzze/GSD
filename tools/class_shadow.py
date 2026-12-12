#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def loaded(path) -> dict:
    from graph_scale_dynamics.operations import dex as D
    part = D.read_part(path)
    return D.with_trails(D.merge([part], science=dict(part.get("science") or {}),
                                 made_by={"study": part.get("study"), "folder": "tools/class_shadow.py"}))


def main(argv=None) -> int:
    from graph_scale_dynamics.research import class_shadow as S
    parser = argparse.ArgumentParser(prog="tools/class_shadow.py", description="see docs/TOOLS.md")
    parser.add_argument("dex")
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    found = S.read(loaded(args.dex))
    print(f"{found['laws']} laws classed from their readings: {found['classes']} classes as read, "
          f"{found['classes_in_shadow']} in the shadow; {found['laws_with_another']} laws read another dimension on "
          f"{found['starts_another']} starts; {found['laws_moved']} laws change class; "
          f"{found['behaviours']} behaviours as read, {found['behaviours_in_shadow']} in the shadow")
    for why, count in sorted(found["tests"].items(), key=lambda item: -item[1]):
        print(f"  {count:>5} starts: {why}")
    for move in found["moves"][:12]:
        print(f"  {move['laws']:>4}  {move['from']}  ->  {move['to']}")
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
