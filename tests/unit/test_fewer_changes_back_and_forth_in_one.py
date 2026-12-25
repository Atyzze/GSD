from __future__ import annotations

import functools
import itertools
import math
import random

import numpy as np
import pytest
from scipy import stats

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import boltzmann_known_answers as K
from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.research import race as R
from graph_scale_dynamics.research import sheet_moves as M
from graph_scale_dynamics.research import shuttled as S

SURE = 1e-4


def _law(terms, *, beta=1.0, cold=False, locality=0.0, mix=(0.425, 0.425, 0.15)):
    return {"dsl_version": 1, "init": "empty", "terms": [{"op": op, "params": params, "coeff": {"c0": weight, "scale": "one"}} for op, params, weight in terms],
            "dynamics": {"kind": "equilibrium", "beta": beta, "zero_temperature": cold, "locality": locality, "sweeps": 10, "move_mix": dict(zip(("add", "delete", "swap"), mix, strict=True))}}


LAWS = {"triangles wanted": _law([("triangle_count", {}, -0.7), ("degree_anchor", {"k": 2}, 0.4), ("square_count", {}, 0.3)], beta=2.0),
        "sheets of triangles": _law([(op, params, weight / 4) for op, params, weight in R.TERMS["ad81c988"]], beta=1.6),
        "sheets of squares, local": _law([(op, params, weight / 4) for op, params, weight in R.TERMS["a283415b"]], beta=1.2, locality=0.3, mix=(0.3, 0.3, 0.4)),
        "stuck at nothing": _law([("triangle_count", {}, -1.0), ("edge_count", {}, 0.9)], beta=3.2)}


@functools.lru_cache(maxsize=None)
def _every_graph(name, n):
    law, graphs = LAWS[name], 1 << n * (n - 1) // 2
    energy = np.array([E.configuration_energy(law, n, K.edges_of(code, n)) for code in range(graphs)])
    chance = np.zeros((graphs, graphs))
    for code in range(graphs):
        for move in Q.moves(law, n, K.edges_of(code, n)):
            on = set(K.edges_of(code, n))
            on ^= {tuple(sorted(pair)) for pair in ([move["toggle"]] if "toggle" in move else [*move["off"], *move["on"]])}
            chance[code, K.mask_of(on, n)] += move["chance"]
    chance[np.arange(graphs), np.arange(graphs)] = 1 - chance.sum(axis=1)
    return energy, chance


def _agrees(counts, share, at_least=8.0):
    return K.pooled_chi_square(counts, share, at_least)["p"]


@pytest.mark.parametrize(("kind", "numbers", "exact"), [
    ("binomial", (7, 0.3), stats.binom(7, 0.3)), ("binomial", (400, 0.004), stats.binom(400, 0.004)), ("binomial", (300, 0.45), stats.binom(300, 0.45)), ("binomial", (5000, 0.93), stats.binom(5000, 0.93)),
    ("poisson", (3.3,), stats.poisson(3.3)), ("poisson", (11.0,), stats.poisson(11.0)), ("poisson", (900.0,), stats.poisson(900.0)),
    ("misses", (1, 0.2, 0.8), stats.nbinom(1, 0.2)), ("misses", (5, 0.7, 0.3), stats.nbinom(5, 0.7)), ("misses", (7, 0.05, 0.95), stats.nbinom(7, 0.05)), ("misses", (60, 0.4, 0.6), stats.nbinom(60, 0.4))])
def test_what_is_drawn_at_once_is_drawn_as_often_as_one_by_one(kind, numbers, exact):
    drawn = S.draws(kind, 200_000, 9, *numbers).astype(int)
    top = int(max(drawn.max(), exact.ppf(1 - 1e-12))) + 1
    counts, share = np.bincount(drawn, minlength=top + 1)[:top + 1], exact.pmf(np.arange(top + 1))
    assert _agrees(counts, share / share.sum()) > SURE
    beside = {"binomial": lambda: stats.binom(numbers[0], numbers[1] * 1.03 if numbers[1] < 0.9 else 0.932), "poisson": lambda: stats.poisson(numbers[0] * 1.03), "misses": lambda: stats.nbinom(numbers[0], numbers[1] * 1.03)}[kind]().pmf(np.arange(top + 1))
    assert _agrees(counts, beside / beside.sum()) < SURE, "one three hundredths beside it is seen"


