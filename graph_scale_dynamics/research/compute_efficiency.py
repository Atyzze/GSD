from __future__ import annotations





COMPARISON_MIN_ATTEMPTS = 20

COMPARISON_TOLERANCE = 0.10


def _cell_index(rows: list[dict]) -> dict[tuple[int, float], dict]:
    cells: dict[tuple[int, float], dict] = {}
    for row in rows or []:
        n = int(row.get("n") or 0)
        for cell in row.get("by_sweeps_multiplier") or []:
            multiplier = float(cell.get("sweeps_multiplier") or 0.0)
            if n > 0 and multiplier > 0:
                cells[(n, multiplier)] = cell
    return cells


def compare_cost_by_n(baseline: list[dict], candidate: list[dict], *,
                      min_attempts: int = COMPARISON_MIN_ATTEMPTS,
                      tolerance: float = COMPARISON_TOLERANCE) -> dict:
    before, after = _cell_index(baseline), _cell_index(candidate)
    regressions, improvements, unchanged, thin = [], [], [], []

    for key in sorted(before.keys() & after.keys()):
        n, multiplier = key
        old_cell, new_cell = before[key], after[key]
        old_attempts = int(old_cell.get("attempts") or 0)
        new_attempts = int(new_cell.get("attempts") or 0)
        old_median = (old_cell.get("wall_distribution_seconds") or {}).get("median")
        new_median = (new_cell.get("wall_distribution_seconds") or {}).get("median")

        record = {"n": n, "sweeps_multiplier": multiplier,
                  "baseline_attempts": old_attempts, "candidate_attempts": new_attempts,
                  "baseline_median_wall_seconds": old_median,
                  "candidate_median_wall_seconds": new_median}

        if old_median is None or new_median is None or float(old_median) <= 0:
            record["reason"] = "no usable median wall time on one side"
            thin.append(record)
            continue
        if min(old_attempts, new_attempts) < min_attempts:
            record["reason"] = f"fewer than {min_attempts} attempts on one side"
            thin.append(record)
            continue

        change = (float(new_median) - float(old_median)) / float(old_median)
        record["change_fraction"] = change
        if change > tolerance:
            regressions.append(record)
        elif change < -tolerance:
            improvements.append(record)
        else:
            unchanged.append(record)

    return {
        "contract": "gsd-performance-cell-comparison-1",
        "tolerance": tolerance,
        "min_attempts": min_attempts,
        "compared_cells": len(regressions) + len(improvements) + len(unchanged),
        "regressions": regressions,
        "improvements": improvements,
        "unchanged": unchanged,
        "too_thin_to_compare": thin,
        "unmatched_baseline_cells": [{"n": n, "sweeps_multiplier": m}
                                     for n, m in sorted(before.keys() - after.keys())],
        "unmatched_candidate_cells": [{"n": n, "sweeps_multiplier": m}
                                      for n, m in sorted(after.keys() - before.keys())],
        "passed": not regressions,
        "note": (
            "Matched (N, sweeps_multiplier) cells only. Unmatched cells are "
            "reported, never compared: an N bucket mixes sampling regimes and the "
            "mixture moves for scientific reasons, so a per-N comparison reads "
            "that drift as a regression or hides one inside it."
        ),
    }

