from __future__ import annotations

import itertools
import math
import random

import numpy as np
import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import quiet_moves as Q

OPS = [("edge_count", {}), ("triangle_count", {}), ("triangle_edge_overlap", {}), ("square_count", {}), ("square_edge_overlap", {}), ("induced_square_count", {}), ("degree_neighbor_gradient", {}),
       ("degree_square_sum", {}), ("wedge_count", {}), ("degree_anchor", {"k": 3}), ("degree_anchor_abs", {"k": 4}), ("degree_cube_sum", {}), ("degree_fourth_sum", {})]


def _law(terms, *, beta=1.3, cold=False, locality=0.0, mix=(0.3, 0.25, 0.45)):
    return {"dsl_version": 1, "init": "empty", "terms": [{"op": op, "params": params, "coeff": {"c0": weight, "scale": "one"}} for op, params, weight in terms],
            "dynamics": {"kind": "equilibrium", "beta": beta, "zero_temperature": cold, "locality": locality, "sweeps": 10, "move_mix": dict(zip(("add", "delete", "swap"), mix, strict=True))}}


def _pair(a, b):
    return (a, b) if a < b else (b, a)


def _counted_whole(law, n, edges):
    dynamics, here, on, every = law["dynamics"], E.configuration_energy(law, n, edges), set(edges), n * (n - 1) // 2
    mix, away, m, linked = dynamics["move_mix"], 1 - dynamics["locality"], len(edges), {u: {b if a == u else a for a, b in edges if u in (a, b)} for u in range(n)}

    def taken(change, tilt=1.0):
        change = 0.0 if abs(change) < 1e-9 else change
        return float(change <= 0) if dynamics["zero_temperature"] else min(1.0, tilt * math.exp(-dynamics["beta"] * change))
    found = {}
    for pair in itertools.combinations(range(n), 2):
        there = pair in on
        change = E.configuration_energy(law, n, [e for e in edges if e != pair] if there else [*edges, pair]) - here
        tilt = mix["add"] * m / (mix["delete"] * (every - m + 1)) if there else mix["delete"] * (every - m) / (mix["add"] * (m + 1))
        chance = away * (mix["delete"] / m if there else mix["add"] / (every - m)) * taken(change, 1.0 if dynamics["zero_temperature"] else tilt)
        chance += dynamics["locality"] / n * sum(2 / (len(linked[u]) * (len(linked[u]) - 1)) for u in linked[pair[0]] & linked[pair[1]]) * taken(change)
        found[frozenset([pair])] = (change, chance)
    for (a, b), (c, d) in itertools.combinations(edges, 2):
        for made in ((_pair(a, c), _pair(b, d)), (_pair(a, d), _pair(b, c))):
            if len({a, b, c, d}) == 4 and not on & set(made):
                change = E.configuration_energy(law, n, [e for e in edges if e not in ((a, b), (c, d))] + list(made)) - here
                found[frozenset([(a, b), (c, d), ("on", *made[0]), ("on", *made[1])])] = (change, away * mix["swap"] / (m * (m - 1)) * taken(change))
    return found


def _held(law, n, edges):
    found = {}
    for move in Q.moves(law, n, edges):
        key = frozenset([_pair(*move["toggle"])]) if "toggle" in move else frozenset([*(_pair(*p) for p in move["off"]), *(("on", *_pair(*p)) for p in move["on"])])
        assert key not in found, "a move is held once"
        found[key] = (move["change"], move["chance"])
    return found


@pytest.mark.parametrize("trial", range(16))
def test_every_move_is_held_with_the_chance_the_engine_gives_it(trial):
    draw = random.Random(100 + trial)
    n, share = (draw.choice([9, 12, 14]), draw.choice([0.12, 0.2, 0.3])) if trial < 13 else (36, 0.05)
    edges = [pair for pair in itertools.combinations(range(n), 2) if draw.random() < share]
    law = _law([(op, params, round(draw.uniform(-0.6, 0.6) * (0.02 if op in ("degree_cube_sum", "degree_fourth_sum") else 1), 3)) for op, params in draw.sample(OPS, draw.choice([1, 2, 3]))],
               cold=trial % 4 == 3, locality=0.6 * (trial % 2))
    assert Q.covers(law) and dsl.validate(law, complexity_budget=99) == []
    whole, held = _counted_whole(law, n, edges), _held(law, n, edges)
    assert {key for key, (_c, chance) in whole.items() if chance > 1e-11} <= set(held) <= {key for key, (_c, chance) in whole.items() if chance > 0}
    assert all(held[key] == pytest.approx(whole[key], rel=1e-7, abs=1e-9) for key in held), "the engine's proposals, each with its own correction, and its local moves among them"
    assert Q.run(law, n, edges, trial, moves_to=1e9, most=60, check=True)["ended"] in ("events", "at_rest", "target"), "weighed again only near each change, they stay those of the whole graph"