@pytest.mark.parametrize(("hits", "hit"), [(1.0, 1e-11), (3e6, 1e-9), (4e12, 0.3)])
def test_very_many_misses_have_the_mean_and_the_spread_they_should(hits, hit):
    drawn = S.draws("misses", 40_000, 4, hits, hit, 1 - hit)
    mean, spread = hits * (1 - hit) / hit, math.sqrt(hits * (1 - hit)) / hit
    assert abs(drawn.mean() - mean) < 5 * spread / 200 and abs(drawn.std() / spread - 1) < 0.06
    many = S.draws("binomial", 40_000, 4, hits * 1e3, 1e-3)
    assert abs(many.mean() - hits) < 5 * math.sqrt(hits / 40_000) and abs(many.std() / math.sqrt(hits * 0.999) - 1) < 0.06


@pytest.mark.parametrize("name", sorted(LAWS))
@pytest.mark.parametrize("remembered", [4, 24, 96])
def test_each_graph_of_five_nodes_is_passed_as_often_as_its_energy_says(name, remembered):
    n, parts = 5, 24
    energy, chance = _every_graph(name, n)
    law, beta = LAWS[name], LAWS[name]["dynamics"]["beta"]
    share = K.exact_measure(beta * energy)
    assert np.abs(share[:, None] * chance - (share[:, None] * chance).T).max() < 1e-12, "the quiet moves keep the balance"
    begin = np.random.default_rng(remembered).choice(len(share), size=parts, p=share).tolist()
    seen = np.array([(lambda tries: tries / tries.sum())(S.run(law, n, K.edges_of(code, n), 50 + part, moves_to=1e300, most=5000, remembered=remembered, tally=True)["tries_on"]) for part, code in enumerate(begin)])

    def furthest(wanted):
        apart = []
        for asked in (energy, energy ** 2, np.array([len(K.edges_of(code, n)) for code in range(1024)], dtype=float), np.arange(1024) % 2, (energy <= energy.min() + 1e-9).astype(float)):
            told = seen @ asked
            apart.append(abs(told.mean() - wanted @ asked) / (told.std(ddof=1) / math.sqrt(parts) + 1e-12))
        return max(apart)
    assert furthest(share) < 4.5
    assert furthest(K.exact_measure(beta * energy, 1.1)) > 4.5, "a tenth colder is another law and is refused"


def test_each_graph_of_six_nodes_is_passed_as_often_as_its_energy_says():
    n, name = 6, "sheets of triangles"
    law, graphs = LAWS[name], 1 << 15
    energy = np.array([E.configuration_energy(law, n, K.edges_of(code, n)) for code in range(graphs)])
    kinds, kind = np.unique(np.round(energy, 9), return_inverse=True)
    share, begin = np.bincount(kind, K.exact_measure(1.6 * energy)), np.random.default_rng(6).choice(graphs, size=20, p=K.exact_measure(1.6 * energy)).tolist()
    seen = np.array([np.bincount(kind, S.run(law, n, K.edges_of(code, n), part, moves_to=1e300, most=8000, remembered=64, tally=True)["tries_on"]) for part, code in enumerate(begin)])
    seen /= seen.sum(axis=1, keepdims=True)
    apart = np.abs(seen.mean(axis=0) - share) / (seen.std(axis=0, ddof=1) / math.sqrt(20) + 1e-9)
    assert len(kinds) > 30 and apart[share > 1e-3].max() < 5
    wrong = np.bincount(kind, K.exact_measure(1.6 * energy, 1.1))
    assert (np.abs(seen.mean(axis=0) - wrong) / (seen.std(axis=0, ddof=1) / math.sqrt(20) + 1e-9))[share > 1e-3].max() > 5


