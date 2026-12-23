from __future__ import annotations

import math

import pytest

from graph_scale_dynamics.dsl.dsl import OPERATORS
from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import exact_moves as X


def _law(*terms, beta=1.3) -> dict:
    return {"terms": [{"op": op, "params": {} if k is None else {"k": k}, "coeff": {"c0": coupling, "scale": "one"}} for op, coupling, k in terms],
            "dynamics": {"beta": beta}}


MIXED = _law(("edge_count", 0.2, None), ("triangle_count", -0.35, None), ("square_edge_overlap", 0.11, None), ("degree_anchor", 0.1, 3))


@pytest.mark.parametrize("moves", sorted(X.MOVES))
@pytest.mark.parametrize("nodes,expected", [(4, 71), (5, 396)])
def test_every_move_between_graphs_of_four_and_five_nodes_is_in_balance(moves, nodes, expected):
    found = X.balance(MIXED, nodes, X.MOVES[moves])
    assert found["holds"], found
    assert found["moves_checked"] == expected if moves != "local walk" else 0 < found["moves_checked"] < expected


@pytest.mark.parametrize("op", sorted(OPERATORS))
@pytest.mark.parametrize("moves", ["half local", "local walk"])
def test_every_term_alone_is_in_balance_and_its_energy_is_its_definition_s(op, moves):
    found = X.balance(_law((op, 0.07, 2 if "k" in OPERATORS[op]["params"] else None)), 4, X.MOVES[moves])
    assert found["holds"], found


@pytest.mark.parametrize("moves", sorted(X.MOVES))
@pytest.mark.parametrize("fault", X.FAULTS)
def test_a_planted_fault_is_out_of_balance(moves, fault):
    found = X.balance(MIXED, 4, X.MOVES[moves], fault=fault)
    assert not found["holds"] and found["out_of_balance"] > 0.1


def test_a_return_too_rare_for_a_number_to_hold_is_counted_and_not_called_one_way():
    found = X.balance(_law(("degree_anchor", 50.0, 3), beta=20.0), 4, X.MOVES["global"])
    assert found["holds"] and found["return_too_rare_to_hold"] > 0 == found["one_way"]


def test_the_engine_is_put_back_when_the_check_ends_or_fails():
    sample = E.GraphState.sample_non_edge
    X.balance(MIXED, 4, X.MOVES["global"])
    with pytest.raises(RuntimeError, match="in the middle"), X.every_branch_open():
        assert E.math is not math and E.GraphState.sample_non_edge is not sample
        raise RuntimeError("in the middle")
    assert E.math is math and E.GraphState.sample_non_edge is sample


def test_zero_temperature_is_the_cold_limit_but_for_level_moves_over_the_whole_graph():
    costs_a_shared_node = _law(("wedge_count", 7.4, None))
    found = X.zero_temperature_beside_the_cold_limit(costs_a_shared_node, 4, X.MOVES["global"])
    assert found["level_moves_apart"] > 0 and found["other_moves_apart"] == 0
    never_level = _law(("edge_count", 0.7, None), ("wedge_count", 0.013, None))
    found = X.zero_temperature_beside_the_cold_limit(never_level, 4, X.MOVES["global"])
    assert found["level_moves_apart"] == found["other_moves_apart"] == 0


def test_only_graphs_few_enough_to_list_are_checked():
    with pytest.raises(ValueError, match="2 to 6 nodes"):
        X.balance(MIXED, 7, X.MOVES["global"])
