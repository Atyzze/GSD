from __future__ import annotations

import math
import random

GRID_STRATA = "strata"
ZERO_T, FINITE_T = "zeroT", "finiteT"
DEGREE_ONLY, SEES_MORE = "degree-only", "sees more"
FEW_TERMS, MANY_TERMS = "1-2 terms", "3-4 terms"
STRATA = tuple(f"{t}/{k}/{c}" for t in (ZERO_T, FINITE_T) for k in (SEES_MORE, DEGREE_ONLY)
               for c in (MANY_TERMS, FEW_TERMS))


def stratum_of(law: dict) -> str:
    from graph_scale_dynamics.research.degree_prediction import KIND_DEGREES, law_kind
    dynamics = (law or {}).get("dynamics") or {}
    temperature = ZERO_T if bool(dynamics.get("zero_temperature")) else FINITE_T
    kind = DEGREE_ONLY if law_kind(law) == KIND_DEGREES else SEES_MORE
    count = FEW_TERMS if len((law or {}).get("terms") or []) <= 2 else MANY_TERMS
    return f"{temperature}/{kind}/{count}"


def allocation_of(grid: dict | None) -> dict[str, float] | None:
    declared = ((grid or {}).get(GRID_STRATA) or {}).get("allocation") if isinstance(grid, dict) else None
    if not declared:
        return None
    total = sum(float(declared.get(h, 0.0)) for h in STRATA)
    if not total > 0:
        raise ValueError("a strata allocation needs a positive weight (`strata_problems` refuses the grid)")
    return {h: float(declared.get(h, 0.0)) / total for h in STRATA if float(declared.get(h, 0.0)) > 0.0}


def draw_stratum(rng: random.Random, allocation: dict[str, float]) -> str:
    u = rng.random()
    cumulative = 0.0
    last = None
    for h in STRATA:
        weight = allocation.get(h, 0.0)
        if weight <= 0.0:
            continue
        last = h
        cumulative += weight
        if u < cumulative:
            return h
    return last


def strata_problems(grid: dict, whitelist: list[str] | None = None) -> list[str]:
    where = f"search_policy.grid.{GRID_STRATA}"
    entry = grid.get(GRID_STRATA)
    if not isinstance(entry, dict) or not isinstance(entry.get("allocation"), dict) or not entry["allocation"]:
        return [f"{where} must be {{\"allocation\": {{stratum: weight}}}} over {list(STRATA)}"]
    allocation = entry["allocation"]
    problems = []
    unknown = sorted(set(allocation) - set(STRATA))
    if unknown:
        problems.append(f"{where}.allocation names unknown strata {unknown}; the strata are {list(STRATA)}")
    weights = [allocation[h] for h in allocation if h in STRATA]
    if not all(isinstance(w, (int, float)) and not isinstance(w, bool) and math.isfinite(w) and w >= 0
               for w in weights) or not sum(float(w) for w in weights if isinstance(w, (int, float))) > 0:
        problems.append(f"{where}.allocation weights must be non-negative numbers with a positive sum")
        return problems
    temperatures = {bool(v) for v in (grid.get("zero_temperature") or [False])}
    counts = {int(c) for c in (grid.get("term_counts") or []) if isinstance(c, int)}
    for h, weight in allocation.items():
        if h not in STRATA or not float(weight) > 0:
            continue
        temperature, kind, count = h.split("/")
        if (temperature == ZERO_T) not in temperatures:
            problems.append(f"{where}: {h} has weight but the grid's zero_temperature never draws it")
        if counts and not counts & ({1, 2} if count == FEW_TERMS else {3, 4, 5, 6, 7, 8}):
            problems.append(f"{where}: {h} has weight but the grid's term_counts never draw it")
        if whitelist is not None and kind == SEES_MORE:
            from graph_scale_dynamics.research.degree_prediction import DEGREE_OPS
            if not set(whitelist) - set(DEGREE_OPS):
                problems.append(f"{where}: {h} has weight but every selected term sees only degrees")
    if set(entry) - {"allocation", "source"}:
        problems.append(f"{where} may declare only allocation and source")
    return problems
