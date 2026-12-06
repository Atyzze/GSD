from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
import random


def law_sets(labels: dict[tuple, str]) -> dict[str, tuple]:
    by_law = defaultdict(set)
    for (law, _start), label in labels.items():
        by_law[law].add(label)
    return {law: tuple(sorted(found)) for law, found in by_law.items()}


def _pairs(counts):
    return sum(n * (n - 1) // 2 for n in counts.values())


def pairs_moved(a: dict, b: dict) -> float:
    labels = [(a[law], b[law]) for law in set(a) & set(b)]
    n = len(labels)
    if n < 2:
        return 0.0
    total = n * (n - 1) // 2
    try:
        if any(x != x or y != y for x, y in labels):
            raise TypeError("non-reflexive labels")
        left = Counter(x for x, _ in labels)
        right = Counter(y for _, y in labels)
        joint = Counter(labels)
    except TypeError:
        return sum((x == p) != (y == q) for (x, y), (p, q) in combinations(labels, 2)) / total
    return (_pairs(left) + _pairs(right) - 2 * _pairs(joint)) / total


def perturbed(readings: list[dict], rng: random.Random) -> list[dict]:
    return [dict(reading, exponents={probe: None if value is None else
                                     [float(value[0]) + rng.gauss(0.0, float(value[1] or 0.0)), value[1]]
                                     for probe, value in reading["exponents"].items()}) for reading in readings]
