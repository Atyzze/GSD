from __future__ import annotations

import math
import statistics


def finite_size_fit(rows: list[dict], channel: str) -> dict | None:
    points = [(float(row["n"]), float(row["channels"][channel]["measured"]))
              for row in rows if channel in row["channels"]
              and row["channels"][channel].get("measured") is not None]
    if len(points) < 4:
        return None
    points.sort()
    n_values = [p[0] for p in points]
    d_values = [p[1] for p in points]
    best = None
    for step in range(1, 61):
        omega = step * 0.05
        x = [n ** (-omega) for n in n_values]
        mean_x = sum(x) / len(x)
        mean_d = sum(d_values) / len(d_values)
        sxx = sum((xi - mean_x) ** 2 for xi in x)
        if sxx <= 1e-18:
            continue
        a = sum((xi - mean_x) * (di - mean_d) for xi, di in zip(x, d_values, strict=True)) / sxx
        d_star = mean_d - a * mean_x
        rss = sum((di - (d_star + a * xi)) ** 2 for xi, di in zip(x, d_values, strict=True))
        if best is None or rss < best["rss"]:
            best = {"d_star": d_star, "a": a, "omega": omega, "rss": rss}
    if best is None:
        return None
    theory = rows[0]["channels"][channel].get("theory")
    spread = math.sqrt(best["rss"] / len(points))
    at_bound = best["omega"] >= 2.99 or best["omega"] <= 0.051
    return {
        "d_star": round(best["d_star"], 4),
        "omega": None if at_bound else round(best["omega"], 2),
        "correction_amplitude": None if at_bound else round(best["a"], 4),
        "omega_unresolved": at_bound,
        "residual_rms": round(spread, 4),
        "points": len(points),
        "theory": theory,
        "asymptote_gap": (round(best["d_star"] - float(theory), 4) if theory is not None else None),
        "contracting": bool(not at_bound and best["omega"] > 0),
    }


def ladder_trend(rows: list[dict], channel: str) -> str | None:
    drifts = [(row["n"], row["channels"][channel]["drift"]) for row in rows
              if channel in row["channels"] and row["channels"][channel]["drift"] is not None]
    if len(drifts) < 4:
        return None
    drifts.sort()
    half = len(drifts) // 2
    early = statistics.median(d for _, d in drifts[:half])
    late = statistics.median(d for _, d in drifts[half:])
    if late < 0.8 * early:
        return "IMPROVING_WITH_N"
    if late > 1.25 * early:
        return "WORSENING_WITH_N"
    return "FLAT"