def test_a_long_run_stands_at_each_graph_as_often_as_its_energy_says():
    law, n = _law([("triangle_count", {}, -0.7), ("degree_anchor", {"k": 2}, 0.4), ("square_count", {}, 0.3)], beta=1.0), 5
    every = list(itertools.combinations(range(n), 2))
    graphs = [[pair for at, pair in enumerate(every) if code >> at & 1] for code in range(1 << len(every))]
    energy = np.array([E.configuration_energy(law, n, edges) for edges in graphs])
    share = np.exp(-(energy - energy.min()))
    share /= share.sum()
    marks = np.arange(1, 40_001) * 50.0
    seen = Q.run(law, n, [], 3, moves_to=marks[-1], marks=marks)["seen"]
    base = E.configuration_energy(law, n, [])
    for told, exact in ((np.array([one["energy_change"] + base for one in seen]), energy), (np.array([one["edges"] for one in seen], dtype=float), np.array([len(edges) for edges in graphs], dtype=float))):
        batches = told.reshape(40, -1).mean(axis=1)
        assert abs(batches.mean() - (share * exact).sum()) < 4 * batches.std(ddof=1) / math.sqrt(len(batches))


def test_it_goes_the_engine_s_way_at_the_engine_s_pace():
    law, n, sweeps = dsl.normalize(_law([("degree_anchor", {"k": 3}, 1.0), ("induced_square_count", {}, -0.8)], beta=2.0, locality=0.3)), 16, 40
    ended = [E.run_simulation(law, n, seed, target_sweeps=sweeps, only="empty")["sampling_checkpoint"]["chains"][0]["energy"] for seed in range(60)]
    base = E.configuration_energy(law, n, [])
    told = [base + Q.run(law, n, [], seed, moves_to=sweeps * n)["energy_change"] for seed in range(600)]
    assert abs(np.mean(told) - np.mean(ended)) < 4 * math.sqrt(np.var(told, ddof=1) / len(told) + np.var(ended, ddof=1) / len(ended)), "from empty, after the same number of tries, the same energy on average"


def test_a_cold_graph_no_move_can_leave_is_known_to_be_at_rest_at_once():
    law = _law([("degree_anchor", {"k": 2}, 1.0)], cold=True, mix=(0.5, 0.5, 0.0))
    ring = [(at, (at + 1) % 12) for at in range(11)] + [(0, 11)]
    found = Q.run(law, 12, ring, 1, moves_to=1e15)
    assert found["ended"] == "at_rest" and found["events"] == 0 and Q.chance(law, 12, ring) == 0 and Q.moves(law, 12, ring) == []
    again = [Q.run(law, 12, [], 5, moves_to=1e6) for _ in range(2)]
    assert again[0] == again[1] and again[0]["ended"] == "at_rest", "the same seed makes the same run"


