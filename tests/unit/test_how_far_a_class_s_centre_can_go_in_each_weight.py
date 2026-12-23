import copy
import json

import pytest

from graph_scale_dynamics.research import class_limits as CL
from graph_scale_dynamics.research import frozen_paper as FP

MIX = {"add": 0.35, "delete": 0.35, "swap": 0.3}


def law(*terms, swap=0.3, zero=True, beta=1.0):
    rest = (1.0 - swap) / 2.0
    return {"terms": [{"op": op, "params": {} if k is None else {"k": k}, "coeff": {"c0": c, "scale": "one"}} for op, k, c in terms],
            "dynamics": {"zero_temperature": zero, "beta": beta, "locality": 0.5, "move_mix": {"add": rest, "delete": rest, "swap": swap}, "sweeps": 30}}


LOCKS_FCC = law(("degree_fourth_sum", None, 0.0113654), ("square_count", None, -7.27957475))


def with_weight(spec, i, value):
    out = copy.deepcopy(spec)
    out["terms"][i]["coeff"]["c0"] = value
    return out


def test_every_edge_of_a_lock_is_where_the_proof_turns():
    found = CL.limits(LOCKS_FCC)
    assert found["locked"] == ["empty", "fcc"] and found["zero_temperature"]
    seen = 0
    for row in found["parameters"]:
        for side in ("down", "up"):
            for edge in row[side]:
                if edge["does"] == "ends" or edge["at"] == 0:
                    continue
                near = abs(edge["at"]) * 1e-6
                said = [FP.untouched(with_weight(LOCKS_FCC, row["term"], edge["at"] + step), edge["start"], CL.AT_N) for step in (-near, near)]
                inside_first = (side == "down") == (edge["does"] == CL.ENTERS)
                assert said == ([True, False] if inside_first else [False, True]), (edge, said)
                seen += 1
    assert seen >= 6


def test_an_edge_is_said_as_an_inequality_of_the_weights():
    page = CL.page(LOCKS_FCC)
    assert page["formulas"]["fcc"] == ["7825 w(degree_fourth_sum) + 12 w(square_count) > 0", "-6095 w(degree_fourth_sum) - 11 w(square_count) > 0"]
    fourth = page["weights"][0]
    assert fourth["down"][0]["start"] == "fcc" and fourth["up"][0]["start"] == "fcc" and fourth["up"][1] == {
        "at": pytest.approx(0.0132893, rel=1e-5), "start": "bcc", "does": "is locked", "by": "add", "held_while": "4930 w(degree_fourth_sum) + 9 w(square_count) > 0"}
    assert json.loads(json.dumps(page)) == page


def test_with_no_swaps_a_lattice_that_only_a_swap_would_take_apart_is_locked():
    target = (("degree_anchor", 6, 1.0),)
    assert CL.limits(law(*target))["locked"] == [] and set(CL.limits(law(*target, swap=0.0))["locked"]) == {"triangular", "cubic"}


def test_what_a_free_start_comes_to_turns_where_the_least_degree_does():
    strings = law(("degree_anchor", 2, 1.0), ("edge_count", None, 0.5))
    assert CL.least_degree(strings) == 2
    edges = CL.limits(strings)["parameters"][1]
    up = next(edge for edge in edges["up"] if edge["does"] == "ends")
    down = next(edge for edge in edges["down"] if edge["does"] == "ends")
    assert (up["to"], down["to"]) == (CL.PIECES, CL.WEB) and up["at"] == pytest.approx(2.0) and down["at"] == pytest.approx(-2.0)
    assert CL.least_degree(with_weight(strings, 1, 1.99)) == 2 and CL.least_degree(with_weight(strings, 1, 2.01)) == 1


def test_a_law_at_a_finite_temperature_has_no_edge_on_paper_and_says_so():
    page = CL.page(law(("degree_anchor", 3, 2.0), zero=False))
    assert page["weights"] == [] and page["why"] == FP.REASONS[FP.HEAT]


def test_a_locked_lattice_stays_as_long_as_no_move_is_taken_and_the_heat_that_takes_one_is_said():
    held = CL.page(LOCKS_FCC)["heat"]
    assert set(held) == {"empty", "fcc"} and 0 < held["empty"] < held["fcc"]
    warm = copy.deepcopy(LOCKS_FCC)
    warm["dynamics"].update(zero_temperature=False, beta=1.0 / (held["fcc"] * 0.99))
    assert FP.odds(warm, "fcc", CL.AT_N, CL.MOVES) < 0
    warm["dynamics"]["beta"] = 1.0 / (held["fcc"] * 1.01)
    assert FP.odds(warm, "fcc", CL.AT_N, CL.MOVES) == 0.0
