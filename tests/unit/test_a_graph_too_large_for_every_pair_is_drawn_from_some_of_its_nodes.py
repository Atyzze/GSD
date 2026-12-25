from __future__ import annotations

import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import shortest_path

from graph_scale_dynamics.research import far_layout as L
from graph_scale_dynamics.research import film as F


def _torus(wide: int, long: int, first: int = 0) -> np.ndarray:
    return first + np.array([(x + wide * y, (x + 1) % wide + wide * y) for x in range(wide) for y in range(long)] + [(x + wide * y, x + wide * ((y + 1) % long)) for x in range(wide) for y in range(long)])


def _graph(edges: np.ndarray, n: int):
    found = sp.coo_matrix((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(n, n)).tocsr()
    return found + found.T


def _bent(place: np.ndarray, distances: np.ndarray) -> float:
    apart = np.linalg.norm(place[:, None] - place[None], axis=2)
    pulls = np.divide(1.0, distances ** 2, out=np.zeros_like(distances), where=distances > 0)
    apart *= (pulls * apart * distances).sum() / (pulls * apart ** 2).sum()
    return float((pulls * (apart - distances) ** 2).sum() / (pulls > 0).sum())


def test_it_keeps_the_distances_nearly_as_well_as_the_picture_that_weighs_every_pair():
    for wide, long in ((24, 24), (10, 60)):
        n, edges = wide * long, _torus(wide, long)
        graph = _graph(edges, n)
        distances = shortest_path(graph, unweighted=True, directed=False)
        every = F.settled(distances, F.classical(distances), F.SETTLE)
        few = L.placed(graph, count=60)
        assert np.isfinite(few).all() and few.shape == (n, 2) and _bent(few, distances) < 1.35 * _bent(every, distances), (wide, long, _bent(few, distances), _bent(every, distances))
        assert np.array_equal(few, L.placed(graph, count=60)), "the same graph is the same picture"


def test_a_layout_goes_over_to_it_above_the_size_it_is_told():
    n, edges = 400 + 144 + 1, np.concatenate([_torus(20, 20), _torus(12, 12, 400)])
    stage = {"edges": edges, "energy": 0.0, "sweeps": 1, "proposed": 1, "accepted": 0}
    whole, far = F.layouts([stage], n)[0], F.layouts([stage], n, far_from=100)[0]
    assert far["pieces"] == whole["pieces"] == 3 and np.array_equal(far["degrees"], whole["degrees"]) and np.isfinite(far["place"]).all() and np.abs(far["place"]).max() <= 1.2
    assert not np.array_equal(far["place"], whole["place"]) and np.array_equal(F.layouts([stage], n, far_from=1000)[0]["place"], whole["place"])


def test_the_nodes_it_measures_from_lie_far_from_each_other():
    chosen, far = L.pivots_of(_graph(_torus(16, 16), 256), 5)
    assert len(set(chosen.tolist())) == 5 and far.shape == (256, 5) and min(far[one, at] for at in range(5) for one in chosen if one != chosen[at]) >= 8