@pytest.mark.parametrize("trial", range(6))
def test_a_run_cut_anywhere_is_the_same_run(trial):
    draw = random.Random(trial)
    law = _law([("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0), ("square_edge_overlap", {}, 1.0)] if trial < 3 else [(op, params, round(draw.uniform(-0.4, 0.4), 3)) for op, params in draw.sample(OPS[:11], 3)],
               beta=[2.0, 1.2, 1.5][trial % 3], locality=0.4 * (trial % 2))
    n, to, most = (24, 200_000.0, 5000) if trial < 3 else (14, 200_000.0, 1500)
    whole = Q.run(law, n, [], 11 + trial, moves_to=to, log=True, most=most)
    assert whole["events"] > 30 and whole["ended"] in ("target", "events", "at_rest")
    to = whole["last"] if whole["ended"] == "events" else to
    cuts = sorted(draw.uniform(0, to) for _ in range(12)) + [to]
    edges, last, told = [], 0.0, []
    for place, cut in enumerate(cuts):
        if place % 2:
            Q.let_go()
        part = Q.run(law, n, draw.sample([tuple(draw.sample(pair, 2)) for pair in edges], len(edges)), 11 + trial, moves_to=float(int(cut)), last=last, log=True, most=most)
        edges, last, told = part["edges"], part["last"], told + part["log"]
    assert told == whole["log"] and last == whole["last"], "whatever the order its edges are given in, and wherever it was stopped"
    assert {frozenset(pair) for pair in edges} == {frozenset(pair) for pair in whole["edges"]}


@pytest.mark.parametrize("trial", range(4))
def test_what_it_remembers_of_a_place_is_what_it_would_weigh_there(trial):
    draw = random.Random(40 + trial)
    law = _law([("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0), ("square_edge_overlap", {}, 1.0)] if trial % 2 else [("degree_anchor", {"k": 4}, 2.6), ("square_count", {}, -5.0), ("square_edge_overlap", {}, 0.05)],
               beta=2.0, cold=trial > 1, locality=0.3 * (trial // 2))
    n = 30
    edges = Q.run(law, n, [], trial, moves_to=1e6, most=400)["edges"]
    Q.let_go()
    kept = Q.run(law, n, edges, 7, moves_to=1e15, most=600, log=True)
    assert Q.run(law, n, edges, 7, moves_to=1e15, most=600, check=True)["last"] == kept["last"], "bucket by bucket, the moves held are those of a graph weighed afresh"
    last, on = 0.0, edges
    for at in sorted(draw.sample(range(1, max(2, kept["events"])), min(25, max(1, kept["events"] - 1)))):
        part = Q.run(law, n, on, 7, moves_to=1e15, last=last, most=at - sum(when <= last for when, _e, _m in kept["log"]), log=True)
        on, last = part["edges"], part["last"]
        Q.let_go()
    rest = Q.run(law, n, on, 7, moves_to=1e15, last=last, most=600, log=True)["log"]
    done = sum(when <= last for when, _e, _m in kept["log"])
    assert rest[:len(kept["log"]) - done] == kept["log"][done:]


def test_the_chance_of_the_next_move_is_the_sum_of_its_moves():
    draw = random.Random(4)
    for trial in range(5):
        edges = [pair for pair in itertools.combinations(range(18), 2) if draw.random() < 0.2]
        law = _law([(op, params, round(draw.uniform(-0.5, 0.5), 3)) for op, params in draw.sample(OPS[:11], 2)], locality=0.3 * (trial % 2))
        assert Q.chance(law, 18, edges) == pytest.approx(sum(move["chance"] for move in Q.moves(law, 18, edges)), rel=1e-9)
        assert Q.chance(law, 18, edges) == Q.chance(law, 18, draw.sample(edges, len(edges))), "to the last bit in any order"


def test_a_graph_is_weighed_once_and_only_as_far_as_the_answer_needs():
    draw, law = random.Random(6), _law([("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0), ("square_edge_overlap", {}, 1.0)], beta=2.0)
    edges = [pair for pair in itertools.combinations(range(30), 2) if draw.random() < 0.15]
    Q.let_go()
    whole = Q.chance(law, 30, edges)
    Q.let_go()
    part = Q.chance(law, 30, edges, enough=2 / whole)
    assert whole / 2 <= part < whole and Q.chance(law, 30, edges, enough=0.5 / whole) == whole, "it stops where the sum is enough to tell, and else is the whole sum"
    kept = Q.run(law, 30, edges, 5, moves_to=1e15, most=40, log=True)
    Q.let_go()
    assert Q.run(law, 30, edges, 5, moves_to=1e15, most=40, log=True)["log"] == kept["log"]
    here = Q.chance(law, 30, kept["edges"])
    Q.let_go()
    assert Q.chance(law, 30, kept["edges"]) == here, "what it holds after a run is what it would weigh afresh, to the last bit"


def test_a_stop_is_heard_while_a_large_graph_is_weighed(tmp_path):
    draw, law = random.Random(8), _law([("induced_square_count", {}, -1.0), ("square_edge_overlap", {}, 0.5)], beta=2.0)
    edges, stop = [pair for pair in itertools.combinations(range(160), 2) if draw.random() < 0.18], tmp_path / "stop"
    stop.touch()
    Q.let_go()
    assert Q.chance(law, 160, edges, stop_file=stop) is None
    found = Q.run(law, 160, edges, 1, moves_to=1e12, stop_file=stop)
    assert found["ended"] == "stopped" and found["events"] == 0 and sorted(found["edges"]) == sorted(edges)


def test_a_stop_is_heard_and_a_change_is_told_as_it_was_made(tmp_path):
    law = _law([("degree_anchor", {"k": 3}, 0.2)], beta=0.5)
    stop = tmp_path / "stop"
    stop.touch()
    found = Q.run(law, 40, [], 1, moves_to=1e12, stop_file=stop)
    assert found["ended"] == "stopped" and found["events"] > 0
    made = Q.run(law, 40, [], 1, moves_to=1e12, log=True, most=300)
    on, change = set(), 0.0
    for _at, energy, (kind, a, b, c, d) in made["log"]:
        if Q.KINDS[kind] == "swapped":
            assert {_pair(a, b), _pair(c, d)} <= on and not {_pair(a, c), _pair(b, d)} & on
            on = on - {_pair(a, b), _pair(c, d)} | {_pair(a, c), _pair(b, d)}
        else:
            assert (_pair(a, b) in on) == Q.KINDS[kind].startswith("deleted")
            on ^= {_pair(a, b)}
        change += energy
    assert on == {_pair(*pair) for pair in made["edges"]} and change == pytest.approx(made["energy_change"])
    assert change == pytest.approx(E.configuration_energy(law, 40, sorted(on)) - E.configuration_energy(law, 40, []))
