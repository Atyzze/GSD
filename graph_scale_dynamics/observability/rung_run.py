from __future__ import annotations

import math
from statistics import median

from graph_scale_dynamics.domain import chain_list as CL
from graph_scale_dynamics.domain.numeric import finite_number as _number
from graph_scale_dynamics.observability import two_chains

CONTRACT = "rung-run-1"
KEY = "over_run"
STEPS = 36
REST_SHARE, SPLIT_Z = 0.01, 3.0


def _short(value: float, digits: int = 4) -> float:
    return float(f"{float(value):.{digits}g}")


def _rest(check: dict) -> dict[str, float]:
    found = {**(check.get("more_rest") or {}), **(check.get("rest") or {})}
    return {str(name): number for name, value in found.items() if (number := _number(value)) is not None}


def _splits(check: dict) -> dict[str, float]:
    out = {}
    for name, block in [(two_chains.CHAINS[1], check.get("z")),
                        *((str(pair).split("|")[-1], block) for pair, block in (check.get("more_z") or {}).items())]:
        read = [number for value in (block or {}).values() if (number := _number(value)) is not None]
        if read:
            out[name] = max(read)
    if out:
        out[two_chains.CHAINS[0]] = max(out.values())
    return out


def of_seed(row: dict) -> dict | None:
    metrics = row.get("metrics") or {}
    checks = sorted((check for check in two_chains.chunk_checks(metrics) if check.get("sweeps") is not None),
                    key=lambda check: float(check["sweeps"]))
    if not checks:
        return None
    still = any(check.get("rest") for check in checks)
    limit = next((float(check["rest_limit"]) for check in checks if check.get("rest_limit")), REST_SHARE)
    read = [(float(check["sweeps"]), _rest(check) if still else _splits(check)) for check in checks]
    at: dict[str, float | None] = {name: None for name in sorted({name for _sweeps, found in read for name in found})}
    for sweeps, found in read:
        for name, value in found.items():
            if value > (limit if still else SPLIT_Z):
                at[name] = None
            elif at[name] is None:
                at[name] = sweeps
    return {"seed": row.get("seed"), "ended": two_chains.seed_stop(metrics)["reason"], "last": read[-1][0], "at": at,
            "checks": [[sweeps, _short(max(found.values()))] for sweeps, found in read if found],
            "at_rest": still, "limit": limit if still else SPLIT_Z}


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
