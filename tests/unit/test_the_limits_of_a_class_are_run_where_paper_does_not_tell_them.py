import math

import pytest

from graph_scale_dynamics.research import class_limits as CL
from graph_scale_dynamics.research import frozen_paper as FP
from graph_scale_dynamics.research import limit_sweep as LS


def law(*terms, swap=0.3, zero=True, beta=1.0, locality=0.5):
    rest = (1.0 - swap) / 2.0
    return {"terms": [{"op": op, "params": {} if k is None else {"k": k}, "coeff": {"c0": c, "scale": "one"}} for op, k, c in terms],
            "dsl_version": 1, "init": "empty", "dynamics": {"kind": "equilibrium", "zero_temperature": zero, "beta": beta, "locality": locality, "move_mix": {"add": rest, "delete": rest, "swap": swap}, "sweeps": 30}}


ANCHORED = law(("degree_anchor_abs", 32, 3.809), ("degree_fourth_sum", None, 0.09606))


def by_least_degree(spec, start, seed):
    return CL.ends_at(CL.least_degree(spec, LS.AT_N))


def test_an_edge_that_is_run_falls_where_the_least_degree_turns():
    sweep = LS.Sweep(ANCHORED, by_least_degree)
    found = sweep.weights()
    assert sweep.base["given"] == CL.STRINGS
    up, down = found[0]["up"], found[0]["down"]
    assert up["same_to"] < 65 * 0.09606 < up["other_at"] and set(up["to"].values()) == {CL.WEB} and up["again"] == up["to"] and up["same_again"]
    assert down["other_at"] < 15 * 0.09606 < down["same_to"] and set(down["to"].values()) == {CL.PIECES}
    assert found[1]["down"]["other_at"] < 3.809 / 65 < found[1]["down"]["same_to"]


def test_a_start_that_cannot_move_is_not_run_and_an_edge_told_on_paper_is_taken_at_once():
    spec = law(("degree_fourth_sum", None, 0.0113654), ("square_count", None, -7.27957475))
    asked = []

    def word(spec, start, seed):
        asked.append(start)
        return CL.PIECES

    sweep = LS.Sweep(spec, word)
    assert sweep.base["fcc"] == LS.KEPT and sweep.base["empty"] == CL.EMPTIES and not {"fcc", "empty"} & set(asked)
    down = sweep.weights()[0]["down"]
    edge = next(edge for edge in CL.limits(spec, LS.AT_N)["parameters"][0]["down"])["at"]
    assert down["other_at"] < edge < down["same_to"] and down["same_to"] - down["other_at"] < 0.07 * (0.0113654 - edge) and down["to"] == {"fcc": CL.PIECES}


def test_beside_an_edge_that_would_take_a_lock_apart_the_locked_start_is_run_once_and_must_not_move():
    spec = law(("degree_fourth_sum", None, 0.0113654), ("square_count", None, -7.27957475))

    def word(spec, start, seed):
        return (CL.EMPTIES if start == "empty" else LS.KEPT) if start != "given" and FP.untouched(spec, start, LS.AT_N) else CL.PIECES

    down = LS.Sweep(spec, word).weights()[0]["down"]
    assert down["to"] == {"fcc": CL.PIECES} and down["proved"] == {"fcc": True}
    moved = LS.Sweep(spec, lambda spec, start, seed: CL.PIECES).weights()[0]["down"]
    assert moved["proved"] == {"fcc": False}, "a wrong call of the proof is said"


def test_a_start_that_two_seeds_end_otherwise_is_left_out():
    sweep = LS.Sweep(ANCHORED, lambda spec, start, seed: CL.WEB if start == "bcc" and seed else CL.STRINGS)
    assert "bcc" not in sweep.base and "bcc" not in sweep.order
    assert not sweep.others(LS.SWAP, 0.9, every=True)


