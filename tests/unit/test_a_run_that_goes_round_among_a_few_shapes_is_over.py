from __future__ import annotations

import itertools
import random

import pytest

from graph_scale_dynamics.research import level_shapes as L


def _law(terms, *, cold=True, mix=(0.4, 0.3, 0.3)):
    return {"dsl_version": 1, "init": "empty", "terms": [{"op": op, "params": params, "coeff": {"c0": weight, "scale": "one"}} for op, params, weight in terms],
            "dynamics": {"kind": "equilibrium", "beta": 1.0, "zero_temperature": cold, "locality": 0.0, "sweeps": 10, "move_mix": dict(zip(("add", "delete", "swap"), mix, strict=True))}}


def _ring(*nodes):
    return [tuple(sorted(pair)) for pair in zip(nodes, (*nodes[1:], nodes[0]), strict=True)]


def test_a_shape_is_the_same_whichever_node_carries_which_name():
    draw = random.Random(2)
    edges = [pair for pair in itertools.combinations(range(20), 2) if draw.random() < 0.3]
    for _ in range(5):
        names = draw.sample(range(20), 20)
        assert L.shape(20, [(names[u], names[v]) for u, v in edges]) == L.shape(20, edges)
    assert L.shape(20, edges[1:]) != L.shape(20, edges)
    assert L.shape(6, _ring(*range(6))) != L.shape(6, [*_ring(0, 1, 2), *_ring(3, 4, 5)]), "one ring of six and two of three, two links a node in both"


def test_rings_that_swap_their_links_are_a_few_shapes_and_over():
    two_links = _law([("degree_anchor", {"k": 2}, 1.0)])
    found = L.reached(two_links, 9, _ring(*range(9)))
    assert found["all_seen"] and found["shapes"] == 4 and L.is_over(found), "nine, six and three, five and four, three times three"
    assert L.reached(two_links, 9, _ring(*range(9)), most=2)["all_seen"] is False


def test_a_way_down_that_lies_behind_a_level_move_is_found():
    law = _law([("degree_anchor", {"k": 2}, 1.0), ("triangle_count", {}, -0.1)])
    found = L.reached(law, 9, _ring(*range(9)))
    assert found["way_down"] is not None and found["way_down"] < 0 and not L.is_over(found)
    assert L.is_over(L.reached(law, 9, [*_ring(0, 1, 2), *_ring(3, 4, 5), *_ring(6, 7, 8)]))


def test_it_is_asked_at_zero_temperature_alone():
    warm = _law([("degree_anchor", {"k": 2}, 1.0)], cold=False)
    assert not L.covers(warm, 9) and not L.covers(_law([("degree_anchor", {"k": 2}, 1.0)]), 4096)
    with pytest.raises(ValueError, match="zero temperature"):
        L.reached(warm, 9, _ring(*range(9)))
