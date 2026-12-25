from __future__ import annotations

import numpy as np

CONTRACT = "gsd-far-layout-1"
PIVOTS, STEPS, AT_A_TIME = 160, 60, 4096
SAID = (f"a picture of a graph too large for the distance between every two of its nodes: {PIVOTS} nodes are chosen, each the farthest from those before it, and every node is laid by its distances to them and to the nodes it is linked with, in {STEPS} steps from "
        "the plane that keeps those distances best. The pictures of smaller graphs weigh every pair (research/film.py)")


def pivots_of(graph, count: int = PIVOTS) -> tuple[np.ndarray, np.ndarray]:
    from scipy.sparse.csgraph import shortest_path
    size = graph.shape[0]
    chosen, found, nearest = [0], [], np.full(size, np.inf)
    while True:
        row = shortest_path(graph, unweighted=True, directed=False, indices=chosen[-1]).astype(np.float32)
        found.append(row)
        nearest = np.minimum(nearest, row)
        if len(chosen) >= min(count, size) or nearest.max() <= 0:
            return np.array(chosen), np.stack(found, axis=1)
        chosen.append(int(nearest.argmax()))


def first_places(far: np.ndarray) -> np.ndarray:
    squared = far.astype(np.float64) ** 2
    centred = -0.5 * (squared - squared.mean(0) - squared.mean(1, keepdims=True) + squared.mean())
    values, vectors = np.linalg.eigh(centred.T @ centred)
    laid = centred @ vectors[:, np.argsort(values)[::-1][:2]]
    return laid / np.maximum(1e-9, np.abs(laid).max())


def placed(graph, *, count: int = PIVOTS, steps: int = STEPS) -> np.ndarray:
    size = graph.shape[0]
    chosen, far = pivots_of(graph, count)
    place, near = first_places(far), graph.tocoo()
    region = np.bincount(far.argmin(1), minlength=len(chosen)).astype(np.float64)
    squared = far.astype(np.float64) ** 2
    pulls = np.divide(np.minimum(region[None, :], 0.5 * squared), squared, out=np.zeros(far.shape), where=far > 0)
    apart = np.linalg.norm(place[:, None, 0:2] - place[chosen][None], axis=2) if size * len(chosen) <= 2 ** 22 else None
    sample = slice(None) if apart is not None else np.random.RandomState(7).choice(size, 2 ** 22 // len(chosen), replace=False)
    apart = apart if apart is not None else np.linalg.norm(place[sample][:, None] - place[chosen][None], axis=2)
    place *= float((pulls[sample] * far[sample] * apart).sum() / np.maximum(1e-12, (pulls[sample] * apart ** 2).sum()))
    weight = pulls.sum(1) + np.bincount(near.row, minlength=size)
    for _ in range(int(steps)):
        moved = np.empty_like(place)
        for at in range(0, size, AT_A_TIME):
            part = slice(at, at + AT_A_TIME)
            away = place[part][:, None] - place[chosen][None]
            length = np.maximum(np.linalg.norm(away, axis=2), 1e-9)
            moved[part] = (pulls[part][:, :, None] * (place[chosen][None] + away * (far[part] / length)[:, :, None])).sum(1)
        away = place[near.row] - place[near.col]
        wanted = place[near.col] + away / np.maximum(np.linalg.norm(away, axis=1), 1e-9)[:, None]
        for axis in (0, 1):
            moved[:, axis] += np.bincount(near.row, weights=wanted[:, axis], minlength=size)
        place = 0.5 * place + 0.5 * moved / weight[:, None]
    return place - place.mean(0)


__all__ = ["CONTRACT", "PIVOTS", "SAID", "STEPS", "first_places", "pivots_of", "placed"]