def _first_reached(chance, there):
    inside = np.flatnonzero(~there)
    left = np.eye(len(inside)) - chance[np.ix_(inside, inside)]
    tries = np.linalg.solve(left, np.ones(len(inside)))
    changes = np.linalg.solve(left, 1 - np.diag(chance)[inside])
    return inside, tries, changes


@pytest.mark.parametrize("name", sorted(LAWS))
@pytest.mark.parametrize("remembered", [4, 64])
def test_a_graph_is_first_reached_after_as_many_tries_and_changes_as_by_the_quiet_moves(name, remembered):
    n, runs = 5, 2000
    energy, chance = _every_graph(name, n)
    there = energy <= energy.min() + 1e-9
    inside, tries, changes = _first_reached(chance, there)
    begin = int(np.flatnonzero(inside == 0)[0])
    told = [S.run(LAWS[name], n, [], 7000 + at, moves_to=1e300, goal=float(energy.min() - energy[0]) + 1e-6, remembered=remembered) for at in range(runs)]
    assert all(one["ended"] == "goal" and there[K.mask_of(one["edges"], n)] for one in told)
    for key, exact in (("last", tries), ("gone_through", changes)):
        values = np.array([one[key] for one in told])
        assert abs(values.mean() - exact[begin]) < 4.5 * values.std(ddof=1) / math.sqrt(runs), key
    marks = np.quantile([one["last"] for one in told], [0.1, 0.3, 0.5, 0.7, 0.9]).astype(int)
    here, passed, cut = np.zeros(len(energy)), 0, chance.copy()
    here[0], cut[there], cut[there, there] = 1.0, 0.0, 1.0
    for mark in marks:
        here, passed = here @ np.linalg.matrix_power(cut, int(mark) - passed), int(mark)
        exact = here[there].sum()
        seen = np.mean([one["last"] <= mark for one in told])
        assert abs(seen - exact) < 4.5 * math.sqrt(exact * (1 - exact) / runs), "not the middle alone: as often within any number of tries"
    one_by_one, whole = (np.mean([one[key] for one in told]) for key in ("events", "gone_through"))
    assert one_by_one < whole and (name != "stuck at nothing" or remembered == 4 or one_by_one < whole / 8), "where it is stuck, it goes through few of its changes one by one"


@pytest.mark.parametrize("name", sorted(LAWS))
def test_after_a_given_number_of_tries_it_stands_where_the_quiet_moves_stand(name):
    n, runs = 4, 3000
    energy, chance = _every_graph(name, n)
    for until in (3, 40, 700):
        exact = np.linalg.matrix_power(chance, until)[0]
        ended = [S.run(LAWS[name], n, [], at, moves_to=until, remembered=16) for at in range(runs)]
        counts = np.bincount([K.mask_of(one["edges"], n) for one in ended], minlength=64)
        assert all(one["ended"] == "target" and one["last"] == until for one in ended)
        assert _agrees(counts, np.maximum(exact, 0) / exact.sum()) > SURE
        for one in ended[:40]:
            assert one["energy_change"] == pytest.approx(energy[K.mask_of(one["edges"], n)] - energy[0])


@pytest.mark.parametrize("name", sorted(R.TERMS))
def test_on_the_two_laws_it_goes_the_quiet_engine_s_way(name):
    law, n = R.law(name), 14
    until = 3e5
    quiet = [Q.run(law, n, [], at, moves_to=until) for at in range(60)]
    mine = [S.run(law, n, [], at, moves_to=until, remembered=32) for at in range(60)]
    for told in (lambda one: one["energy_change"], lambda one: len(one["edges"]), lambda one: math.log(one.get("gone_through", one["events"]))):
        a, b = np.array([told(one) for one in quiet], dtype=float), np.array([told(one) for one in mine], dtype=float)
        assert abs(a.mean() - b.mean()) < 4.5 * math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b) + 1e-12)
    assert sum(one["events"] for one in mine) < 0.9 * sum(one["events"] for one in quiet), "the changes it goes through one by one are fewer"
    for one in mine[:20]:
        assert one["energy_change"] == pytest.approx(E.configuration_energy(law, n, one["edges"]) - E.configuration_energy(law, n, []))


