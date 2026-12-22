from __future__ import annotations


import collections
import math

FOLDS = 5


def law_numbers(spec: dict, ops: list[str]) -> list[float]:
    dynamics = spec.get("dynamics") or {}
    mix = dynamics.get("move_mix") or {}
    out = [float(dynamics.get("beta") or 0), float(bool(dynamics.get("zero_temperature"))),
           float(dynamics.get("locality") or 0), float(mix.get("add") or 0), float(mix.get("swap") or 0)]
    couplings: dict[str, float] = collections.defaultdict(float)
    for term in spec.get("terms") or []:
        couplings[term["op"]] += float((term.get("coeff") or {}).get("c0") or 0)
        if (term.get("params") or {}).get("k") is not None:
            couplings[term["op"] + ":k"] = float(term["params"]["k"])
    for op in ops:
        value = couplings.get(op, 0.0)
        out += [float(op in couplings), math.copysign(math.log10(1 + abs(value) * 1000), value) if value else 0.0,
                couplings.get(op + ":k", 0.0)]
    return out


def folds_of(count: int, folds: int = FOLDS, seed: int = 0) -> list:
    import numpy as np
    order = np.arange(count)
    np.random.default_rng(seed).shuffle(order)
    return np.array_split(order, folds)


def most_common(labels: list) -> float:
    return collections.Counter(labels).most_common(1)[0][1] / len(labels) if labels else 0.0
