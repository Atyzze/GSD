from __future__ import annotations

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.measurements import random_starts
from graph_scale_dynamics.measurements.calibration import control_family_edges
from graph_scale_dynamics.research import frozen_paper as FP
from graph_scale_dynamics.scaleflow import engine_door
from tools import frozen_on_paper as T

LATTICES = (("square", "periodic_square_lattice"), ("triangular", "periodic_triangular_lattice"))


def _term(op, c0, **params):
    return {"op": op, "params": params, "coeff": {"c0": c0, "scale": "one"}}


def _law(terms, swap: float = 0.0, zero: bool = True) -> dict:
    rest = (1.0 - swap) / 2.0
    return dsl.normalize({"dsl_version": 1, "init": "empty", "terms": terms,
                          "dynamics": {"kind": "equilibrium", "beta": 1.0, "zero_temperature": zero, "sweeps": 6,
                                       "move_mix": {"add": rest, "delete": rest, "swap": swap}}})


DEGREE_FOUR = _law([_term("degree_anchor", 1.0, k=4)])
DEGREE_FOUR_SWAPPING = _law([_term("degree_anchor", 1.0, k=4)], swap=0.3)
MIXED = _law([_term("degree_anchor", 0.3, k=6), _term("triangle_count", -0.2), _term("square_count", 0.1)], swap=0.2)


def _run(spec: dict, n: int = 64) -> dict[str, dict]:
    family = random_starts.family(5.0)
    out = engine_door.run_simulation(
        spec, n, 0, target_sweeps=6, given_start={"family": family, "edges": control_family_edges(family, n, seed=0)},
        more_given=[{"name": name, "family": found, "edges": control_family_edges(found, n, seed=0)}
                    for name, found in LATTICES])
    return {row["start"]: row["acceptance"]["accepted"] for row in out["chains"]}


def test_a_lattice_is_untouched_on_paper_exactly_where_the_engine_takes_no_move_on_it():
    square, triangular = FP.reading(DEGREE_FOUR, "square", 64), FP.reading(DEGREE_FOUR, "triangular", 64)
    assert square["untouched"] is True and square["least"] == 2.0 and square["by"] == FP.DELETE
    assert square["why"] == "every single move raises the energy, the least by 2 (a delete)"
    assert square["moves"] == {"delete": {"moves": 4, "least": 2.0, "not_rising": 0},
                               "add": {"moves": 59, "least": 2.0, "not_rising": 0}}, "every move from one node"
    assert triangular["untouched"] is False and triangular["why"] == "a delete does not raise the energy (-6): it is taken"
    accepted = _run(DEGREE_FOUR)
    assert sum(accepted["square"].values()) == 0 and sum(accepted["triangular"].values()) > 0, (
        "the engine agrees: at zero temperature a move is taken when the energy does not rise")
    assert FP.untouched(DEGREE_FOUR, "square", 64) is True and FP.untouched(DEGREE_FOUR, "triangular", 64) is False


def test_a_swap_that_leaves_the_energy_as_it_was_is_taken_so_a_degree_law_that_swaps_rewires_its_lattice():
    found = FP.reading(DEGREE_FOUR_SWAPPING, "square", 64)
    assert found["untouched"] is False and found["by"] == FP.SWAP and found["moves"]["swap"]["least"] == 0.0
    assert found["why"] == "a swap does not raise the energy (0): it is taken"
    assert found["moves"]["delete"]["not_rising"] == 0 and found["moves"]["add"]["not_rising"] == 0
    accepted = _run(DEGREE_FOUR_SWAPPING)["square"]
    assert accepted["swap"] > 0 and accepted["add"] == accepted["delete"] == 0, "the engine: swaps only, its degree kept"
    quick = FP.reading(_law([_term("degree_anchor", 1.0, k=3)], swap=0.3), "square", 64, whole=False)
    assert FP.SWAP not in quick["moves"] and quick["untouched"] is False, "a toggle already taken: the swaps are not read"


def test_at_a_finite_temperature_the_paper_says_nothing():
    found = FP.reading(_law([_term("degree_anchor", 1.0, k=4)], zero=False), "square", 64)
    assert found["untouched"] is None and found["why"] == FP.NOT_AT_ZERO and found["least"] == 2.0


