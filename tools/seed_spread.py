#!/usr/bin/env python3
from __future__ import annotations

import argparse
import gzip
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

PROBES = ("d_s", "d_v", "d_b", "d_w")
ALONE = ("half_volume_radius",)
METRICS = ("final_mean_degree", "final_edges", "peak_edges", "max_degree", "accepted_moves", "work_units")
CONTRACT = "gsd-seed-spread-reading-1"


def tables_of(path: Path) -> Path:
    path = Path(path)
    for found in (path / "tables", *sorted(path.glob("*/tables"))):
        if (found / "readings.ndjson.gz").is_file():
            return found
    raise ValueError(f"no bundle tables under {path}: unpack the bundle first")


def _rows(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def certified_seeds(tables: Path) -> set:
    return {(str(r["campaign_id"]), str(r["candidate_id"]), int(r["n"]), int(r["seed"]))
            for r in _rows(tables / "chains.ndjson.gz") if r.get("certified") and r.get("seed") is not None}


def gathered(tables: Path, certified: set | None) -> dict:
    groups: dict = {}

    def put(key, readout, value, error=None):
        held = groups.setdefault(key, {}).setdefault(readout, ([], []))
        held[0].append(value)
        held[1].append(error)

    for r in _rows(tables / "readings.ndjson.gz"):
        seed = (str(r["campaign_id"]), str(r["candidate_id"]), int(r["n"]), int(r["seed"]))
        if certified is not None and seed not in certified:
            continue
        key = seed[:3] + (str(r["start"]),)
        for probe in PROBES:
            if r.get(probe) is not None:
                put(key, probe, r[probe], r.get(f"{probe}_se"))
        for readout in ALONE:
            if r.get(readout) is not None:
                put(key, readout, r[readout])
    for r in _rows(tables / "chains.ndjson.gz"):
        if not r.get("ran") or r.get("chain") is None or r.get("n") is None:
            continue
        seed = (str(r["campaign_id"]), str(r["candidate_id"]), int(r["n"]), int(r["seed"]))
        if certified is not None and seed not in certified:
            continue
        for metric in METRICS:
            if r.get(metric) is not None:
                put(seed[:3] + (str(r["chain"]),), metric, r[metric])
    return groups


def spreads(groups: dict) -> list[dict]:
    from graph_scale_dynamics.observability import seed_spread as S
    out = []
    for (campaign, law, n, start), readouts in groups.items():
        for readout, (values, errors) in readouts.items():
            found = S.spread(values)
            if found is None:
                continue
            row = {"campaign_id": campaign, "candidate_id": law, "n": n, "start": start, "readout": readout,
                   "seeds_read": found["k"], "seed_mean": S._short(found["mean"]), "seed_sd": S._short(found["s"]),
                   "seed_sd_relative": S._short(found["r"])}
            if readout in PROBES:
                row["seed_sd_in_errors"] = S._short(S.in_errors(found["s"], errors))
            out.append(row)
    return out


def trends(rows: list[dict]) -> list[dict]:
    from graph_scale_dynamics.observability import seed_spread as S
    best: dict = {}
    for row in rows:
        key = (row["candidate_id"], row["start"], row["readout"], row["n"])
        if key not in best or row["seeds_read"] > best[key]["seeds_read"]:
            best[key] = row
    series: dict = {}
    for (law, start, readout, n), row in best.items():
        on = row["seed_sd"] if S.read_on(readout) == "s" else row["seed_sd_relative"]
        series.setdefault((law, start, readout), []).append((n, on))
    out = []
    for (law, start, readout), points in series.items():
        found = S.trend(points)
        if found is not None:
            out.append({"law": law, "start": start, "readout": readout, "on": S.read_on(readout), **found})
    return out


def summary(rows: list[dict], found: list[dict]) -> dict:
    by_readout: dict = {}
    for t in found:
        by_readout.setdefault(t["readout"], []).append(t)
    readouts = {}
    for readout, held in sorted(by_readout.items()):
        slopes = [t["slope"] for t in held]
        says = {word: sum(1 for t in held if t["says"] == word) for word in ("falls", "falls slowly", "flat or rises")}
        readouts[readout] = {"series": len(held), "on": held[0]["on"], "median_slope": round(statistics.median(slopes), 3),
                             "says": says}
    in_errors: dict = {}
    for row in rows:
        if row.get("seed_sd_in_errors") is not None:
            in_errors.setdefault(row["readout"], {}).setdefault(row["n"], []).append(row["seed_sd_in_errors"])
    errors = {probe: {str(n): {"cells": len(v), "median": round(statistics.median(v), 3)}
                      for n, v in sorted(by_n.items())} for probe, by_n in sorted(in_errors.items())}
    return {"contract": CONTRACT, "cells": len(rows), "series": len(found), "readouts": readouts,
            "probe_spread_in_its_errors": errors}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools/seed_spread.py", description="see docs/TOOLS.md")
    parser.add_argument("bundle", help="an unpacked study bundle (its folder) or its tables folder")
    parser.add_argument("--certified", action="store_true", help="only the seeds certified")
    parser.add_argument("--json", help="write the summary, every trend and its red flags here")
    parser.add_argument("--rows", help="write each law, size, start and readout's spread here (ndjson.gz)")
    args = parser.parse_args(argv)
    try:
        tables = tables_of(Path(args.bundle))
    except ValueError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    rows = spreads(gathered(tables, certified_seeds(tables) if args.certified else None))
    found = trends(rows)
    said = summary(rows, found)
    print(f"{said['cells']:,} cells of a law, size, start and readout read on two seeds or more; "
          f"{said['series']:,} series over three sizes or more")
    for readout, held in said["readouts"].items():
        print(f"  {readout:<18} on {held['on']}: {held['series']:>6,} series, median slope {held['median_slope']:+.3f}; "
              f"falls {held['says']['falls']:,}, falls slowly {held['says']['falls slowly']:,}, "
              f"flat or rises {held['says']['flat or rises']:,}")
    for probe, by_n in said["probe_spread_in_its_errors"].items():
        cells = ", ".join(f"N={int(n):,} {v['median']:.2f} ({v['cells']:,})" for n, v in by_n.items())
        print(f"  {probe} spread over its own error: {cells}")
    if args.json:
        Path(args.json).write_text(json.dumps(dict(said, trends=found), indent=1) + "\n", encoding="utf-8")
    if args.rows:
        with gzip.open(args.rows, "wt", encoding="utf-8") as out:
            for row in rows:
                out.write(json.dumps(row, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
