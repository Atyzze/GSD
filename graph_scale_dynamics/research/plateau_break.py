from __future__ import annotations

from graph_scale_dynamics.domain.numeric import finite_number as _number

import math

LABEL = "PLATEAU_THEN_BREAK"
CONTRACT = "plateau-break-1"
FROM_N = 1024
MIN_SETTLED_STEPS = 2
SETTLE_SIGMAS = 2.0
BREAK_SIGMAS = 3.0


def breaks(sizes, values, errors, mean_degrees=None) -> list[dict]:
    degrees = list(mean_degrees or [])
    points = []
    for i, n in enumerate(sizes or []):
        value = _number(values[i]) if i < len(values or []) else None
        error = _number(errors[i]) if i < len(errors or []) else None
        points.append((int(n), value, error, _number(degrees[i]) if i < len(degrees) else None))
    found, run = [], []
    for (n0, v0, e0, d0), (n1, v1, e1, d1) in zip(points, points[1:], strict=False):
        if n0 < FROM_N or None in (v0, v1, e0, e1):
            run = []
            continue
        sigma = math.hypot(e0, e1)
        z = abs(v1 - v0) / sigma if sigma > 0 else math.inf
        if z <= SETTLE_SIGMAS:
            run.append((n0, n1, v0, v1, d0, d1))
            continue
        if len(run) >= MIN_SETTLED_STEPS and z > BREAK_SIGMAS:
            held = [run[0][2]] + [step[3] for step in run]
            moved = [abs(b - a) / a for *_, a, b in run if a and b is not None]
            found.append({"plateau_from": run[0][0], "plateau_to": run[-1][1], "steps": len(run),
                          "plateau_value": round(sum(held) / len(held), 4),
                          "plateau_spread": round(max(held) - min(held), 4),
                          "break_at": n1, "from": round(v0, 4), "to": round(v1, 4), "jump": round(v1 - v0, 4),
                          "sigmas": round(z, 2), "direction": "up" if v1 > v0 else "down",
                          "mean_degree_step": (round((d1 - d0) / d0, 5) if d0 and d1 is not None else None),
                          "mean_degree_plateau_step_max": (round(max(moved), 5) if moved else None)})
        run = []
    return found


def reading(sizes, values, errors, mean_degrees=None) -> dict:
    found = breaks(sizes, values, errors, mean_degrees)
    return {"contract": CONTRACT, "label": LABEL if found else None, "breaks": found}

