#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.operations import law_code
from graph_scale_dynamics.research import film as F
from graph_scale_dynamics.services.worker import engine_rs


def opened(path: Path) -> tuple[list[dict], list[dict]]:
    from graph_scale_dynamics.operations import dex, dex3
    tables = dex.tables_of(path)
    if tables is None:
        raise ValueError(f"{path} is not a dex this build reads: give a dex's folder or its .zip")
    manifest = json.loads(tables[dex3.MANIFEST])
    return dex3.table_rows(tables, manifest, dex3.LAWS), dex3.table_rows(tables, manifest, dex3.CHAIN_RUNS)


def law_of(laws: list[dict], asked: str) -> dict:
    asked = str(asked).strip()
    found = [row for row in laws if law_code.names_law(asked, str(row["law"])) or str(row["law"]).startswith(asked.lower())]
    if len(found) != 1:
        raise ValueError(f"{asked!r} names {len(found)} laws of this dex: give its name as the law page writes it or more of its id")
    return found[0]


def class_number_of(entry: dict) -> int | None:
    classes = entry.get("classes") or []
    number = classes[-1].get("number") if classes and isinstance(classes[-1], dict) else None
    return int(number) if number is not None else None


def record_of(chains: list[dict], law: str, n: int, start: str, seed: int | None) -> dict:
    rows = [row for row in chains if row.get("law") == law and int(row.get("n") or 0) == int(n) and row.get("chain") == start
            and (seed is None or int(row.get("seed") if row.get("seed") is not None else -1) == int(seed))]
    if not rows:
        raise ValueError(f"no chain of this law from the {start} start at N={n}" + (f" on seed {seed}" if seed is not None else "")
                         + " in this dex")
    return max(rows, key=lambda row: (int(row.get("moves") or 0), -int(row.get("seed") or 0)))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=F.SAID)
    parser.add_argument("dex", type=Path)
    parser.add_argument("--law", required=True)
    parser.add_argument("--n", type=int, required=True)
    parser.add_argument("--start", default=F.EMPTY)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--stages", type=int, default=F.STAGES)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    laws, chains = opened(args.dex)
    law = law_of(laws, args.law)
    entry = law.get("entry") or {}
    record = record_of(chains, str(law["law"]), args.n, args.start, args.seed)
    seed = int(record["seed"])
    out = args.out or Path("films") / F.file_name(law_code.name(str(law["law"]), class_number_of(entry)), args.n, args.start, seed)
    try:
        said = F.film(law=str(law["law"]), class_number=class_number_of(entry), spec=entry.get("spec") or {}, start=args.start,
                      n=args.n, seed=seed, record=record, out=out, stages=args.stages, engine=engine_rs)
    except ValueError as refused:
        print(f"refused: {refused}", file=sys.stderr)
        return 2
    print(json.dumps({key: said[key] for key in ("name", "start", "n", "seed", "moves", "stages", "frames", "end", "carried_on")}))
    print(said["film"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
