#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.infrastructure import archives  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/to_zip.py: see docs/TOOLS.md")
    parser.add_argument("archives", nargs="+", type=Path, help="older .tar.zst files: dexes, study bundles, builds")
    parser.add_argument("--into", type=Path, help="the folder the .zip files go to (each one's own where none is named)")
    args = parser.parse_args(argv)
    failed = 0
    for path in args.archives:
        try:
            made = archives.to_zip(path, args.into)
        except (OSError, ValueError) as exc:
            failed += 1
            print(f"{path.name}: not made: {exc}", file=sys.stderr)
            continue
        print(f"{made}: the same files as {path.name}, {path.stat().st_size / 1e6:.1f} MB before, {made.stat().st_size / 1e6:.1f} MB now")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
