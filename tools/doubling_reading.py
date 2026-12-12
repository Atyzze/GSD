#!/usr/bin/env python3
from __future__ import annotations

import argparse
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.observability import doubling as D  # noqa: E402


def tables_of(path: Path) -> Path | None:
    path = Path(path)
    for found in (path / "tables", *sorted(path.glob("*/tables"))):
        if (found / "chains.ndjson.gz").is_file():
            return found
    return None


def bundle_rows(tables: Path):
    with gzip.open(tables / "chains.ndjson.gz", "rt", encoding="utf-8") as handle:
        for line in handle:
            if '"course": null' in line and '"along": null' in line:
                continue
            if line.strip():
                yield json.loads(line)


def rows_of(path: Path) -> list[dict]:
    tables = tables_of(path)
    if tables is not None:
        return list(bundle_rows(tables))
    from graph_scale_dynamics.operations import dex
    chains = [row for row in dex.read_in(path).get("chains") or [] if row.get("course") or row.get("along")]
    if not any(row.get("course") for row in chains):
        raise ValueError(f"{path}: no chain carries its course (a dex written before 1063 holds none)")
    return chains


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="how far each certified cell moved over its run's last doubling")
    parser.add_argument("source", type=Path, help="an unpacked study bundle, or a dex written from 1063")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    found = D.reading(rows_of(args.source))
    if args.json:
        args.json.write_text(json.dumps(found, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(D.said(found))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