def test_an_edge_that_is_run_is_set_beside_the_ones_worked_out_and_beside_chance():
    sweep = LS.Sweep(ANCHORED, by_least_degree)
    kinds = {(edge["term"], edge["side"]): edge["kind"] for edge in LS.beside_paper(ANCHORED, {"weights": sweep.weights()})}
    assert kinds[("degree_anchor_abs 32", "up")] == LS.TURNS and kinds[("degree_anchor_abs 32", "down")] == LS.TURNS
    spec = law(("degree_fourth_sum", None, 0.0113654), ("square_count", None, -7.27957475))
    lock = LS.beside_paper(spec, {"weights": LS.Sweep(spec, lambda spec, start, seed: CL.PIECES).weights()})
    assert {edge["kind"] for edge in lock} == {LS.LOCK} and all(edge["locked_first"] and edge["again"] for edge in lock)
    assert all(abs(sum(edge["chance"].values()) - 1.0) < 1e-9 and edge["chance"].get(LS.LOCK, 0.0) < 0.5 for edge in lock)
    assert LS.beside_paper(law(("degree_anchor", 4, 1.0), zero=False), {"weights": []}) == []


def test_the_shares_of_the_moves_say_from_where_to_where_nothing_changes():
    def word(spec, start, seed):
        return CL.WEB if start == "square" and spec["dynamics"]["locality"] >= 0.75 else CL.EMPTIES if FP.swap_share(spec) == 0 else CL.STRINGS

    sweep = LS.Sweep(ANCHORED, word)
    locality, swap = sweep.shares(LS.LOCALITY), sweep.shares(LS.SWAP)
    assert (locality["down"]["same_to"], locality["down"]["other_at"], locality["up"]["same_to"], locality["up"]["other_at"], locality["up"]["to"]) == (
        0.0, None, 0.5, 0.75, {"square": CL.WEB})
    assert (swap["down"]["same_to"], swap["down"]["other_at"], swap["up"]["same_to"], swap["up"]["other_at"]) == (0.02, 0.0, 0.97, None)


def test_a_law_at_zero_is_warmed_from_far_below_its_moves_and_a_warm_one_both_ways():
    def word(spec, start, seed):
        warm = not FP.zero_temperature(spec) and 1.0 / spec["dynamics"]["beta"] > 2.0
        return CL.WEB if warm else CL.STRINGS

    up = LS.Sweep(ANCHORED, word).temperature()
    assert up["value"] == 0.0 and up["up"]["same_to"] < 2.0 < up["up"]["other_at"] and "down" not in up
    warm = LS.Sweep(law(("degree_anchor_abs", 32, 3.809), zero=False, beta=1.0), word).temperature()
    assert warm["value"] == 1.0 and warm["up"]["same_to"] < 2.0 < warm["up"]["other_at"] and warm["down"]["other_at"] is None and math.isclose(warm["down"]["same_to"], 0.01)


@pytest.mark.parametrize("found,word", [((33.0, 1.0, 0.1, True), CL.AT_CAP), ((0.05, 0.01, 0.0, False), CL.EMPTIES), ((5.0, 1.0, 0.5, False), LS.KEPT), ((2.0, 0.3, None, False), CL.STRINGS),
                                        ((3.0, 0.4, 0.2, False), CL.PIECES), ((3.0, 0.9, None, False), CL.WEB)])
def test_where_a_start_ended_is_one_word(found, word):
    assert LS.ended(*found) == word


def test_a_changed_weight_keeps_the_others_and_the_moves_still_sum_to_one():
    child = LS.with_parameter(ANCHORED, 1, 0.2)
    assert child["terms"][1]["coeff"]["c0"] == pytest.approx(0.2) and child["terms"][0] == ANCHORED["terms"][0]
    mix = LS.with_parameter(ANCHORED, LS.SWAP, 0.9)["dynamics"]["move_mix"]
    assert sum(mix.values()) == pytest.approx(1.0) and mix["add"] == mix["delete"]
    assert LS.with_parameter(ANCHORED, LS.TEMPERATURE, 0.5)["dynamics"]["beta"] == 2.0
    with pytest.raises(ValueError):
        LS.with_parameter(ANCHORED, "sweeps", 1)


