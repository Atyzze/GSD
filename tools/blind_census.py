#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import blind_census as B  # noqa: E402

MEMBERS = ("study.json", "tables/laws.ndjson.gz")


def fetch(path: Path) -> dict[str, bytes]:
    from graph_scale_dynamics.operations import dex as D
    found = D.files(Path(path), MEMBERS)
    missing = [name for name in MEMBERS if name not in found]
    if missing:
        raise ValueError(f"{path} is no study bundle with tables: {', '.join(missing)} missing")
    return found


def reading(path: Path) -> dict:
    found = fetch(path)
    study = json.loads(found["study.json"])
    out = B.census(B.rows(found["tables/laws.ndjson.gz"]), B.blind_campaigns(study))
    out.update(study=str(study.get("study_id")), built_utc=study.get("built_utc"), bundle=Path(path).name)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/blind_census.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle, its .tar.zst or its folder")
    parser.add_argument("--json", help="write the census as JSON here")
    args = parser.parse_args(argv)
    found = reading(Path(args.bundle))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(f"study {found['study']}, {found['bundle']}, built {found['built_utc']}")
    print("\n".join(B.lines(found)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
