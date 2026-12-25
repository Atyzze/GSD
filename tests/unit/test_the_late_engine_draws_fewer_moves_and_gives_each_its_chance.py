from __future__ import annotations

import math
import random

import numpy as np
import pytest

from graph_scale_dynamics.research import babe_draws as D
from graph_scale_dynamics.research import babe_late as L
from graph_scale_dynamics.research import sheet_moves as S
from tests.unit.test_the_drawing_engine_gives_every_move_the_quiet_engine_s_chance import BABE, _name, _near, _of_the_quiet_engine, _start

pytestmark = pytest.mark.skipif(bool(S.lacking(needs=L.NEEDS)), reason=f"this processor lacks {', '.join(S.lacking(needs=L.NEEDS))}")


def _settled(n, seed, sweeps, beta=4.0):
    law = {**BABE, "dynamics": {**BABE["dynamics"], "beta": beta}}
    return law, D.run(law, n, [], seed, moves_to=float(n) * sweeps)["edges"]


def _same_chances(one, other):
    held, known = ({name: value for name, value in told["moves"].items() if value[1] > 1e-22} for told in (one, other))
    assert set(held) == set(known)
    for name, (price, chance) in known.items():
        assert held[name][0] == price and held[name][1] == pytest.approx(chance, rel=1e-12), name
    assert math.fsum(chance for _price, chance in known.values()) <= min(one["most_chance"], other["most_chance"]) * (1 + 1e-12)


def _changed(edges, draw, more, fewer):
    linked = {tuple(sorted(pair)) for pair in edges.tolist()}
    linked -= set(draw.sample(sorted(linked), fewer))
    while more:
        links = np.bincount(np.array(sorted(linked)).ravel(), minlength=int(edges.max()) + 1)
        (a, b), (c, d) = draw.sample(range(len(links)), 2), draw.choice(sorted(linked))
        new = {tuple(sorted(pair)) for pair in ((a, c), (b, d))}
        beside = {other for pair in linked | new for other in pair if (a in pair or b in pair) and other not in (a, b)}
        if len({a, b, c, d}) == 4 and not new & linked and tuple(sorted((a, b))) not in linked and links[a] == links[b] == 4 and max(links[one] for one in beside) <= 4:
            linked, more = (linked - {(c, d)}) | new, more - 1
    return np.array(sorted(linked), dtype=np.int32)


@pytest.mark.parametrize("trial", range(40))
def test_a_small_graph_s_moves_have_the_quiet_engine_s_chances(trial):
    draw = random.Random(1000 + trial)
    law, n = _near(draw), draw.randrange(7, 26)
    edges = _start(draw, n) if trial % 2 else D.run(law, n, _start(draw, n), trial, moves_to=n * 30.0)["edges"]
    known = {name: value for name, value in _of_the_quiet_engine(law, n, edges).items()}
    _same_chances(L.told(law, n, edges), {"moves": known, "most_chance": math.inf})


@pytest.mark.parametrize(("n", "seed", "sweeps", "beta", "more", "fewer"), [(128, 1, 200000, 4.0, 0, 0), (200, 2, 20000, 5.0, 0, 0), (200, 3, 100000, 4.0, 0, 9), (160, 4, 100000, 5.0, 1, 0), (256, 5, 100000, 3.75, 2, 5)])
def test_a_settled_graph_s_moves_keep_their_chances_beside_nodes_with_more_and_fewer_links(n, seed, sweeps, beta, more, fewer):
    law, edges = _settled(n, seed, sweeps, beta)
    edges = _changed(edges, random.Random(seed), more, fewer)
    links = np.bincount(edges.ravel(), minlength=n)
    told, before = L.told(law, n, edges), D.told(law, n, edges)
    assert told["late"] and (links > 4).sum() >= 2 * more and (links < 4).any() == bool(fewer)
    _same_chances(told, before)
    assert told["most_chance"] < before["most_chance"] / (1.2 if fewer else 3)


@pytest.mark.parametrize(("n", "seed", "sweeps", "beta", "most"), [(24, 1, 0, 4.0, 4000), (64, 2, 0, 5.0, 4000), (100, 3, 0, 4.0, 3000), (200, 4, 3000, 5.0, 1500), (300, 5, 1000000, 4.0, 800)])
def test_what_is_held_after_every_change_is_what_a_fresh_count_gives(n, seed, sweeps, beta, most):
    law, edges = _settled(n, seed, sweeps, beta) if sweeps else ({**BABE, "dynamics": {**BABE["dynamics"], "beta": beta}}, [])
    made = L.run(law, n, edges, seed, moves_to=n * 1e7, most=most, check=True, log=True)
    assert made["ended"] in ("target", "events") and made["late"] and made["events"] > 100
    assert made["energy_change"] == sum(change for _when, change, _who in made["log"])