def test_a_word_is_run_on_the_project_s_own_engine_and_ends_at_the_cap_where_the_degree_runs_away():
    from graph_scale_dynamics.engine import engine
    word = LS.OnEngine("a" * 64, engine.run_simulation, n=64, sweeps=400)
    empties = law(("degree_square_sum", None, 1.0))
    assert word(empties, "triangular", 0) == CL.EMPTIES and word(empties, "given", 1) == CL.EMPTIES
    assert word(law(("degree_square_sum", None, -1.0)), "empty", 0) == CL.AT_CAP
    assert word(law(("degree_anchor", 4, 1.0), swap=0.0), "square", 0) == LS.KEPT


class Told:
    def __init__(self, turns: dict[str, float], width: float):
        self.turns, self.width, self.between, self.ran = turns, width, None, []

    def __call__(self, spec, start, seed):
        value = CL.weights(spec, LS.AT_N)[0]
        self.ran.append((start, seed, value))
        turn = self.turns.get(start, math.inf)
        near = (turn, turn + self.width) if value >= turn else (max(value - self.width, 0.0), min(value + self.width, turn - 1e-9))
        self.between = [near, (-math.inf, math.inf)]
        return CL.WEB if value >= turn else CL.STRINGS


def test_a_run_answers_for_every_value_between_which_it_is_the_same_and_closes_the_edge_in():
    spec = law(("degree_anchor", 2, 1.0), ("triangle_count", None, 0.1))
    word = Told({"given": 1.234, "bcc": 1.5}, 0.4)
    sweep = LS.Sweep(spec, word)
    found = sweep.weights()[0]["up"]
    assert found["to"] == {"given": CL.WEB} and found["same_to"] == pytest.approx(1.234, abs=1e-6) and found["other_at"] == pytest.approx(1.234, abs=1e-6)
    assert found["same_to"] < 1.234 <= found["other_at"], "the last value of the one run and the first of the other"
    assert sweep.told > 0 and sweep.runs == len(sweep.said) - sweep.told and len(word.ran) <= sweep.runs, "a value inside a run's own range is not run"
    blind = LS.Sweep(spec, lambda *asked: Told({"given": 1.234, "bcc": 1.5}, 0.4)(*asked))
    halved = blind.weights()[0]["up"]
    assert blind.told == 0 and halved["same_to"] <= found["same_to"] and found["other_at"] <= halved["other_at"], "without it the same edge, wider"


def test_a_run_answers_for_its_own_weight_start_and_seed_alone():
    spec = law(("degree_anchor", 2, 1.0), ("triangle_count", None, 0.1))
    sweep = LS.Sweep(spec, Told({}, 0.4))
    assert sweep.around("given", 0, 0, 1.3) and not sweep.around("given", 0, 0, 1.5) and not sweep.around("given", 7, 0, 1.0)
    assert sweep.around("given", 0, LS.SWAP, 1.0) is None and sweep.around("given", 0, None, 1.0) is None


def test_the_law_as_drawn_is_run_on_five_seeds():
    sweep = LS.Sweep(ANCHORED, lambda spec, start, seed: CL.WEB if start == "bcc" and seed == 3 else CL.STRINGS)
    seeds = sweep.reading()["seeds"]
    assert seeds["bcc"] == {CL.STRINGS: 4, CL.WEB: 1} and all(sum(by.values()) == 5 for by in seeds.values())


def test_the_tool_counts_the_starts_whose_seeds_disagree():
    from tools import class_limits as tool
    made = {"a" * 64: {"seeds": {"empty": {CL.EMPTIES: 5}, "bcc": {CL.STRINGS: 4, CL.WEB: 1}}}, "b" * 64: {"seeds": {"empty": {CL.EMPTIES: 5}}}, "c" * 64: {}}
    said = tool.seeds(made)
    assert "on 5 seeds: 1 of 3 starts end more than one way, on 1 of 2 laws" in said and f"bcc: {CL.STRINGS} 4, {CL.WEB} 1" in said
    assert tool.seeds({"c" * 64: {}}) == "no law was run on more seeds"


def test_the_largest_piece_is_counted_by_its_nodes():
    assert LS.largest_piece(6, [(0, 1), (1, 2), (3, 4)]) == 3 and LS.largest_piece(3, []) == 1
