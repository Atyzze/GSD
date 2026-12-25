from __future__ import annotations

import copy
import math
import random

import pytest

from graph_scale_dynamics.operations import hand_crafted as H
from graph_scale_dynamics.research import babe_draws

BABE = {"dsl_version": 1, "init": "empty", "terms": [{"op": op, "params": params, "coeff": {"c0": weight, "scale": "one"}} for op, params, weight in (("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0), ("square_edge_overlap", {}, 1.0))],
        "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "locality": 0.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}}


def _mixed(add: float, cut: float, swap: float) -> dict:
    spec = copy.deepcopy(BABE)
    spec["dynamics"]["move_mix"] = {"add": add, "delete": cut, "swap": swap}
    return spec


def test_a_changed_mix_is_said_by_its_swaps_and_whole_where_adds_and_cuts_differ():
    assert H.changed(BABE, _mixed(0.25, 0.25, 0.5)) == ["swaps 0.15 to 0.5"]
    assert H.changed(BABE, _mixed(0.7, 0.15, 0.15)) == ["moves 42.5% add, 42.5% cut, 15% swap to 70% add, 15% cut, 15% swap"]


@pytest.mark.parametrize("mix", [(0.425, 0.425, 0.15), (0.7, 0.2, 0.1), (0.05, 0.8, 0.15)])
def test_the_drawing_engine_weighs_adds_and_cuts_by_how_often_each_is_tried(mix):
    n, beta, spec = 25, 4.0, _mixed(*mix)
    if not babe_draws.covers(spec, n):
        pytest.skip("this processor has not what the engine needs")
    drawn, held, edges = random.Random(5), [0] * n, set()
    while len(edges) < 46:
        a, b = sorted(drawn.sample(range(n), 2))
        if (a, b) not in edges and max(held[a], held[b]) < 6:
            edges.add((a, b))
            held[a], held[b] = held[a] + 1, held[b] + 1
    edges = sorted(edges)
    pairs, links, seen = n * (n - 1) // 2, len(edges), {"added": 0, "deleted": 0}
    for (kind, *_who), (price, chance) in babe_draws.told(spec, n, edges)["moves"].items():
        if kind not in seen:
            continue
        there, back, now, after = (mix[0], mix[1], pairs - links, links + 1) if kind == "added" else (mix[1], mix[0], links, pairs - links + 1)
        assert chance == pytest.approx(there / now * min(1.0, math.exp(-beta * price) * back * now / (there * after)), rel=1e-9)
        seen[kind] += 1
    assert min(seen.values()) > 0
