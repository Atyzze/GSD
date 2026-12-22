from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "resources" / "catalogue" / "phenotype.json"


@lru_cache(maxsize=1)
def rule() -> dict:
    return json.loads(SOURCE.read_text(encoding="utf-8"))


def _line(xs: list[float], ys: list[float], ws: list[float]) -> tuple[float, float]:
    total = sum(ws)
    mx = sum(w * x for w, x in zip(ws, xs, strict=True)) / total
    my = sum(w * y for w, y in zip(ws, ys, strict=True)) / total
    sxx = sum(w * (x - mx) ** 2 for w, x in zip(ws, xs, strict=True))
    if sxx == 0:
        return my, 0.0
    slope = sum(w * (x - mx) * (y - my) for w, x, y in zip(ws, xs, ys, strict=True)) / sxx
    return my - slope * mx, slope


def _relative_rms(values: list[float], predicted: list[float], ws: list[float]) -> float:
    terms = [w * ((value - guess) / value) ** 2 if value else w * (value - guess) ** 2
             for value, guess, w in zip(values, predicted, ws, strict=True)]
    return math.sqrt(sum(terms) / sum(ws))


def fit(series) -> dict:
    found = rule()
    points = sorted((int(n), float(value), float(weight or 1.0)) for n, value, weight in series
                    if value is not None and math.isfinite(float(value)) and int(n) >= found["from_n"])
    if len(points) < found["least_sizes"]:
        return {"form": None, "sizes": len(points), "readings": sum(p[2] for p in points)}
    ns, values, ws = [p[0] for p in points], [p[1] for p in points], [p[2] for p in points]
    readings = sum(ws)
    mean = sum(w * v for w, v in zip(ws, values, strict=True)) / readings
    spread = _relative_rms(values, [mean] * len(values), ws)
    base = {"sizes": len(points), "readings": readings, "from_n": ns[0], "to_n": ns[-1]}
    if spread <= found["constant_within"]:
        return dict(base, form="constant", a=mean, b=0.0, residual=spread)
    logs = [math.log(n) for n in ns]
    log_a, log_b = _line(logs, values, ws)
    log_residual = _relative_rms(values, [log_a + log_b * x for x in logs], ws)
    if all(v > 0 for v in values):
        power_c, power_b = _line(logs, [math.log(v) for v in values], ws)
        power_residual = _relative_rms(values, [math.exp(power_c + power_b * x) for x in logs], ws)
        if power_residual < log_residual:
            return dict(base, form="power", a=math.exp(power_c), b=power_b, residual=power_residual)
    return dict(base, form="log", a=log_a, b=log_b, residual=log_residual)


def _kept(series) -> list[tuple]:
    found = rule()
    return sorted((int(p[0]), float(p[1]), float(p[2] or 1.0), p[3] if len(p) > 3 else None) for p in series
                  if p[1] is not None and math.isfinite(float(p[1])) and int(p[0]) >= found["from_n"])


def fit_in(series, form: str) -> dict:
    points = _kept(series)
    if len(points) < rule()["least_sizes"] or form not in ("constant", "power", "log"):
        return {"form": None, "sizes": len(points), "readings": sum(p[2] for p in points)}
    ns, values, ws = [p[0] for p in points], [p[1] for p in points], [p[2] for p in points]
    base = {"sizes": len(points), "readings": sum(ws), "from_n": ns[0], "to_n": ns[-1]}
    if form == "constant":
        mean = sum(w * v for w, v in zip(ws, values, strict=True)) / sum(ws)
        return dict(base, form="constant", a=mean, b=0.0, residual=_relative_rms(values, [mean] * len(values), ws))
    logs = [math.log(n) for n in ns]
    if form == "power":
        if not all(v > 0 for v in values):
            return {"form": None, "sizes": len(points), "readings": sum(ws)}
        c, b = _line(logs, [math.log(v) for v in values], ws)
        return dict(base, form="power", a=math.exp(c), b=b,
                    residual=_relative_rms(values, [math.exp(c + b * x) for x in logs], ws))
    a, b = _line(logs, values, ws)
    return dict(base, form="log", a=a, b=b, residual=_relative_rms(values, [a + b * x for x in logs], ws))


def uncertainty(series, found: dict) -> float | None:
    form = (found or {}).get("form")
    points = _kept(series)
    if form is None or not points:
        return None
    if any(p[3] is None or not math.isfinite(float(p[3])) or float(p[3]) < 0 for p in points):
        return None
    ws = [p[2] for p in points]
    total = sum(ws)
    if form == "constant":
        return math.sqrt(sum((w / total) ** 2 * float(p[3]) ** 2 for w, p in zip(ws, points, strict=True)))
    if form == "power" and any(p[1] <= 0 for p in points):
        return None
    xs = [math.log(p[0]) for p in points]
    mx = sum(w * x for w, x in zip(ws, xs, strict=True)) / total
    sxx = sum(w * (x - mx) ** 2 for w, x in zip(ws, xs, strict=True))
    if sxx == 0:
        return None
    sigmas = [float(p[3]) / p[1] if form == "power" else float(p[3]) for p in points]
    return math.sqrt(sum((w * (x - mx) / sxx) ** 2 * s ** 2 for w, x, s in zip(ws, xs, sigmas, strict=True)))
