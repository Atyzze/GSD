#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.observability import course  # noqa: E402
from graph_scale_dynamics.operations import told_ahead  # noqa: E402
from graph_scale_dynamics.research import run_forecast  # noqa: E402
from tools import study_194_reading as S194  # noqa: E402


def runs_of(bundle: Path) -> list[dict]:
    began = {str(row["job_id"]): row.get("started_utc") for row in S194.table(bundle, "runs")}
    out, seen = [], set()
    for row in S194.table(bundle, "chains"):
        key = (row.get("artifact"), row["chain"])
        if not row.get("ran") or key in seen:
            continue
        seen.add(key)
        n = int(row["n"])
        out.append({"candidate_id": str(row["candidate_id"]), "n": n, "seed": int(row["seed"]), "start": str(row["chain"]), "at": str(row["recorded_utc"]),
                    "began": began.get(str(row["job_id"])), "moves": int(row.get("moves") or 0), "moves_a_node": int(row.get("moves") or 0) / n,
                    "accepted_moves": row.get("accepted_moves"), "multiplier": int(row.get("sweeps_multiplier") or 1), "certified": row.get("certified"), "seconds": row.get("seconds"),
                    "edges": int(row.get("final_edges") or 0), "looks": row.get("course") or [], "settled": course.settled(row.get("course") or [], n)})
    return sorted(out, key=lambda run: (run["at"], run["candidate_id"], run["start"], run["seed"]))


def read(runs: list[dict], specs: dict[str, dict]) -> dict:
    ended: dict[tuple[str, str], list[dict]] = {}

    def in_order():
        for run in runs:
            yield run
            ended.setdefault((run["candidate_id"], run["start"]), []).append(run)
    return told_ahead.compared(in_order(), specs.get, lambda law, start: ended.get((law, start)) or [])


def prices(runs: list[dict]) -> dict:
    cells: dict[tuple, list[dict]] = {}
    for run in runs:
        if run["certified"] and run_forecast.price(run):
            cells.setdefault((run["candidate_id"], run["start"], run["n"]), []).append(run)
    ratios: dict[tuple[int, int], list[float]] = {}
    for (law, start, n), held in cells.items():
        below = cells.get((law, start, n // run_forecast.STEP))
        if below:
            at = run_forecast.density(statistics.median(run["edges"] for run in held), n)
            ratios.setdefault((n, at), []).append(statistics.median(map(run_forecast.price, held)) / statistics.median(map(run_forecast.price, below)))
    sizes = sorted({n for n, _at in ratios})
    every = {n: statistics.median(ratio for (size, _at), found in ratios.items() if size == n for ratio in found) for n in sizes}
    bands = range(len(run_forecast.DENSITIES) + 1)
    return {"contract": run_forecast.TABLE_CONTRACT, "densities": list(run_forecast.DENSITIES), "least": run_forecast.LEAST,
            "said": "how many times dearer a move is at a size than at the quarter of it, by the mean degree of the graph: the median over the starts of study 195's laws",
            "growth": {str(n): [round(statistics.median(ratios[(n, at)]) if len(ratios.get((n, at)) or []) >= run_forecast.LEAST else every[n], 3) for at in bands] for n in sizes},
            "cells": {str(n): [len(ratios.get((n, at)) or []) for at in bands] for n in sizes}}


def lines(found: dict) -> list[str]:
    total = sum(held["seconds"] for held in found["by_reason"].values()) or 1.0
    out = [f"{'what the paper says':<34}{'runs':>9}{'moved':>9}{'core hours':>12}{'share':>8}"]
    for reason, held in sorted(found["by_reason"].items(), key=lambda item: -item[1]["seconds"]):
        out.append(f"{reason:<34}{held['runs']:>9,}{held['moved']:>9,}{held['seconds'] / 3600:>12.2f}{held['seconds'] / total:>8.1%}")
    near = found["unlikely"]
    out.append(f"at a finite temperature, odds of any move under 1 in a million: {near['runs']:,} runs, {near['moved']} moved, {near['seconds'] / 3600:.2f} core hours")
    out += [found["said"], f"wrong: {found['wrongs']}"] + [json.dumps(row, sort_keys=True) for row in found["wrong"]]
    out.append(f"{'forecast at N':<16}{'told':>8}{'too short':>11}{'settled told':>14}{'later':>8}{'hours told':>12}{'hours ran':>11}{'typically off':>15}{'9 in 10 within':>16}")
    for n, held in sorted(found["sizes"].items(), key=lambda kv: int(kv[0])):
        out.append(f"{int(n):<16,}{held['runs']:>8,}{held['short']:>11,}{held['settled']:>14,}{held['settled_late']:>8,}{held['told_seconds'] / 3600:>12.1f}{held['ran_seconds'] / 3600:>11.1f}"
                   f"{told_ahead.typical_off(held['off']) or 0:>15}{told_ahead.typical_off(held['off'], 0.9) or 0:>16}")
    for n, held in sorted(found["ends"].items(), key=lambda kv: int(kv[0])):
        out.append(f"could end sooner at N={int(n):,}: {held['short']:,} of {held['runs']:,}, {held['wrong']} wrong, {held['spared_seconds'] / 3600:.1f} of {held['seconds'] / 3600:.1f} core hours")
    out += [found["ends_said"]] + [json.dumps({key: row[key] for key in ("law", "start", "n", "seed")}) for row in found["late"]]
    return out + [f"not told: {', '.join(f'{count:,} {reason}' for reason, count in sorted(found['untold'].items())) or 'none'}"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=told_ahead.SAID)
    parser.add_argument("bundle", type=Path, help="a study bundle, its folder or its .tar.zst")
    parser.add_argument("--json", type=Path)
    parser.add_argument("--prices", type=Path, help="write how a move's price grows from size to size on this bundle")
    args = parser.parse_args(argv)
    runs = runs_of(args.bundle)
    if args.prices:
        args.prices.write_text(json.dumps(prices(runs), indent=1, sort_keys=True) + "\n", encoding="utf-8")
    found = read(runs, {str(row["candidate_id"]): row["spec"] for row in S194.table(args.bundle, "laws") if row.get("spec")})
    if args.json:
        args.json.write_text(json.dumps({key: value for key, value in found.items() if key != "prices"}, indent=1) + "\n", encoding="utf-8")
    print("\n".join(lines(found)))
    return 1 if found["wrongs"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
