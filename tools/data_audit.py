#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from graph_scale_dynamics.research import data_audit as A  # noqa: E402


def folder(path: str | None, prefix: str) -> Path | None:
    if path is None:
        return None
    from read_bundle import scratch_dir, unpacked
    found = Path(path)
    return unpacked(found, scratch_dir(prefix)) if found.is_file() else found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/data_audit.py: see docs/TOOLS.md")
    parser.add_argument("--bundle", help="a study bundle, a folder or its archive")
    parser.add_argument("--dex", help="a dex folder (dex.json and its tables) or its archive")
    args = parser.parse_args(argv)
    if not args.bundle and not args.dex:
        parser.error("name a bundle, a dex or both")
    print(json.dumps(A.audit(folder(args.bundle, "gsd-data-audit-"), folder(args.dex, "gsd-data-audit-dex-")),
                     indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
