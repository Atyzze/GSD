#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import study_compare as SC  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402


def _root(path: Path) -> Path:
    from tools.read_bundle import scratch_dir, unpacked
    path = Path(path)
    return unpacked(path, scratch_dir("gsd-compare-")) if path.is_file() else unpacked(path, path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_compare.py: see docs/TOOLS.md")
    parser.add_argument("bundle", type=Path, help="186's bundle, unpacked or its .tar.zst")
    parser.add_argument("--dex", required=True, help="the dex 186's folder wrote, its folder or .tar.zst")
    parser.add_argument("--was", type=Path, required=True, help="185's bundle, unpacked or its .tar.zst")
    parser.add_argument("--was-dex", required=True, help="dex 185, its folder or .tar.zst")
    parser.add_argument("--study", default="186", help="the runs of the new dex compared: this study's own")
    parser.add_argument("--was-study", default="",
                        help="the runs of the old dex compared: this study's own (none: all of them)")
    parser.add_argument("--digits", type=int, default=SC.DIGITS, help="a rung's floats the same to this many digits")
    parser.add_argument("--json", help="write the whole comparison here")
    args = parser.parse_args(argv)
    record = json.loads(committed.path(SC.RECORD).read_text(encoding="utf-8"))
    found = SC.judged(SC.compared(_root(args.bundle), args.dex, _root(args.was), args.was_dex, ROOT, record,
                                  new_study=args.study or None, was_study=args.was_study or None,
                                  digits=args.digits))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    said = {True: "holds", False: "fails"}
    for name in ("P1", "P3", "P4"):
        print(f"{name} {said[found['holds'][name]]}: {found[name]['same']} of {found[name]['compared']} the same")
    numbers, rungs = found["P2"]["numbers"], found["P2"]["rungs"]
    print(f"P2 {said[found['holds']['P2']]}: {numbers['same']} of {numbers['compared']} starts' numbers at 4,096 and "
          f"{rungs['same']} of {rungs['compared']} rung readings the same")
    print(f"P5 {said[found['holds']['P5']]}: {found['P5']['centres_same']} of {found['P5']['compared']} zones' centres "
          f"the same, {found['P5']['edges_further_count']} edges further than a step")
    return 0 if found["passes"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