@pytest.mark.parametrize("name", ["square", "triangular", "cubic", "bcc", "fcc", "tesseract"])
def test_one_node_stands_for_every_node_of_a_lattice_start(name):
    state, apply_edge = FP.lattice_state(MIXED, FP.lattice_edges(name, 256), 256)
    first, other = FP.toggles(state, apply_edge, 0), FP.toggles(state, apply_edge, 101)
    assert sorted(first[FP.DELETE]) == pytest.approx(sorted(other[FP.DELETE]))
    assert sorted(first[FP.ADD]) == pytest.approx(sorted(other[FP.ADD]))


def test_the_swaps_read_near_one_node_give_the_least_change_of_every_swap_of_the_lattice():
    n = 64
    state, apply_edge = FP.lattice_state(MIXED, FP.lattice_edges("square", n), n)
    near = FP.swaps(MIXED, state, apply_edge, n, 0)
    from graph_scale_dynamics.dsl.dsl import coefficient
    from graph_scale_dynamics.engine.engine import NODE_OPS
    terms = [(term["op"], coefficient(term, n)) for term in MIXED["terms"] if term["op"] not in NODE_OPS]
    edges = sorted({(min(u, v), max(u, v)) for u in range(n) for v in state.adj[u]})
    every = []
    for a, b in [(0, v) for v in sorted(state.adj[0])]:
        for c, d in edges:
            if len({a, b, c, d}) != 4:
                continue
            for n1, n2 in (((a, c), (b, d)), ((a, d), (b, c))):
                if n1[1] not in state.adj[n1[0]] and n2[1] not in state.adj[n2[0]]:
                    every.append(FP._swap_change(state, apply_edge, terms, (a, b), (c, d), n1, n2))
    assert min(near) == pytest.approx(min(every)) and len(near) <= len(every)
    assert sorted({(min(u, v), max(u, v)) for u in range(n) for v in state.adj[u]}) == edges, "the lattice is put back"
    assert FP.steps_from(state.adj, [0], 1) == {0: 0, **{v: 1 for v in state.adj[0]}}
    assert FP.steps_from(state.adj, [0], 64)[FP.farthest_from(state.adj, 0)] == 8


def _entry(spec: dict, **moved) -> dict:
    def side(values):
        return {"mean_degree": {"mean": 4.0}, "giant_fraction": {"mean": 1.0}, "ended_at_cap": {"seeds": 0, "of": 3},
                "moved": {"median": sorted(values)[1], "values": list(values), "seeds": 3, "of": 3}}
    return {"code": "S1", "spec": spec,
            "chains": {"rungs": [{"n": n, "more_given": {name: side(values) for name, values in moved.items()}}
                                 for n in (1024, 4096)]}}


def test_the_reader_sets_the_paper_beside_what_the_fleet_ran():
    laws = {"a" * 64: _entry(DEGREE_FOUR, square=(0.0, 0.0, 0.0), triangular=(2.0, 2.1, 2.2)),
            "b" * 64: _entry(DEGREE_FOUR_SWAPPING, square=(0.0, 0.0, 0.0), triangular=(2.0, 2.1, 2.2))}
    assert T.seen(laws["a" * 64], "square", 4096) is True and T.seen(laws["a" * 64], "triangular", 4096) is False
    assert T.seen(laws["a" * 64], "bcc", 4096) is None, "not read: not compared"
    paper = T.on_paper(laws, 64, workers=1)
    assert paper[("a" * 64, "square")]["untouched"] is True and paper[("b" * 64, "square")]["by"] == FP.SWAP
    found = T.compared(laws, paper, 4096)
    assert found["compared"] == 4 and found["agree"] == 3 and found["tally"][T.SEEN_ONLY] == 1
    assert found["tally"]["not compared"] == 8 and found["by_lattice"]["square"] == {T.BOTH: 1, T.SEEN_ONLY: 1}
    assert found["apart"] == [{"code": "S1", "law": "b" * 64, "start": "square", "which": T.SEEN_ONLY, "least": 0.0,
                               "by": FP.SWAP}], "where the paper and the run part, the law and the move are named"
