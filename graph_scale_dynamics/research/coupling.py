from __future__ import annotations

import math

from graph_scale_dynamics.dsl import dsl

REFERENCE_N = 16_384

COUPLING_STRATA = ("weak", "moderate", "strong", "extreme")

_STRATUM_BOUNDS: dict[str, tuple[float, float]] = {
    "weak": (0.02, 1.0),
    "moderate": (1.0, 10.0),
    "strong": (10.0, 200.0),
    "extreme": (200.0, 5_000.0),
}


def term_strength(term: dict, beta: float, n: int = REFERENCE_N) -> float:
    try:
        return abs(float(beta) * float(dsl.coefficient(term, int(n))))
    except (KeyError, TypeError, ValueError, OverflowError):
        return 0.0


def coupling_strength(spec: dict, n: int = REFERENCE_N) -> float:
    beta = float((spec.get("dynamics") or {}).get("beta", 1.0))
    strengths = [term_strength(term, beta, n) for term in (spec.get("terms") or [])]
    return max(strengths) if strengths else 0.0


def coupling_stratum(spec: dict, n: int = REFERENCE_N) -> str:
    return stratum_for_strength(coupling_strength(spec, n))


def stratum_for_strength(strength: float) -> str:
    value = abs(float(strength))
    if value < _STRATUM_BOUNDS["weak"][1]:
        return "weak"
    if value < _STRATUM_BOUNDS["moderate"][1]:
        return "moderate"
    if value < _STRATUM_BOUNDS["strong"][1]:
        return "strong"
    return "extreme"


def sweeps_for_coupling(base_sweeps: int, strength: float) -> int:
    base = max(1, int(base_sweeps))
    if strength <= 1.0:
        return base
    factor = 1.0 + math.log10(min(strength, 1_000.0))
    return int(min(100_000, max(base, round(base * factor))))
