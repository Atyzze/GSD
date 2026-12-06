from __future__ import annotations

import numpy as np

from graph_scale_dynamics.artifact_store.envelope import _require, _validate_edges, canonical_edges


class ArrayEdgeIndex:
    def __init__(self, keys: np.ndarray):
        self.keys = keys

    def __len__(self):
        return len(self.keys)

    def _matches(self, other):
        for start in range(0, len(self.keys), 65536):
            keys = self.keys[start:start + 65536]
            positions = np.searchsorted(other.keys, keys)
            valid = positions < len(other)
            yield other.keys[positions[valid]] == keys[valid], len(keys)

    def isdisjoint(self, other):
        return not any(matches.any() for matches, _ in self._matches(other))

    def issubset(self, other):
        return all(len(matches) == count and matches.all() for matches, count in self._matches(other))


def array_edge_index(edges, n: int, path: str):
    if n > 2**32:
        return _validate_edges(edges, n, path)
    _require(isinstance(edges, list), f"{path}: must be a list")
    keys = np.empty(len(edges), dtype=np.uint64)
    for index, (u, v) in enumerate(canonical_edges(edges, n, path)):
        keys[index] = u * n + v
    keys.sort()
    _require(not np.any(keys[1:] == keys[:-1]), f"{path}: duplicate edge")
    return ArrayEdgeIndex(keys)
