from __future__ import annotations

import numpy as np

from graph_scale_dynamics.measurements import known_answers
from graph_scale_dynamics.research import planted_geometries as planted

Built = tuple[int, list[tuple[int, int]]]


def side_of(n: float, dimension: int) -> int:
    return max(3, int(round(n ** (1.0 / dimension))))


def torus(n: float, dimension: int) -> Built:
    side = side_of(n, dimension)
    total = side ** dimension
    index = np.arange(total).reshape((side,) * dimension)
    ends = [np.roll(index, -1, axis=axis).ravel() for axis in range(dimension)]
    return total, planted._pairs(total, np.concatenate([index.ravel()] * dimension), np.concatenate(ends))


def triangular_torus(n: float) -> Built:
    side = side_of(n, 2)
    total = side * side
    index = np.arange(total).reshape(side, side)
    ends = [np.roll(index, -1, axis=0), np.roll(index, -1, axis=1),
            np.roll(np.roll(index, -1, axis=0), -1, axis=1)]
    return total, planted._pairs(total, np.concatenate([index.ravel()] * 3),
                                 np.concatenate([end.ravel() for end in ends]))


def _joined(n: int, edges: list[tuple[int, int]], a, b) -> Built:
    return n, sorted({(min(u, v), max(u, v)) for u, v in edges} | set(planted._pairs(n, a, b)))


def with_shortcuts(built: Built | None, per_node: float, seed: int) -> Built | None:
    if built is None:
        return None
    n, edges = built
    rng = np.random.default_rng(seed)
    count = max(1, int(round(per_node * n)))
    return _joined(n, edges, rng.integers(0, n, size=count), rng.integers(0, n, size=count))


def square_with_local_chords(n: float, per_node: float, within: int, seed: int) -> Built:
    side = side_of(n, 2)
    total, edges = torus(n, 2)
    rng = np.random.default_rng(seed)
    count = max(1, int(round(per_node * total)))
    start = rng.integers(0, total, size=count)
    dx, dy = rng.integers(-within, within + 1, size=count), rng.integers(-within, within + 1, size=count)
    end = ((start // side + dx) % side) * side + (start % side + dy) % side
    return _joined(total, edges, start, end)


def diluted_square(n: float, kept: float, seed: int) -> Built:
    total, edges = torus(n / kept, 2)
    alive = np.random.default_rng(seed).random(total) < kept
    return planted._largest(total, [(a, b) for a, b in edges if alive[a] and alive[b]])


def _honeycomb(n: int) -> Built | None:
    return planted.lattice(known_answers.HONEYCOMB_TORUS, n)
