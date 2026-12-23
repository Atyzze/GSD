from __future__ import annotations

import random

import numpy as np
import pytest

from graph_scale_dynamics.measurements.calibration import periodic_square_lattice, random_regular_graph
from graph_scale_dynamics.measurements.estimators import _measure_graph, build_adjacency, largest_component
from graph_scale_dynamics.domain.names import PROBES
from graph_scale_dynamics.scaleflow.flow import rung_summary
from graph_scale_dynamics.scheduling.limits import mean_degree_window
from graph_scale_dynamics.services.api.landscape_worker import small_world

LADDER = (64, 256, 1024, 4096)
FLOOR = 0.9


def _measure(n: int, edges, seed: int) -> dict:
    result, _ = _measure_graph(n, edges, np.random.default_rng(seed), measure_geometry=True)
    adj = build_adjacency(n, edges)
    component = largest_component(n, adj)
    result["health"] = {"connected_fraction": len(component) / n, "mean_degree": 2 * len(edges) / n}
    return result


def _read(builds) -> list[dict]:
    rows = []
    for build in builds:
        n, edges = build()
        rows.append({"n": n, "summary": rung_summary([_measure(n, edges, seed) for seed in range(2)])})
    return rows


def binary_tree(n: int):
    return n, [(i, (i - 1) // 2) for i in range(1, n)]


def sparse_er(n: int, mean_degree: float = 3.0, seed: int = 0):
    rng = random.Random(seed)
    wanted = int(n * mean_degree / 2)
    edges: set = set()
    while len(edges) < wanted:
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            edges.add((min(a, b), max(a, b)))
    return n, sorted(edges)


def k44_dust(n: int):
    blocks = n // 8
    edges = [(base + i, base + j) for base in range(0, blocks * 8, 8)
             for i in range(4) for j in range(4, 8)]
    return blocks * 8, edges


@pytest.mark.parametrize("build", [binary_tree, sparse_er, lambda n: random_regular_graph(n, 4, seed=1)],
                         ids=["balanced binary tree", "sparse Erdos-Renyi", "random 4-regular"])
def test_a_graph_whose_radius_grows_like_a_logarithm_is_read_as_a_small_world(build):
    found = small_world({"rungs": _read([lambda n=n: build(n) for n in (1024, 4096, 16384)])}, FLOOR)
    assert found is not None and found["radius_growth"] < found["volume_growth"]


def test_a_star_is_refused_by_every_estimator_and_a_complete_graph_by_the_window():
    rows = _read([lambda n=n: (n, [(0, i) for i in range(1, n)]) for n in LADDER])
    refused = [probe for probe in PROBES if not any((row["summary"].get(probe) or {}).get("mean") for row in rows[1:])]
    assert set(refused) >= set(PROBES) - {"d_s"}, "no scaling window on a star"
    lo, hi = mean_degree_window({})
    assert all((n - 1) >= hi for n in LADDER), "a complete graph is above the window at every rung"
    assert lo <= 2 * (LADDER[-1] - 1) / LADDER[-1] < hi, "the star is inside the window; refusal is the estimators' job"


def test_a_square_lattice_is_read_as_a_plane_and_blocks_apart_are_no_space():
    rows = _read([lambda s=s: periodic_square_lattice(s) for s in (32, 64, 128)])
    assert abs(rows[-1]["summary"]["d_s"]["mean"] - 2.0) < 0.1 and small_world({"rungs": rows}, FLOOR) is None
    dust = _read([lambda n=n: k44_dust(n) for n in (1024, 4096)])
    assert all(row["summary"]["connected_fraction"]["mean"] < FLOOR for row in dust)
