from __future__ import annotations

import numpy as np
import pytest

from graph_scale_dynamics.engine.engine import configuration_energy
from graph_scale_dynamics.research import degree_screen as D


def _spec(*terms) -> dict:
    return {"terms": [{"op": op, "params": params, "coeff": {"c0": c0, "scale": "one"}} for op, params, c0 in terms],
            "dynamics": {"zero_temperature": True}}


def test_a_term_that_can_lower_the_energy_takes_the_floor_away():
    degrees = (("degree_anchor", {"k": 5}, 1.0), ("edge_count", {}, -0.5))
    alone = D.floor_per_node(_spec(*degrees), 64)
    assert alone == pytest.approx(min((d - 5) ** 2 - 0.25 * d for d in range(64)))
    assert D.floor_per_node(_spec(*degrees, ("square_count", {}, 0.3)), 64) == pytest.approx(alone)
    assert D.floor_per_node(_spec(*degrees, ("square_count", {}, -0.3)), 64) is None, "squares lower this one"
    assert D.floor_per_node(_spec(*degrees, ("ollivier_curvature", {}, 0.3)), 64) is None, "a curvature has either sign"
    assert D.floor_per_node(_spec(("triangle_count", {}, 1.0)), 64) is None, "no degree term, nothing to name"


def test_no_graph_lies_below_the_floor():
    draw = np.random.RandomState(4)
    ops = [("degree_anchor", {"k": 4}), ("degree_square_sum", {}), ("edge_count", {}), ("wedge_count", {})] + [(op, {}) for op in D.NEVER_BELOW_ZERO]
    for _ in range(25):
        picked = [ops[i] for i in draw.choice(len(ops), 4, replace=False)]
        spec = _spec(*[(op, params, float(abs(draw.normal()) if op in D.NEVER_BELOW_ZERO else draw.normal())) for op, params in picked])
        floor = D.floor_per_node(spec, 24)
        if floor is None:
            assert not D.node_terms(spec)
            continue
        for density in (0.05, 0.2, 0.7, 1.0):
            pairs = np.array([(i, j) for i in range(24) for j in range(i + 1, 24) if draw.rand() < density], dtype=np.int64).reshape(-1, 2)
            assert configuration_energy(spec, 24, pairs) / 24 >= floor - 1e-9, spec
