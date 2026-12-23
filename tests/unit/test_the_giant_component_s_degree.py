from __future__ import annotations

import functools
import json
from pathlib import Path

import pytest

from graph_scale_dynamics.decisions import evidence
from graph_scale_dynamics.decisions.every_chain import chain_metrics
from graph_scale_dynamics.measurements import estimators as E
from graph_scale_dynamics.measurements.calibration import erdos_renyi_graph
from graph_scale_dynamics.research import giant_degree as GD
from graph_scale_dynamics.scaleflow.flow import rung_summary
from graph_scale_dynamics.scheduling.base_block import base_sizes

MEAN_DEGREE = 2.6
SEEDS = (1, 2, 3)


@functools.lru_cache(maxsize=None)
def _er_seed(n: int, seed: int) -> dict:
    count, edges = erdos_renyi_graph(n, MEAN_DEGREE, seed=seed)
    adj = E.build_adjacency(count, edges)
    component = E.largest_component(count, adj)
    health = {"n": count, "mean_degree": 2.0 * len(edges) / count, "connected_fraction": len(component) / count,
              **E.graph_structure_metrics(adj, component)}
    giant_degree = 2.0 * health["largest_component_edges"] / len(component)
    as_d_s_read_it_until_761 = {"valid": True, "d_s": giant_degree - 1.0 + 0.01 * (seed - 2), "se": 0.02}
    return {"health": health, "d_s": as_d_s_read_it_until_761}


def test_the_rung_s_giant_degree_is_its_seeds_aggregated_as_the_mean_degree_is():
    seeds = [_er_seed(4096, seed) for seed in SEEDS]
    per_seed = [2.0 * m["health"]["largest_component_edges"]
                / round(m["health"]["connected_fraction"] * m["health"]["n"]) for m in seeds]
    summary = rung_summary(seeds)
    node = summary["giant_mean_degree"]
    assert node["mean"] == pytest.approx(sum(per_seed) / len(per_seed))
    assert node["n_seeds"] == summary["mean_degree"]["n_seeds"] == len(SEEDS)
    assert set(node) == set(summary["mean_degree"])
    old = [{"health": {k: v for k, v in m["health"].items() if k != "largest_component_edges"}, "d_s": m["d_s"]}
           for m in seeds]
    assert rung_summary(old[:1] + seeds[1:])["giant_mean_degree"]["n_seeds"] == len(SEEDS) - 1
    assert rung_summary(old)["giant_mean_degree"] is None
    assert rung_summary(old)["mean_degree"] == summary["mean_degree"]


def test_a_given_chain_chain_carries_its_giant_s_edges_from_its_census():
    metrics = {"health": {"n": 1000},
               "census": {"given": {"n": 1000, "edges": 1300,
                                      "largest_component": {"size": 900, "edges": 1280}}}}
    health = chain_metrics(metrics, "given")["health"]
    assert health["largest_component_edges"] == 1280 and health["connected_fraction"] == 0.9
    summary = rung_summary([dict(chain_metrics(metrics, "given"), d_s={"valid": False})])
    assert summary["giant_mean_degree"]["mean"] == pytest.approx(2 * 1280 / 900)
    assert summary["mean_degree"]["mean"] == pytest.approx(2.6)
