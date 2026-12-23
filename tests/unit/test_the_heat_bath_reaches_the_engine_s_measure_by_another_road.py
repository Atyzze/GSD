from __future__ import annotations

import math
import random
import shutil

import numpy as np
import pytest

from graph_scale_dynamics.dsl.dsl import SCALES
from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import exact_moves, heat_bath
from graph_scale_dynamics.research import heat_bath_beside as B

pytestmark = pytest.mark.skipif(shutil.which("cc") is None and shutil.which("gcc") is None, reason="this machine has no C compiler")


def _law(*terms, beta=1.1, zero_temperature=False, scale="one") -> dict:
    scaled = {"scale": scale, **({"p": -0.5} if scale == "power" else {})}
    return {"terms": [{"op": op, "params": {} if k is None else {"k": k}, "coeff": {"c0": coupling, **scaled}} for op, coupling, k in terms],
            "dynamics": {"kind": "equilibrium", "beta": beta, "zero_temperature": zero_temperature, "locality": 0.3, "sweeps": 30,
                         "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}}


def _anchor(op):
    return 3 if op.startswith("degree_anchor") else None


MIXED = _law(("edge_count", 0.3, None), ("triangle_count", -0.8, None), ("square_edge_overlap", 0.15, None), ("degree_anchor", 0.1, 3))
EVERY_TERM = _law(*[(op, 0.1 + 0.07 * at, _anchor(op)) for at, op in enumerate(heat_bath.TERMS)])


TWO_ANCHORS = _law(("degree_anchor", 0.4, 1), ("degree_fourth_sum", 0.01, None), ("degree_anchor", -0.3, 3), ("degree_anchor_abs", 0.2, 2), ("degree_anchor_abs", 0.5, 4))


@pytest.mark.parametrize("spec", [*[_law((op, 0.7, _anchor(op))) for op in heat_bath.TERMS], EVERY_TERM, TWO_ANCHORS, *[_law(("square_count", 0.7, None), scale=scale) for scale in SCALES]])
def test_each_pair_changes_the_energy_by_what_the_definitions_say(spec):
    G = exact_moves.graphs(5)
    energy = {kind: exact_moves.energy_by_definition(spec, 5, G.edges(kind)) for kind in G.kinds}
    for kind in G.kinds:
        expected = [energy[G.first[kind | 1 << at]] - energy[G.first[kind & ~(1 << at)]] for at in range(len(G.pairs))]
        assert heat_bath.changes(spec, 5, G.edges(kind)) == pytest.approx(expected, abs=1e-9)


@pytest.mark.parametrize("op", [op for op in heat_bath.TERMS if op != "edge_count"])
def test_the_rates_kept_from_event_to_event_are_those_of_the_graph_it_ends_on(op):
    law, n = _law(("degree_anchor", 0.2, 4), ("degree_anchor", 0.1, 5), (op, 0.03 if op != "degree_fourth_sum" else 1e-4, _anchor(op)), beta=0.5), 70
    done = heat_bath.run(law, n, [], 2, span=heat_bath.FOREVER, most=700)
    afresh = heat_bath.run(law, n, done["edges"], 2, span=heat_bath.FOREVER, most=0)
    assert done["events"] == 700 and len(done["edges"]) > n
    assert done["rate_left"] == pytest.approx(afresh["rate_left"], rel=1e-12)


def test_a_larger_graph_changes_as_the_engine_says():
    rng, n = random.Random(4), 70
    edges = sorted({(min(a, b), max(a, b)) for a, b in ((rng.randrange(n), rng.randrange(n)) for _ in range(260)) if a != b})
    found, pairs = heat_bath.changes(EVERY_TERM, n, edges), [(a, b) for a in range(n) for b in range(a + 1, n)]
    for at in rng.sample(range(len(pairs)), 60):
        without = [edge for edge in edges if edge != pairs[at]]
        expected = E.configuration_energy(EVERY_TERM, n, [*without, pairs[at]]) - E.configuration_energy(EVERY_TERM, n, without)
        assert found[at] == pytest.approx(expected, rel=1e-9, abs=1e-6)


def test_a_long_run_spends_its_time_in_each_graph_as_boltzmann_says():
    G, n = exact_moves.graphs(4), 4
    energy = {kind: exact_moves.energy_by_definition(MIXED, n, G.edges(kind)) for kind in G.kinds}
    weight = np.array([math.exp(-1.1 * energy[G.first[graph]]) for graph in range(len(G.first))])
    weight /= weight.sum()
    expected = {"edges": weight @ [len(G.edges(graph)) for graph in range(len(G.first))],
                "triangles": weight @ [exact_moves.counted(n, G.edges(graph), "triangle_count") for graph in range(len(G.first))],
                "energy": weight @ [energy[G.first[graph]] for graph in range(len(G.first))] - energy[0]}
    done = heat_bath.run(MIXED, n, [], 3, burn=50, span=100_000, batches=40)
    mean, error = done["means"].mean(axis=0), done["means"].std(axis=0, ddof=1) / math.sqrt(40)
    for name, value in expected.items():
        at = heat_bath.KEPT.index(name) - 1
        assert abs(mean[at] - value) < 4 * error[at] < 0.05, name


def test_the_two_mechanisms_settle_on_the_same_graphs_above_zero_temperature():
    law, n = _law(("wedge_count", 1.0, None), ("triangle_count", -0.5, None), beta=0.6), 64
    rng, runner, held, by_the_engine = random.Random(8), B.runner_of("c"), [], []
    held = B.chain(runner, law, n, held, rng, 1000 * n)["edges"]
    for _batch in range(20):
        done = B.chain(runner, law, n, held, rng, 500 * n, 50)
        held = done["edges"]
        by_the_engine.append(np.mean([point["edges"] for point in done["points"]]))
    bath = heat_bath.run(law, n, [], 8, burn=30, span=300, batches=20)["means"][:, 0]
    error = math.hypot(np.std(by_the_engine, ddof=1), np.std(bath, ddof=1)) / math.sqrt(20)
    assert abs(np.mean(by_the_engine) - np.mean(bath)) < 4 * error < 1.0


def test_at_zero_temperature_it_knows_when_nothing_can_move():
    law = _law(("edge_count", -1.0, None), ("wedge_count", 0.7, None), zero_temperature=True)
    done = heat_bath.run(law, 40, [], 1, span=heat_bath.FOREVER)
    assert done["ended"] == "at_rest" and done["rate_left"] == 0 and done["events"] >= len(done["edges"]) > 0
    present = {tuple(edge) for edge in done["edges"]}
    pairs = [(a, b) for a in range(40) for b in range(a + 1, 40)]
    assert all((-change if pair in present else change) > 0 for pair, change in zip(pairs, heat_bath.changes(law, 40, done["edges"]), strict=True))


def test_a_law_of_level_moves_ends_apart_at_zero_temperature_and_alike_when_cold():
    n, ends = 256, {}
    for name, zero, beta in (("cold", False, 100.0), ("zero", True, 2.0)):
        law = _law(("wedge_count", 7.4, None), beta=beta, zero_temperature=zero)
        ends[name] = 2 * len(B.chain(B.runner_of("c"), law, n, [], random.Random(1), 2000 * n)["edges"]) / n
    bath = 2 * len(heat_bath.run(_law(("wedge_count", 7.4, None), zero_temperature=True), n, [], 1, span=200)["edges"]) / n
    assert ends["zero"] < 0.3 and ends["cold"] > 0.8 and bath > 0.8


def test_what_it_cannot_run_is_refused():
    with pytest.raises(ValueError, match="2 to 1,024 nodes"):
        heat_bath.changes(MIXED, 1025, [])
    with pytest.raises(ValueError, match="ollivier_curvature"):
        heat_bath.changes(_law(("ollivier_curvature", 1.0, None)), 8, [])
    with pytest.raises(ValueError, match="twice"):
        heat_bath.changes(MIXED, 8, [(0, 1), (1, 0)])


def test_a_law_that_fills_the_graph_is_stopped_at_the_cap_and_a_long_run_at_its_seconds():
    fills = heat_bath.run(_law(("edge_count", -1.0, None)), 40, [], 1, span=heat_bath.FOREVER, cap=8.0)
    assert fills["ended"] == "mean_degree_cap" and len(fills["edges"]) == 161
    assert heat_bath.run(MIXED, 40, [], 1, span=heat_bath.FOREVER, seconds=0.05)["ended"] == "seconds"
    assert heat_bath.run(MIXED, 40, [], 1, span=heat_bath.FOREVER, most=500)["events"] == 500
