#!/usr/bin/env python3
from __future__ import annotations

import argparse
import gzip
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CONTRACT = "gsd-first-chunk-prices-1"


def _fit(costs: dict[int, float], n: int, sizes: int, floor: bool) -> float:
    points = [(math.log(m), math.log(costs[m])) for m in (n // 16, n // 4, n)[3 - sizes:] if m in costs and costs[m] > 0]
    if len(points) < 2:
        return 0.0
    mx = sum(x for x, _ in points) / len(points)
    my = sum(y for _, y in points) / len(points)
    spread = sum((x - mx) ** 2 for x, _ in points)
    slope = sum((x - mx) * (y - my) for x, y in points) / spread if spread else 0.0
    return max(0.0, slope) if floor else slope


def _steepest(costs: dict[int, float], n: int) -> float:
    steps = [math.log(costs[m] / costs[m // 4]) / math.log(4) for m in (n, n // 4) if m in costs and m // 4 in costs]
    return max(steps) if steps else 0.0


RULES = {
    "one size below": lambda c, n: 0.0,
    "two sizes, the latest growth": lambda c, n: _fit(c, n, 2, False),
    "three sizes, fitted": lambda c, n: _fit(c, n, 3, False),
    "three sizes, fitted, never below no growth (943)": lambda c, n: _fit(c, n, 3, True),
    "the steepest of the last two": _steepest,
}


def priced_pairs(rows) -> tuple[dict, dict]:
    costs: dict[tuple, dict[int, float]] = {}
    asked: dict[tuple, tuple[float, float]] = {}
    for row in rows:
        facts = row.get("facts_json")
        facts = json.loads(facts) if isinstance(facts, str) else (facts or {})
        chunk = facts.get("first_chunk") or {}
        if not chunk.get("units_a_move") or not chunk.get("from_n") or not row.get("next_n"):
            continue
        if int(row["next_n"]) <= int(chunk["from_n"]):
            continue
        key = (str(row["campaign_id"]), str(row["candidate_id"]))
        costs.setdefault(key, {})[int(chunk["from_n"])] = float(chunk["units_a_move"])
        if chunk.get("predicted") and chunk.get("budget"):
            moves = float(chunk["predicted"]) / (float(chunk["units_a_move"]) * 4.0 ** float(chunk.get("growth") or 0.0))
            asked[(key, int(row["next_n"]))] = (moves, float(chunk["budget"]))
    return costs, asked


def judged(rows) -> dict:
    costs, asked = priced_pairs(rows)
    out = {name: {"pairs": 0, "over_in_fact": 0, "started_and_ran_past": 0, "parked_though_it_fit": 0}
           for name in RULES}
    for (key, following), (moves, budget) in asked.items():
        held, n = costs.get(key) or {}, following // 4
        if following not in held or n not in held:
            continue
        actual = held[following] * moves
        for name, growth in RULES.items():
            fits = held[n] * 4.0 ** growth(held, n) * moves <= budget
            count = out[name]
            count["pairs"] += 1
            count["over_in_fact"] += actual > budget
            count["started_and_ran_past"] += fits and actual > budget
            count["parked_though_it_fit"] += (not fits) and actual <= budget
    return {"contract": CONTRACT, "rules": out}


def rows_of(source: Path):
    path = source
    if path.is_dir():
        found = sorted(path.glob("**/tables/decisions.ndjson.gz"))
        if not found:
            raise SystemExit(f"{source} holds no tables/decisions.ndjson.gz")
        path = found[0]
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if "first_chunk" in line:
                yield json.loads(line)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/first_chunk_prices.py: see docs/TOOLS.md")
    parser.add_argument("source", help="a study bundle's folder, or its tables/decisions.ndjson.gz")
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    found = judged(rows_of(Path(args.source)))
    for name, count in found["rules"].items():
        print(f"{name:50s} {count['pairs']:6d} priced, {count['over_in_fact']:4d} over in fact, "
              f"{count['started_and_ran_past']:4d} started and ran past, {count['parked_though_it_fit']:4d} parked "
              f"though it fit")
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