def test_the_same_key_makes_the_same_run_and_little_room_changes_no_end():
    law = R.law("ad81c988")
    one, again = (S.run(law, 24, [], 3, moves_to=1e300, most=400, remembered=32) for _ in range(2))
    assert one == again and one["events"] == 400 and one["thinned"] > 0
    small = S.run(law, 24, [], 3, moves_to=1e300, most=100, remembered=32, room=1)
    assert small["events"] == 100 and small["thinned"] > 50, "with room for one graph it is the plain quiet run"


@pytest.mark.skipif(bool(M.lacking()), reason="this processor cannot run the sheet engine")
def test_weighed_by_the_sheet_engine_it_is_the_same_run_to_the_bit():
    draw = random.Random(5)
    ops = [("edge_count", {}), ("triangle_count", {}), ("triangle_edge_overlap", {}), ("square_count", {}), ("square_edge_overlap", {}), ("induced_square_count", {}), ("degree_anchor", {"k": 3}), ("degree_square_sum", {})]
    for trial in range(40):
        n, remembered = draw.choice([8, 16, 24, 40, 70]), draw.choice([4, 16, 64])
        law = R.law(sorted(R.TERMS)[trial % 4]) if trial % 4 < 2 else _law([(op, params, round(draw.uniform(-1, 1), draw.choice([1, 3])) or 1.0) for op, params in draw.sample(ops, 3)], beta=draw.choice([1.0, 2.0, 3.0]), cold=trial % 8 == 7)
        until = draw.choice([1e300, 1e300, 5000.0])
        one, other = ({key: value for key, value in S.run(law, n, [], trial, moves_to=until, most=300, cap=8.0, remembered=remembered, sheets=sheets).items() if key != "weighed_by"} for sheets in (False, True))
        assert one == other, trial
    assert S.run(R.law("ad81c988"), 24, [], 1, moves_to=9)["weighed_by"] == "sheets" and S.run(LAWS["sheets of squares, local"], 24, [], 1, moves_to=9)["weighed_by"] == "quiet"
    with pytest.raises(ValueError, match="does not weigh"):
        S.run(LAWS["sheets of squares, local"], 24, [], 1, moves_to=9, sheets=True)


def test_it_ends_as_asked(tmp_path):
    law, stop = R.law("a283415b"), tmp_path / "stop"
    assert S.run(law, 20, [], 1, moves_to=1e300, most=5)["ended"] == "events"
    assert S.run(law, 20, [], 1, moves_to=1e300, seconds=0.0)["ended"] == "seconds"
    assert S.run(law, 20, [], 1, moves_to=1e300, cap=1.0)["ended"] == "mean_degree_cap"
    stop.touch()
    assert S.run(law, 20, [], 1, moves_to=1e300, stop_file=stop)["ended"] == "stopped"
    ring = [(at, (at + 1) % 12) for at in range(11)] + [(0, 11)]
    cold = _law([("degree_anchor", {"k": 2}, 1.0)], cold=True, mix=(0.5, 0.5, 0.0))
    resting = S.run(cold, 12, ring, 1, moves_to=1e15)
    assert resting["ended"] == "at_rest" and sorted(resting["edges"]) == sorted(tuple(sorted(pair)) for pair in ring) and resting["events"] == 0
    with pytest.raises(ValueError, match="four graphs"):
        S.run(law, 20, [], 1, moves_to=10, remembered=2)


def test_the_way_of_the_race_stands_on_the_energy_it_was_sent_for():
    law, n = R.law("ad81c988"), 16
    empty = E.configuration_energy(law, n, [])
    along = empty + np.cumsum([change for _at, change, _move in Q.run(law, n, [], 2, moves_to=1e15, most=1500, log=True)["log"]])
    floor = float(along.min())
    told = S.way(law, n, 2, floor=floor, seconds=60)
    assert E.configuration_energy(law, n, told["edges"]) <= floor + 1e-6 and told["changes"] <= told["gone_through"]
    assert list(itertools.islice(told, 5)) == ["edges", "changes", "gone_through", "tries", "weighed"]