def test_a_run_cut_anywhere_and_begun_again_is_the_same_run():
    whole = L.run(BABE, 100, [], 7, moves_to=1e18, most=2600, log=True, marks=[5.0, 3000.0, 3e6])
    late, first = 0, {"edges": [], "last": 0.0, "log": []}
    for most in (300, 700, 900, 1, 1, 598, 100):
        part = L.run(BABE, 100, first["edges"], 7, moves_to=1e18, most=most, last=first["last"], log=True)
        L.let_go()
        first, late = {"edges": part["edges"], "last": part["last"], "log": first["log"] + part["log"]}, late + part["late"]
    assert 0 < late < 7 and whole["log"] == first["log"] and (whole["edges"] == first["edges"]).all()
    for row in whole["seen"]:
        assert row["energy_change"] == sum(change for when, change, _who in whole["log"] if when <= row["moves"])


def test_a_young_graph_s_run_is_the_drawing_engine_s_run():
    late, before = (engine.run(BABE, 300, [], 5, moves_to=1e18, most=4000, log=True) for engine in (L, D))
    assert not late["late"] and late["log"] == before["log"] and late["drawn"] == before["drawn"] and late["dear"] == late["most_chance"] == before["most_chance"]


def test_a_settled_graph_draws_a_fifth_of_the_moves_or_fewer():
    law, edges = _settled(400, 1, 3000000)
    late, before = (engine.run(law, 400, edges, 2, moves_to=1e18, most=2000, known=True) for engine in (L, D))
    assert late["late"] and late["dear"] == pytest.approx(L.DEAR * late["most_chance"])
    assert 5 * sum(late["drawn"].values()) < sum(before["drawn"].values())


@pytest.mark.parametrize(("n", "seed", "sweeps", "more", "times"), [(200, 1, 100000, 0, 6000), (160, 3, 100000, 2, 6000)])
def test_the_first_change_and_the_wait_for_it_are_drawn_by_the_chances(n, seed, sweeps, more, times):
    law, edges = _settled(n, seed, sweeps)
    edges = _changed(edges, random.Random(seed), more, 0)
    moves = D.told(law, n, edges)["moves"]
    whole, counts, waits = math.fsum(chance for _price, chance in moves.values()), dict.fromkeys(moves, 0), []
    for key in range(times):
        made = L.run(law, n, edges, key * 0x9E3779B97F4A7C15, moves_to=1e18, most=1, log=True, known=True)
        ((when, _change, (kind, a, b, c, d)),) = made["log"]
        counts[(D.KINDS[kind], *(_name(a, b, c, d) if D.KINDS[kind] == "swapped" else sorted((a, b))))] += 1
        waits.append(when)
    kinds = [(times * chance / whole, counts[name]) for name, (_price, chance) in moves.items()]
    often, rest = [pair for pair in kinds if pair[0] >= 8], [pair for pair in kinds if pair[0] < 8]
    apart = sum((got - due) ** 2 / due for due, got in often) + (sum(got for _due, got in rest) - sum(due for due, _got in rest)) ** 2 / max(1.0, sum(due for due, _got in rest))
    assert len(often) >= 5 and abs(apart - len(often)) < 4 * math.sqrt(2 * len(often))
    assert abs(np.mean(waits) * whole - 1) < 4 / math.sqrt(times)


def test_whole_runs_end_like_the_drawing_engine_s():
    n, until, told = 48, 48 * 20000.0, {}
    for engine in (L, D):
        ends = [engine.run(BABE, n, [], key + (engine is D) * 10**6, moves_to=until) for key in range(300)]
        told[engine] = np.array([(made["energy_change"], made["events"], len(made["edges"])) for made in ends], dtype=float)
    for place in range(3):
        one, other = (told[engine][:, place] for engine in (L, D))
        assert abs(one.mean() - other.mean()) < 4 * math.sqrt(one.var() / len(one) + other.var() / len(other)) + 1e-9


def test_a_processor_without_its_instructions_is_told_so(monkeypatch):
    monkeypatch.setattr(S, "lacking", lambda needs=S.NEEDS, **_given: [one for one in needs if one == "avx512vbmi"])
    assert D.covers(BABE, 1024) and not L.covers(BABE, 1024)
    L._library.cache_clear()
    with pytest.raises(RuntimeError, match="avx512vbmi"):
        L.run(BABE, 64, [], 1, moves_to=10.0)
    L._library.cache_clear()
