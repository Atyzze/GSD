#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import study_record as R  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_record.py: see docs/TOOLS.md")
    parser.add_argument("dex", help="a study's dex.json")
    parser.add_argument("--study", required=True, help="the study whose dex it is")
    parser.add_argument("--write", action="store_true", help="write study_<study>_record.json into the tree")
    parser.add_argument("--against", help="a committed record to compare the dex with, word by word")
    args = parser.parse_args(argv)
    if args.against:
        record = json.loads(Path(args.against).read_text(encoding="utf-8"))
        found = R.differences(record, json.loads(Path(args.dex).read_text(encoding="utf-8")))
        print(json.dumps({key: (len(value) if isinstance(value, list) else value) for key, value in found.items()}))
        return 0 if not any(found.values()) else 1
    record = R.written(Path(args.dex), study=args.study)
    if args.write:
        committed.path(f"study_{args.study}_record.json").write_text(json.dumps(record, indent=1) + "\n",
                                                                       encoding="utf-8")
    print(json.dumps(record["counts"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
