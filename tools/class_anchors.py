#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.classes import known_answers as K  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/class_anchors.py: see docs/TOOLS.md")
    parser.add_argument("--table", default=str(ROOT / "calibration" / "seed_table.json"))
    parser.add_argument("--write", action="store_true", help="write the judged reading into the tree")
    args = parser.parse_args(argv)
    criterion = json.loads(committed.path(K.CRITERION).read_text(encoding="utf-8"))
    found = K.judged(json.loads(Path(args.table).read_text(encoding="utf-8")), criterion)
    if args.write:
        committed.path("class_anchors_1_judged.json").write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    for family, held in found["by_family"].items():
        print(f"{family:<40} {held['cells']:>3} cells, {held['read']:>3} read by two probes or more: {held['anchors']}")
    said = {True: "holds", False: "fails"}
    print("; ".join(f"{name} {said[value]} ({found['broken_counts'][name]} cells against it)"
                    for name, value in found["holds"].items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
