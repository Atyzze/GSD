from __future__ import annotations

import math
from statistics import median

from graph_scale_dynamics.domain import chain_list as CL
from graph_scale_dynamics.domain.numeric import finite_number as _number
from graph_scale_dynamics.observability import two_chains

CONTRACT = "rung-run-2"
KEY = "over_run"
STEPS = 36
REST_SHARE, DRIFT = 0.01, 3.0


def _short(value: float, digits: int = 4) -> float:
    return float(f"{float(value):.{digits}g}")


def _read(check: dict, still: bool) -> float | None:
    found = (check.get("rest") or {}).values() if still else [check.get("drift")]
    return max((number for value in found if (number := _number(value)) is not None), default=None)


def of_seed(row: dict) -> dict | None:
    metrics = row.get("metrics") or {}
    checks = [check for check in two_chains.chunk_checks(metrics) if check.get("sweeps") is not None]
    if not checks:
        return None
    still = any(check.get("rest") for check in checks)
    limit = next((float(check["rest_limit"]) for check in checks if check.get("rest_limit")), REST_SHARE)
    return {"seed": row.get("seed"), "last": float(max(check["sweeps"] for check in checks)),
            "ended": {start: two_chains.seed_stop(metrics, start)["reason"] for start in two_chains.starts_ran(metrics)},
            "at": two_chains.settled_from(checks),
            "checks": [[float(check["sweeps"]), _short(found)] for check in checks if (found := _read(check, still)) is not None],
            "at_rest": still, "limit": limit if still else DRIFT}


def _at(course: list, sweeps: float) -> float | None:
    if not course or sweeps < course[0][0] or sweeps > course[-1][0]:
        return None
    for low, high in zip(course, course[1:], strict=False):
        if high[0] >= sweeps:
            a, b = math.log1p(low[0]), math.log1p(high[0])
            return low[1] + (high[1] - low[1]) * (math.log1p(sweeps) - a) / (b - a) if b > a else high[1]
    return course[-1][1]


def _course(section: dict | None, name: str) -> list:
    block = CL.of_chain(section, name)
    return [point for point in (block or {}).get("course") or [] if isinstance(point, list) and len(point) > 1
            and _number(point[1]) is not None] if isinstance(block, dict) else []


def gap_of(rows: list[dict]) -> dict | None:
    seeds = []
    for row in rows:
        section = (row.get("metrics") or {}).get("chains_course")
        if not isinstance(section, dict) or section.get("error"):
            continue
        empty = _course(section, CL.FROM_EMPTY)
        others = [found for name in CL.chains_in(section) if name != CL.FROM_EMPTY and (found := _course(section, name))]
        if empty and others:
            seeds.append((empty, others, min(empty[-1][0], max(other[-1][0] for other in others))))
    if not seeds:
        return None
    top, energies, counts = max(end for _empty, _others, end in seeds), [], []
    for step in range(STEPS + 1):
        sweeps = math.expm1(math.log1p(top) * step / STEPS)
        widest = []
        for empty, others, end in seeds:
            own = _at(empty, sweeps) if sweeps <= end else None
            each = [abs(own - value) for other in others if (value := _at(other, sweeps)) is not None] if own is not None else []
            if each:
                widest.append(max(each))
        energies.append(_short(median(widest)) if widest else None)
        counts.append(len(widest))
    if not any(counts):
        return None
    return {"to": _short(top, 8), "energy": energies, "seeds": counts[0] if len(set(counts)) == 1 else counts}


def of_rows(rows: list[dict]) -> dict | None:
    seeds = [found for row in rows if (found := of_seed(row)) is not None]
    gap = gap_of(rows)
    if not seeds and gap is None:
        return None
    out: dict = {"seeds": [{key: value for key, value in seed.items() if key not in ("at_rest", "limit")} for seed in seeds]}
    if seeds:
        out.update({"at_rest": any(seed["at_rest"] for seed in seeds), "limit": seeds[0]["limit"]})
    if gap is not None:
        out["gap"] = gap
    return out


def of_measurements(measurements: list[dict]) -> dict[int, tuple[int, dict]]:
    from graph_scale_dynamics.measurements.analysis import select_best_runs
    rows = [row for row in measurements or [] if isinstance(row.get("metrics"), dict)
            and not ((row["metrics"].get("health") or {}).get("sampler") or {}).get("sampler_audit")]
    by_n: dict[int, list[dict]] = {}
    for row in select_best_runs(rows):
        by_n.setdefault(int(row["n"]), []).append(row)
    return {n: (len(held), {"over_run_contract": CONTRACT, KEY: of_rows(sorted(held, key=lambda row: (
        row.get("seed") is None, row.get("seed"))))}) for n, held in sorted(by_n.items())}


def of_summary(summary: dict | None) -> dict | None:
    found = summary.get(KEY) if isinstance(summary, dict) and summary.get("over_run_contract") == CONTRACT else None
    return found if isinstance(found, dict) and found else None


__all__ = ["CONTRACT", "KEY", "STEPS", "gap_of", "of_measurements", "of_rows", "of_seed", "of_summary"]
