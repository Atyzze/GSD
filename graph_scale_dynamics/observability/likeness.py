from __future__ import annotations

import math

from graph_scale_dynamics.observability import phenotype as P

CONTRACT = "gsd-likeness-3"
FROM_ROW = {"mean_degree": "mean_degree", "giant_fraction": "connected_fraction", "d_s": "d_s", "d_V": "d_V",
            "d_B": "d_B", "d_w": "d_w", "reach": "half_volume_radius"}
GROWING = ("power", "log")


def rows_of(repo, campaign_id: str, law: str) -> list[dict]:
    from graph_scale_dynamics.reporting import study_tables as T
    return T.law_rung_rows(repo, str(campaign_id), str(law))


def _number(value) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        found = float(value)
    except (TypeError, ValueError):
        return None
    return found if math.isfinite(found) else None


def curves(rows: list[dict], upto_n: int) -> dict[str, dict]:
    series: dict[str, list] = {}
    for row in rows:
        if int(row["n"]) > int(upto_n):
            continue
        for quantity, column in FROM_ROW.items():
            if row.get(column) is not None:
                series.setdefault(quantity, []).append((int(row["n"]), float(row[column]),
                                                        float(row.get("seeds") or 1),
                                                        _number(row.get(f"{column}_se"))))
    out = {}
    for quantity, points in series.items():
        found = P.fit([p[:3] for p in points])
        out[quantity] = dict(found, se=P.uncertainty(points, found), points=points)
    return out


def locked(found: dict[str, dict]) -> dict[str, dict]:
    return {q: f for q, f in (found or {}).items() if f.get("form") is not None}


def _noise(a: dict, b: dict) -> float | None:
    ses = [_number(a.get("se")), _number(b.get("se"))]
    if any(se is None for se in ses):
        return None
    found = math.sqrt(sum(se * se for se in ses))
    return found if found > 0 else None


def _compared(a: dict, b: dict) -> tuple[bool, str]:
    rule = P.rule()
    seeds = float(rule.get("seeds_apart") or 0.0)
    noise = _noise(a, b)
    if a["form"] == "power":
        gap = abs(float(a["b"]) - float(b["b"]))
        within = float(rule["exponent_within"])
        said = f"exponents {a['b']:.3f} and {b['b']:.3f}"
    else:
        key = "a" if a["form"] == "constant" else "b"
        x, y = float(a[key]), float(b[key])
        scale = max(abs(x), abs(y), 1e-12)
        gap = abs(x - y) / scale
        within = float(rule["constant_within"])
        noise = None if noise is None else noise / scale
        said = f"{'values' if a['form'] == 'constant' else 'slopes in log N'} {x:.4g} and {y:.4g}"
    if gap <= within + 1e-12:
        return True, said
    if noise is not None and seeds > 0 and gap <= seeds * noise + 1e-12:
        return True, f"{said}, within {seeds:g} times what the seeds tell apart"
    if noise is None:
        return False, said
    return False, f"{said}, {gap / noise:.1f} times what the seeds tell apart"


def _sizes(found: dict) -> dict[int, tuple]:
    least = int(P.rule()["from_n"])
    return {int(p[0]): p for p in found.get("points") or [] if int(p[0]) >= least}


def _gap_at(a: tuple, b: tuple) -> tuple[float, float | None]:
    x, y = float(a[1]), float(b[1])
    scale = max(abs(x), abs(y), 1e-12)
    ses = [_number(a[3] if len(a) > 3 else None), _number(b[3] if len(b) > 3 else None)]
    noise = None if any(se is None for se in ses) else math.sqrt(sum(se * se for se in ses)) / scale
    return abs(x - y) / scale, noise if noise else None


def at_largest(a: dict, b: dict) -> tuple[bool, str] | None:
    mine, theirs = _sizes(a), _sizes(b)
    shared = sorted(set(mine) & set(theirs))
    if not shared:
        return None
    rule = P.rule()
    seeds = float(rule.get("seeds_apart") or 0.0)
    top, bottom = shared[-1], shared[0]
    gap, noise = _gap_at(mine[top], theirs[top])
    first, _ = _gap_at(mine[bottom], theirs[bottom])
    same = gap <= float(rule["constant_within"]) + 1e-12 or (noise is not None and gap <= seeds * noise + 1e-12)
    trend = "grows" if gap > first + 1e-12 else "narrows" if gap < first - 1e-12 else "holds"
    return same, f"at N={top:,} {mine[top][1]:.4g} and {theirs[top][1]:.4g}, the gap {trend} from N={bottom:,}"


def same_curve(a: dict, b: dict) -> tuple[bool, str]:
    same, said = _curve(a, b)
    if same:
        return same, said
    largest = at_largest(a, b)
    if largest is not None and largest[0]:
        return True, f"{said}, but alike {largest[1]}"
    return False, said if largest is None else f"{said}; {largest[1]}"


def _curve(a: dict, b: dict) -> tuple[bool, str]:
    if a["form"] == b["form"]:
        return _compared(a, b)
    if a["form"] in GROWING and b["form"] in GROWING and b.get("points"):
        again = P.fit_in([p[:3] for p in b["points"]], a["form"])
        if again.get("form") == a["form"]:
            again["se"] = P.uncertainty(b["points"], again)
            same, said = _compared(a, again)
            return same, f"{a['form']} against {b['form']}, in its form {said}"
    return False, f"{a['form']} against {b['form']}"


def alike(centre: dict | None, other: dict | None) -> dict:
    if centre is None or other is None or centre.get("kind") is None or other.get("kind") is None:
        return {"alike": None, "why": "not read yet", "curves": 0}
    if other["kind"] != centre["kind"]:
        return {"alike": False, "why": f"reads {other['kind']}, not {centre['kind']}", "curves": 0}
    mine, theirs = locked(centre.get("curves") or {}), locked(other.get("curves") or {})
    shared = sorted(set(mine) & set(theirs))
    apart, by_seeds = [], 0
    for quantity in shared:
        same, said = same_curve(mine[quantity], theirs[quantity])
        if not same:
            apart.append(f"{quantity}: {said}")
        elif "what the seeds tell apart" in said or ", but alike at N=" in said:
            by_seeds += 1
    if apart:
        return {"alike": False, "why": f"its kind, but {'; '.join(apart)}", "curves": len(shared)}
    if not shared:
        return {"alike": True, "why": f"its kind ({centre['kind']}); no curve locked in by both", "curves": 0}
    within = (f", {by_seeds} of them only within what the seeds tell apart or alike at the largest size"
              if by_seeds else "")
    return {"alike": True, "why": f"its kind and its {len(shared)} curves locked in by both{within}",
            "curves": len(shared)}


def spread(centre: dict | None, other: dict | None) -> float | None:
    mine, theirs = locked((centre or {}).get("curves") or {}), locked((other or {}).get("curves") or {})
    out = None
    for quantity in sorted(set(mine) & set(theirs)):
        a, b = _sizes(mine[quantity]), _sizes(theirs[quantity])
        shared = sorted(set(a) & set(b))
        if not shared:
            continue
        top = shared[-1]
        ses = [_number(a[top][3]), _number(b[top][3])]
        if any(se is None for se in ses) or ses[0] <= 0:
            continue
        ratio = (ses[1] * math.sqrt(float(b[top][2]))) / (ses[0] * math.sqrt(float(a[top][2])))
        out = ratio if out is None else max(out, ratio)
    return None if out is None else round(out, 3)


__all__ = ["CONTRACT", "FROM_ROW", "GROWING", "alike", "at_largest", "curves", "locked", "rows_of", "same_curve",
           "spread"]
