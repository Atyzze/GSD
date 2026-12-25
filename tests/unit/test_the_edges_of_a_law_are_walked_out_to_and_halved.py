from __future__ import annotations

import math
import random

import pytest

from graph_scale_dynamics.dsl.dsl import fingerprint, normalize, validate
from graph_scale_dynamics.research import class_limits as CL
from graph_scale_dynamics.research import edges_of_a_law as W

STARTS = 7


def _spec(**dynamics) -> dict:
    term = lambda op, c0, **params: {"op": op, "params": params, "coeff": {"c0": c0, "scale": "one"}}
    return normalize({"dsl_version": 1, "init": "empty", "terms": [term("degree_anchor", 5.0, k=4), term("induced_square_count", -6.0), term("square_edge_overlap", 1.0)],
                      "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "locality": 0.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}, **dynamics}})


def _parts(spec: dict) -> dict:
    held = {term["op"]: term for term in spec["terms"]}
    mix = spec["dynamics"]["move_mix"]
    return {"a": held.get("degree_anchor", {"coeff": {"c0": 0.0}})["coeff"]["c0"], "k": held.get("degree_anchor", {"params": {"k": 0}})["params"]["k"], "b": -held.get("induced_square_count", {"coeff": {"c0": 0.0}})["coeff"]["c0"],
            "c": held.get("square_edge_overlap", {"coeff": {"c0": 0.0}})["coeff"]["c0"], "beta": spec["dynamics"]["beta"], "swap": mix["swap"], "in": mix["add"] / (mix["add"] + mix["delete"])}


class World:
    def __init__(self, does, seed: int = 1, noise: float = 0.0):
        self.does, self.draw, self.noise, self.tallies, self.asked = does, random.Random(seed), noise, {}, {}

    def run(self, values: dict, seeds: int) -> str:
        spec = W.with_values(_spec(), values)
        law, part = fingerprint(spec), _parts(spec)
        tally = self.tallies.setdefault(law, W.Tally())
        while tally.asked < STARTS * seeds:
            tally.asked += 1
            word = W.FLAT if self.does(part) != (self.draw.random() < self.noise) else "a web"
            tally.words[word] += 1
            tally.seconds.append(5.0)
            if word == W.FLAT:
                tally.sweeps.append(math.exp(self.draw.gauss(15, 1.2)) * (1.0 - 0.8 * part["swap"]) * (1.0 + abs(part["beta"] - 3.4)))
        self.asked[law] = {"values": values}
        return law

    def walked(self, most: int = 40) -> tuple[W.Walk, dict, int]:
        self.run({}, W.AGAIN)
        for turn in range(most):
            walk = W.Walk(_spec(), W.FLAT, self.tallies, STARTS)
            edges = walk.edges()
            if not walk.asks:
                return walk, edges, turn
            for one in walk.asks.values():
                self.run(one["values"], one["seeds"])
        raise AssertionError("it never came to an end")


def test_each_edge_is_closed_in_to_a_twenty_fifth_of_the_value_and_run_on_as_many_seeds_again():
    world = World(lambda p: p["a"] > 1.1 and p["c"] > 0 and 4.6 < p["b"] / p["c"] < 7.4 and p["beta"] > 2.8 and p["k"] == 4 and abs(p["in"] - 0.5) < 0.1)
    walk, edges, turns = world.walked()
    assert W.all_closed(edges) and turns < 12 and len(world.tallies) < 110
    for name, side, at in (("degree_anchor", "down", 1.1), ("induced_square_count", "down", -4.6), ("induced_square_count", "up", -7.4), ("square_edge_overlap", "down", 6 / 7.4), ("square_edge_overlap", "up", 6 / 4.6), ("beta", "down", 2.8), (W.IN_SHARE, "up", 0.6), (W.IN_SHARE, "down", 0.4)):
        found = edges[name][side]
        low, high = sorted((found["held_to"], found["lost_at"]))
        assert low <= at <= high and high - low <= 0.0401 * abs(edges[name]["own"]) + 1e-9, (name, side, found)
        assert found["at_held"]["asked"] == found["at_lost"]["asked"] == STARTS * W.AGAIN
    assert (edges["degree_anchor degree"]["down"]["lost_at"], edges["degree_anchor degree"]["up"]["lost_at"]) == (3, 5)
    assert edges["degree_anchor"]["up"] | {"at_held": None} == {"held_to": 20.0, "lost_at": None, "closed": True, "at_held": None, "at_lost": None} and "down" not in edges[W.LOCALITY]
    assert edges["swaps"]["down"]["held_to"] == 0.0 and edges["swaps"]["up"]["held_to"] < 1.0


@pytest.mark.parametrize("seed", range(6))
def test_seeds_that_end_otherwise_now_and_then_move_no_edge_far(seed):
    world = World(lambda p: p["beta"] > 2.8 and p["c"] < 1.3, seed=seed, noise=0.1)
    _walk, edges, _turns = world.walked()
    assert W.all_closed(edges) and 2.4 <= edges["beta"]["down"]["lost_at"] < edges["beta"]["down"]["held_to"] <= 3.2 and 1.2 <= edges["square_edge_overlap"]["up"]["held_to"] <= 1.4


def test_what_is_owed_is_asked_once_and_a_law_that_is_given_up_is_lost():
    walk = W.Walk(_spec(), W.FLAT, {}, STARTS)
    assert not W.all_closed(walk.edges()) and all(one["seeds"] == W.SEEDS for one in walk.asks.values())
    assert len(walk.asks) == len({W.fingerprint(W.with_values(_spec(), one["values"])) for one in walk.asks.values()}) > 40
    some = next(iter(walk.asks))
    again = W.Walk(_spec(), W.FLAT, {}, STARTS, given_up=[some])
    again.edges()
    assert some not in again.asks and again.look(walk.asks[some]["values"], 99) == W.LOST


def test_a_value_is_told_as_soon_as_half_its_seeds_are_in():
    assert W.standing(None, W.FLAT, 7) == W.ASK == W.standing(W.Tally(asked=27), W.FLAT, 7)
    tally = W.Tally(asked=28)
    tally.words.update({W.FLAT: 13, "a web": 14})
    assert W.standing(tally, W.FLAT, 7) == W.OPEN and W.standing(tally, W.FLAT, 7, W.AGAIN) == W.ASK
    tally.words[W.FLAT] += 1
    assert W.standing(tally, W.FLAT, 7) == W.HELD
    tally.words.update({W.FLAT: -1, W.LATE: 1})
    assert W.standing(tally, W.FLAT, 7) == W.LOST


def test_every_law_that_is_tried_is_a_law_the_program_takes():
    from graph_scale_dynamics.operations import campaign_control as control
    budget = int(control.shipped_spec().get("complexity_budget") or 6)
    for spec in (_spec(), _spec(locality=0.5), _spec(move_mix={"add": 0.5, "delete": 0.5, "swap": 0.0}), _spec(move_mix={"add": 0.6, "delete": 0.3, "swap": 0.1})):
        walk = W.Walk(spec, W.FLAT, {}, STARTS)
        edges = walk.edges()
        for values in [*(one["values"] for one in walk.asks.values()), *W.next_tries({}, {name: dict(found, **{side: dict(found[side], held_to=(found["own"] + 1) / 2 if name == "swaps" else found["own"] * 1.1) for side in ("up", "down") if side in found}) for name, found in edges.items() if name != W.LOCALITY})]:
            made = W.with_values(spec, values)
            assert validate(made, complexity_budget=budget) == [], values
            assert sum(made["dynamics"]["move_mix"].values()) == pytest.approx(1.0)
        assert fingerprint(W.with_values(spec, {})) == fingerprint(spec)


def test_the_best_values_are_put_together_and_then_stepped_round():
    world = World(lambda p: p["a"] > 1.1 and p["beta"] > 2.8)
    walk, edges, _turns = world.walked()
    best = W.best_values(walk, world.asked)
    assert best[0][0] == "swaps" and best[0][2] > 1.5 and all(gain >= W.GAIN for _name, _value, gain in best)
    tries = W.first_tries(walk, edges, world.asked)
    assert all(len(one) > 1 for one in tries) and len(tries) >= 1
    for values in tries:
        world.run(values, W.SEEDS)
    [(law, slow), *_rest] = W.fastest(world.tallies, W.FLAT, world.tallies, STARTS * W.SEEDS)
    assert slow < W.slow_sweeps(world.tallies[fingerprint(_spec())], W.FLAT) / 2
    round_it = W.next_tries(world.asked[law]["values"], edges)
    assert round_it and all(W.between(edges, name)[0] - 1e-3 <= value <= W.between(edges, name)[1] + 1e-3 for values in round_it for name, value in values.items() if name in edges and values != world.asked[law]["values"])


def test_a_run_s_word_is_read_from_its_links_and_else_from_its_edges():
    sheet = lambda **more: {"name": "torus", "flat": True, **more}
    said = lambda *sheets: {"run_report": {"closed": True, "sheets": list(sheets)}, "edges": 128}
    assert W.word_of(said(sheet()), 64) == W.FLAT == W.word_of(said(sheet(), sheet(name="Klein bottle")), 64)
    assert W.word_of(said(*[{"name": "sphere", "flat": False}] * 8), 64) == W.SPHERES and W.word_of(said({"name": "closed sheet of Euler number -16", "flat": False}), 64) == W.CURVED
    assert [W.word_of(dict(row, run_report={"closed": False}), 64) for row in ({"edges": 0}, {"edges": 64, "largest_piece": 1.0}, {"edges": 128, "largest_piece": 0.2}, {"edges": 128, "largest_piece": 1.0}, {"edges": 1024, "at_cap": True})] \
        == [CL.EMPTIES, CL.STRINGS, CL.PIECES, CL.WEB, CL.AT_CAP]


def test_a_law_none_of_whose_first_six_seeds_does_it_does_not():
    some = W.Tally(asked=28)
    some.words["ends as a web"] = 5
    assert not W.none_does(some, W.FLAT)
    some.words[W.LATE] = 1
    assert W.none_does(some, W.FLAT) and W.standing(some, W.FLAT, 7) == W.OPEN
    some.words[W.FLAT] = 1
    assert not W.none_does(some, W.FLAT)
