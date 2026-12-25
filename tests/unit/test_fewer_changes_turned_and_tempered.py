from __future__ import annotations

import functools
import itertools
import math
import random

import numpy as np
import pytest

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import boltzmann_known_answers as K
from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.research import race as R
from graph_scale_dynamics.research import tempered_copies as C
from graph_scale_dynamics.research import turned_links as T

SURE, FAR = 1e-4, 4.5


def _law(terms, *, beta=1.0, mix=(0.425, 0.425, 0.15), **dynamics):
    return {"dsl_version": 1, "init": "empty", "terms": [{"op": op, "params": params, "coeff": {"c0": weight, "scale": "one"}} for op, params, weight in terms],
            "dynamics": {"kind": "equilibrium", "beta": beta, "zero_temperature": False, "locality": 0.0, "sweeps": 10, "move_mix": dict(zip(("add", "delete", "swap"), mix, strict=True)), **dynamics}}


LAWS = {"triangles wanted": _law([("triangle_count", {}, -0.7), ("degree_anchor", {"k": 2}, 0.4), ("square_count", {}, 0.3)], beta=1.5, mix=(0.5, 0.2, 0.3)),
        "sheets of triangles": _law([(op, params, weight / 4) for op, params, weight in R.TERMS["ad81c988"]], beta=1.2),
        "sheets of squares": _law([(op, params, weight / 4) for op, params, weight in R.TERMS["a283415b"]], beta=0.8)}


