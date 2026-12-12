from __future__ import annotations

import math

from graph_scale_dynamics.domain.numeric import finite_number as _number
from graph_scale_dynamics.observability import rung_starts, two_chains

CONTRACT = "gsd-seed-spread-1"
DIGITS = 4
INTENSIVE = ("d_s", "d_V", "d_B", "d_w", "d_v", "d_b", "mean_degree", "final_mean_degree", "giant_fraction",
             "reach")
EXTENSIVE = ("half_volume_radius", "final_edges", "peak_edges", "max_degree", "accepted_moves", "work_units")
TREND_SIZES = 3
LAST_SIZES = 4
FALLS_BELOW = -0.1
TINY = 1e-9


def _short(value: float | None) -> float | None:
    return None if value is None else float(f"{value:.{DIGITS}g}")


def spread(values) -> dict | None:
    kept = [float(v) for v in values if _number(v) is not None]
    if len(kept) < 2:
        return None
    mean = math.fsum(kept) / len(kept)
    s = math.sqrt(math.fsum((v - mean) ** 2 for v in kept) / (len(kept) - 1))
    return {"k": len(kept), "mean": mean, "s": s, "r": s / abs(mean) if mean else None}


def in_errors(s: float | None, errors) -> float | None:
    kept = [float(e) for e in errors if _number(e) is not None and float(e) > TINY]
    if s is None or not kept:
        return None
    return s / math.sqrt(math.fsum(e * e for e in kept) / len(kept))


def of_cell(cell: dict | None) -> list | None:
    if not isinstance(cell, dict):
        return None
    mean, se, k = _number(cell.get("mean")), _number(cell.get("se")), int(cell.get("seeds") or 0)
    if mean is None or se is None or k < 2:
        return None
    s = se * math.sqrt(k)
    return [_short(s), _short(s / abs(mean)) if mean else None, k]


def _sides(summary: dict) -> dict:
    sides = {chain: summary[chain] for chain in two_chains.CHAINS if isinstance(summary.get(chain), dict)}
    sides.update({name: side for name, side in sorted((summary.get("more_given") or {}).items())
                  if isinstance(side, dict)})
    return sides


def of_summary(summary: dict | None) -> dict | None:
    if not isinstance(summary, dict) or summary.get("starts_contract") != rung_starts.CONTRACT:
        return None
    out = {}
    for start, side in _sides(summary).items():
        cells = {key: found for key in rung_starts.PER_START if (found := of_cell(side.get(key))) is not None}
        if cells:
            out[start] = cells
    return out or None


def seeds_apart(spread_of: dict | None, seeds) -> dict | None:
    out = {}
    for start, cells in (spread_of or {}).items():
        apart = {key: cell[2] for key, cell in cells.items() if seeds is None or int(cell[2]) != int(seeds)}
        if apart:
            out[start] = apart
    return out or None


def of_dex_reading(row: dict) -> dict | None:
    seeds = int(row.get("seeds") or 0)
    apart = row.get("spread_seeds") or {}
    out = {}
    for start, cells in (row.get("per_start") or {}).items():
        found = {}
        for key, pair in (cells or {}).items():
            if not isinstance(pair, list) or len(pair) != 2:
                continue
            k = int((apart.get(start) or {}).get(key) or seeds)
            cell = of_cell({"mean": pair[0], "se": pair[1], "seeds": k})
            if cell is not None:
                found[key] = cell
        if found:
            out[start] = found
    return out or None


def trend(points) -> dict | None:
    kept = sorted((int(n), float(v)) for n, v in points if _number(v) is not None and float(v) > TINY and int(n) > 0)
    kept = kept[-LAST_SIZES:]
    if len(kept) < TREND_SIZES:
        return None
    xs, ys = [math.log(n) for n, _ in kept], [math.log(v) for _, v in kept]
    mx, my = math.fsum(xs) / len(xs), math.fsum(ys) / len(ys)
    sxx = math.fsum((x - mx) ** 2 for x in xs)
    slope = math.fsum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / sxx
    return {"sizes": [n for n, _ in kept], "slope": _short(slope),
            "says": "falls" if slope < FALLS_BELOW else ("flat or rises" if slope >= 0 else "falls slowly")}


def read_on(readout: str) -> str:
    return "s" if readout in INTENSIVE else "r"


__all__ = ["CONTRACT", "DIGITS", "EXTENSIVE", "FALLS_BELOW", "INTENSIVE", "LAST_SIZES", "TREND_SIZES", "in_errors",
           "TINY", "of_cell", "of_dex_reading", "of_summary", "read_on", "seeds_apart", "spread", "trend"]
