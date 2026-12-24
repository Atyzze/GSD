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
    assert D.floor_per_node(_spec(*degrees, ("square_count", {}, -0.3)), 64) is None, "squares lower this one, and nothing holds them"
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


LATTICE_LAW = (("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0), ("square_edge_overlap", {}, 1.0))


def _torus(side):
    at = lambda x, y: side * (x % side) + y % side
    return np.array([sorted(pair) for x in range(side) for y in range(side) for pair in ((at(x, y), at(x + 1, y)), (at(x, y), at(x, y + 1)))], dtype=np.int64)


def test_the_square_lattice_stands_on_the_floor_of_the_lattice_law():
    assert D.floor_per_edge(_spec(*LATTICE_LAW), 64) == -2.0 and D.floor_per_node(_spec(*LATTICE_LAW), 64) == -4.0
    for side in (5, 8):
        assert configuration_energy(_spec(*LATTICE_LAW), side * side, _torus(side)) == -4.0 * side * side
    assert configuration_energy(_spec(*LATTICE_LAW), 64, _torus(8)[1:]) > -256.0


def test_no_graph_lies_below_the_floor_of_a_law_whose_squares_and_triangles_pay_and_are_held_by_their_overlap():
    draw, pairs = np.random.RandomState(8), [(i, j) for i in range(12) for j in range(i + 1, 12)]
    for _ in range(12):
        pays = [(op, {}, -3.0 * abs(draw.normal())) for op in ("induced_square_count", "square_count", "triangle_count")]
        spec = _spec(("degree_anchor", {"k": int(draw.randint(2, 7))}, 0.1 + abs(draw.normal())), *pays,
                     *[(op, {}, 0.05 + abs(draw.normal())) for op in ("square_edge_overlap", "triangle_edge_overlap")])
        floor = D.floor_per_node(spec, 12)
        for density in (0.2, 0.5):
            graph = {pair for pair in pairs if draw.rand() < density}
            energy = configuration_energy(spec, 12, sorted(graph))
            for at in draw.permutation(len(pairs)):
                tried = graph ^ {pairs[at]}
                lower = configuration_energy(spec, 12, sorted(tried))
                graph, energy = (tried, lower) if lower <= energy else (graph, energy)
            assert energy / 12 >= floor - 1e-9, spec


TRIANGLE_LAW = (("degree_anchor", {"k": 5}, 1.0), ("induced_square_count", {}, 1.0), ("square_count", {}, -1.0), ("triangle_count", {}, -9.0), ("triangle_edge_overlap", {}, 3.0))


def test_a_square_with_a_chord_is_counted_only_where_it_is_asked_for():
    from graph_scale_dynamics.scaleflow import settled
    at = lambda x, y: 8 * (x % 8) + y % 8
    sheet = np.array(sorted({tuple(sorted((at(x, y), at(x + dx, y + dy)))) for x in range(8) for y in range(8) for dx, dy in ((1, 0), (0, 1), (1, 1))}), dtype=np.int64)
    spec = _spec(*TRIANGLE_LAW)
    assert D.floor_per_node(spec, 64) is None and settled.lowest_of(spec, 64) is None, "every study made before stands on this answer"
    with D.chords_counted():
        assert D.floor_per_node(spec, 64) == pytest.approx(-11.0) and settled.lowest_of(spec, 64) == pytest.approx(-704.0) == pytest.approx(configuration_energy(spec, 64, sheet))
        assert D.floor_per_node(_spec(*LATTICE_LAW), 64) == -4.0
        with D.chords_counted(False):
            assert D.floor_per_node(spec, 64) is None
        assert D.floor_per_node(_spec(("degree_anchor", {"k": 5}, 1.0), ("square_count", {}, -0.3)), 64) is None, "nothing holds these squares"
    assert D.floor_per_node(spec, 64) is None


def test_no_graph_lies_below_the_floor_that_counts_squares_with_a_chord():
    draw, pairs, named = np.random.RandomState(21), [(i, j) for i in range(12) for j in range(i + 1, 12)], 0
    for turn in range(24):
        whole, chordless = -2.0 * abs(draw.normal()), 2.0 * draw.normal()
        spec = _spec(*TRIANGLE_LAW) if turn == 0 else _spec(("degree_anchor", {"k": int(draw.randint(3, 7))}, 0.1 + abs(draw.normal())), ("square_count", {}, whole), ("induced_square_count", {}, chordless), ("triangle_count", {}, -6.0 * draw.rand()),
                     ("triangle_edge_overlap", {}, 0.2 + 3.0 * draw.rand() + (abs(whole) if turn % 3 else 0.0)), ("square_edge_overlap", {}, 0.1 + draw.rand()))
        with D.chords_counted():
            floor = D.floor_per_node(spec, 12)
        if floor is None:
            continue
        named += 1
        for density in (0.2, 0.5, 0.9):
            graph = {pair for pair in pairs if draw.rand() < density}
            energy = configuration_energy(spec, 12, sorted(graph))
            for at in [*draw.permutation(len(pairs)), *draw.permutation(len(pairs))]:
                tried = graph ^ {pairs[at]}
                lower = configuration_energy(spec, 12, sorted(tried))
                graph, energy = (tried, lower) if lower <= energy else (graph, energy)
            assert energy / 12 >= floor - 1e-9, spec
    assert named >= 16