@functools.lru_cache(maxsize=None)
def _energy(name, n):
    return np.array([E.configuration_energy(LAWS[name], n, K.edges_of(code, n)) for code in range(1 << n * (n - 1) // 2)])


def _asked(energy, n):
    codes = np.arange(len(energy))
    links = np.array([int(code).bit_count() for code in codes], dtype=float)
    degree = np.zeros((n, len(codes)))
    for bit, (a, b) in enumerate(K.pairs_of(n)):
        degree[a] += codes >> bit & 1
        degree[b] += codes >> bit & 1
    return [energy, energy ** 2, links, (energy <= energy.min() + 1e-9).astype(float), codes % 2, degree[0] * degree[1], (np.sort(degree, axis=0)[0] == 0).astype(float), (np.sort(degree, axis=0)[-1] == n - 1).astype(float)]


def _furthest(seen, share, asked):
    apart = []
    for one in asked:
        told = seen @ one
        apart.append(abs(told.mean() - share @ one) / (told.std(ddof=1) / math.sqrt(len(told)) + 1e-6))
    return max(apart)


def _passed(name, n, parts, **how):
    energy, beta = _energy(name, n), LAWS[name]["dynamics"]["beta"]
    begin = np.random.default_rng(len(name) + n).choice(len(energy), size=parts, p=K.exact_measure(beta * energy)).tolist()
    seen = np.array([T.run(LAWS[name], n, K.edges_of(code, n), 90 + part, tally=True, **how)["tries_on"] for part, code in enumerate(begin)])
    return seen / seen.sum(axis=1, keepdims=True)


def test_every_change_is_priced_as_the_engine_prices_it():
    draw = random.Random(1)
    ops = [("edge_count", {}), ("triangle_count", {}), ("triangle_edge_overlap", {}), ("square_count", {}), ("square_edge_overlap", {}), ("induced_square_count", {}), ("degree_anchor", {"k": 3}), ("degree_square_sum", {}), ("wedge_count", {})]
    for _ in range(150):
        n, share = draw.choice([5, 9, 13]), draw.choice([0.2, 0.4, 0.7])
        edges = [pair for pair in itertools.combinations(range(n), 2) if draw.random() < share]
        law, pair = _law([(op, params, round(draw.uniform(-1, 1), 3)) for op, params in draw.sample(ops, 3)]), draw.choice(K.pairs_of(n))
        other = [one for one in edges if one != pair] if pair in edges else [*edges, pair]
        assert T.change(law, n, edges, *pair) == pytest.approx(E.configuration_energy(law, n, other) - E.configuration_energy(law, n, edges), abs=1e-8)


@pytest.mark.parametrize("name", sorted(LAWS))
@pytest.mark.parametrize("turns", [0.0, 0.5, 0.9])
def test_each_graph_of_five_nodes_is_passed_as_often_as_its_energy_says(name, turns):
    n = 5
    energy, beta = _energy(name, n), LAWS[name]["dynamics"]["beta"]
    seen, asked = _passed(name, n, 24, tries=1_500_000, turns=turns), _asked(energy, n)
    assert _furthest(seen, K.exact_measure(beta * energy), asked) < FAR
    assert _furthest(seen, K.exact_measure(beta * energy, 1.03), asked) > FAR, "three hundredths colder is another law and is refused"


@pytest.mark.parametrize("name", sorted(LAWS))
def test_a_wrong_balance_is_refused_by_the_same_test(name):
    n = 5
    energy, beta = _energy(name, n), LAWS[name]["dynamics"]["beta"]
    for fault, turns in ((T.WAYS_BACK_LEFT_OUT, 0.9), (T.LINKS_LEFT_OUT, 0.0)):
        assert _furthest(_passed(name, n, 24, tries=1_500_000, turns=turns, fault=fault), K.exact_measure(beta * energy), _asked(energy, n)) > FAR


@pytest.mark.parametrize("name", ["sheets of triangles"])
def test_each_graph_of_six_nodes_is_passed_as_often_as_its_energy_says(name):
    n = 6
    energy, beta = _energy(name, n), LAWS[name]["dynamics"]["beta"]
    asked, share = _asked(energy, n), K.exact_measure(beta * energy)
    assert _furthest(_passed(name, n, 20, tries=3_000_000, turns=0.5), share, asked) < FAR
    assert _furthest(_passed(name, n, 20, tries=3_000_000, turns=0.9, fault=T.WAYS_BACK_LEFT_OUT), share, asked) > FAR


@pytest.mark.parametrize("name", sorted(LAWS))
def test_every_copy_keeps_the_balance_of_its_own_temperature(name):
    n, parts = 5, 16
    energy, betas, law = _energy(name, n), [LAWS[name]["dynamics"]["beta"] * part for part in (1.0, 0.7, 0.45)], LAWS[name]
    asked = _asked(energy, n)
    begin = np.random.default_rng(3).choice(len(energy), size=parts, p=K.exact_measure(betas[0] * energy)).tolist()

    def seen(**how):
        told = [C.run(law, n, K.edges_of(code, n), 5 + part, betas=betas, between=7, rounds=90_000, tally=True, **how) for part, code in enumerate(begin)]
        assert all(min(one["traded"]) > 0.05 for one in told)
        held = np.array([one["tries_on"] for one in told])
        return held / held.sum(axis=2, keepdims=True)
    for how in ({"turns": 0.0}, {"turns": 0.5, "swaps": 0.4}):
        held = seen(**how)
        for at, beta in enumerate(betas):
            assert _furthest(held[:, at], K.exact_measure(beta * energy), asked) < FAR
    wrong = seen(fault=C.A_WRONG_TRADE)
    assert max(_furthest(wrong[:, at], K.exact_measure(beta * energy), asked) for at, beta in enumerate(betas)) > FAR, "a trade taken by the wrong chance is seen"


def test_every_copy_keeps_the_balance_on_six_nodes():
    n, parts, name = 6, 16, "sheets of triangles"
    energy, betas = _energy(name, n), [1.2, 0.8]
    asked = _asked(energy, n)
    begin = np.random.default_rng(8).choice(len(energy), size=parts, p=K.exact_measure(betas[0] * energy)).tolist()
    for turns in (0.0, 0.5):
        held = np.array([C.run(LAWS[name], n, K.edges_of(code, n), 5 + part, betas=betas, between=20, rounds=80_000, turns=turns, tally=True)["tries_on"] for part, code in enumerate(begin)])
        held /= held.sum(axis=2, keepdims=True)
        for at, beta in enumerate(betas):
            assert _furthest(held[:, at], K.exact_measure(beta * energy), asked) < FAR
            assert _furthest(held[:, at], K.exact_measure(beta * energy, 1.1), asked) > FAR


@pytest.mark.parametrize("name", sorted(LAWS))
def test_with_no_turns_it_stands_after_a_number_of_tries_where_the_quiet_moves_stand(name):
    n, law = 4, LAWS[name]
    chance = np.zeros((64, 64))
    for code in range(64):
        for move in Q.moves(law, n, K.edges_of(code, n)):
            other = set(K.edges_of(code, n)) ^ {tuple(sorted(pair)) for pair in ([move["toggle"]] if "toggle" in move else [*move["off"], *move["on"]])}
            chance[code, K.mask_of(other, n)] += move["chance"]
    chance[np.arange(64), np.arange(64)] = 1 - chance.sum(axis=1)
    for until in (2, 9, 60):
        exact = np.maximum(np.linalg.matrix_power(chance, until)[0], 0)
        counts = np.bincount([K.mask_of(T.run(law, n, [], key, tries=until, turns=0.0)["edges"], n) for key in range(8000)], minlength=64)
        assert K.pooled_chi_square(counts, exact / exact.sum(), 8.0)["p"] > SURE


@pytest.mark.parametrize("name", sorted(R.TERMS))
def test_with_no_turns_the_first_change_of_a_large_graph_is_each_one_as_often_as_the_quiet_engine_says(name):
    law, n, runs = R.law(name), 64, 1500
    for seed, until in ((1, 2e6), (2, 3e4)):
        edges = Q.run(law, n, [], seed, moves_to=until)["edges"]
        here, held = frozenset(tuple(sorted(edge)) for edge in edges), {}
        for move in Q.moves(law, n, edges):
            held[here ^ {tuple(sorted(pair)) for pair in ([move["toggle"]] if "toggle" in move else [*move["off"], *move["on"]])}] = move["chance"]
        whole = sum(held.values())
        tries = max(1, int(0.3 / whole))
        ended = [T.run(law, n, edges, key, tries=tries, most=1, turns=0.0) for key in range(runs)]
        exact = 1 - (1 - whole) ** tries
        assert abs(np.mean([one["changes"] > 0 for one in ended]) - exact) < 4.5 * math.sqrt(exact * (1 - exact) / runs)
        to = [frozenset(tuple(sorted(edge)) for edge in one["edges"]) for one in ended if one["ended"] == "changes"]
        assert set(to) <= set(held), "no change the quiet engine does not hold"
        order = sorted(held, key=held.get)
        counts = np.array([to.count(graph) for graph in order], dtype=float)
        assert K.pooled_chi_square(counts, np.array([held[graph] for graph in order]) / whole, 8.0)["p"] > SURE
        for one in ended[:20]:
            assert one["energy_change"] == pytest.approx(E.configuration_energy(law, n, one["edges"]) - E.configuration_energy(law, n, edges))


@pytest.mark.parametrize("name", sorted(R.TERMS))
def test_a_run_s_energy_and_links_are_those_of_its_graph(name):
    law, n = R.law(name), 40
    empty = E.configuration_energy(law, n, [])
    for told in (T.run(law, n, [], 4, tries=3_000_000, turns=0.5), C.run(law, n, [], 4, betas=C.ladder(4.0), rounds=300, turns=0.5)):
        assert len({tuple(sorted(edge)) for edge in told["edges"]}) == len(told["edges"])
        assert told["energy_change"] == pytest.approx(E.configuration_energy(law, n, told["edges"]) - empty) and sum(told["taken"].values()) == told["changes"] > 0


def test_the_ways_of_the_race_come_to_the_sheet():
    law, floor = R.law("ad81c988"), -11.0 * 36
    for way in (T.way, C.turned_way):
        found = way(law, 36, 3, floor=floor, seconds=60)
        assert E.configuration_energy(law, 36, found["edges"]) == pytest.approx(floor), way
    squares = R.law("a283415b")
    for way in (T.plainly, C.way):
        assert E.configuration_energy(squares, 36, way(squares, 36, 3, floor=-4.0 * 36, seconds=60)["edges"]) == pytest.approx(-4.0 * 36)


def test_it_ends_as_asked_and_refuses_what_it_does_not_keep(tmp_path):
    law, stop = R.law("a283415b"), tmp_path / "stop"
    assert T.run(law, 30, [], 1, tries=77)["tries"] == 77 and T.run(law, 30, [], 1, tries=5000) == T.run(law, 30, [], 1, tries=5000)
    assert T.run(law, 30, [], 1, seconds=0.0)["ended"] == "seconds" and C.run(law, 30, [], 1, betas=[4, 3], seconds=0.0)["ended"] == "seconds"
    stop.touch()
    assert T.run(law, 30, [], 1, stop_file=stop)["ended"] == "stopped" and C.run(law, 30, [], 1, betas=[4, 3], stop_file=stop)["ended"] == "stopped"
    for refused in ({"zero_temperature": True}, {"locality": 0.2}):
        assert not T.covers(_law([("edge_count", {}, 1.0)], **refused))
    with pytest.raises(ValueError, match="does not reach every graph"):
        T.run(_law([("edge_count", {}, 1.0)], mix=(0.0, 0.5, 0.5)), 5, [], 1, tries=1)
    with pytest.raises(ValueError, match="coldest"):
        C.run(law, 30, [], 1, betas=[3.9, 3])
    with pytest.raises(ValueError, match="warmer"):
        C.run(law, 30, [], 1, betas=[4, 4.5])
    with pytest.raises(ValueError, match="64"):
        T.run(law, 65, [], 1, tries=1)
