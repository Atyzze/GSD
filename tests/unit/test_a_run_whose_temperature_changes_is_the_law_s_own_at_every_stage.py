from __future__ import annotations

import itertools

import numpy as np
import pytest
from scipy import stats

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import babe_draws, closed_sheets, race, sheet_moves
from graph_scale_dynamics.research import cooled_moves as C
from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.research import temperature_profile as T

pytestmark = pytest.mark.skipif(bool(sheet_moves.lacking(needs=babe_draws.NEEDS)), reason="these engines need a processor this one is not")
LAW = race.law("a283415b")
WAYS = (C.DRAWS, C.MEMORY, C.ENGINES)


@pytest.fixture(scope="module")
def every_graph():
    pairs = list(itertools.combinations(range(6), 2))
    return np.array([E.configuration_energy(LAW, 6, [pair for at, pair in enumerate(pairs) if graph >> at & 1]) for graph in range(1 << len(pairs))])


@pytest.mark.parametrize("only", WAYS)
def test_each_stage_stands_on_the_lowest_energy_as_long_as_all_graphs_of_six_nodes_counted_say(every_graph, only):
    lowest, empty = every_graph.min(), every_graph[0]
    betas, held, above = (0.5, 0.8, 1.1), [], []
    for key in range(12):
        made = C.run(LAW, 6, [], key, stages=[(20000, betas[0]), (60000, betas[1]), (None, betas[2])], goal=lowest - empty, held_least=140000, only=only)
        assert made["ended"] == C.HELD
        held.append([stage["held"] for stage in made["stages"]])
        above.append([stage["above"] for stage in made["stages"]])
    for at, beta in enumerate(betas):
        weight = np.exp(-beta * (every_graph - lowest))
        for found, asked in ((held, weight[every_graph == lowest].sum() / weight.sum()), (above, (weight * (every_graph - lowest)).sum() / weight.sum())):
            values = np.array(found)[:, at]
            assert abs(values.mean() - asked) < 5 * values.std(ddof=1) / np.sqrt(len(values)) + 1e-4, (only, beta, values.mean(), asked)


def test_a_law_that_is_a_little_colder_than_asked_would_be_seen(every_graph):
    lowest, empty = every_graph.min(), every_graph[0]
    held = [C.run(LAW, 6, [], key, stages=[(None, 0.88)], goal=lowest - empty, held_least=60000, only=C.DRAWS)["held"] for key in range(12)]
    weight = np.exp(-0.8 * (every_graph - lowest))
    assert abs(np.mean(held) - weight[every_graph == lowest].sum() / weight.sum()) > 5 * np.std(held, ddof=1) / np.sqrt(len(held)) + 1e-4


def _named(move: dict) -> tuple:
    if "toggle" in move:
        return ("toggle", *sorted(move["toggle"]))
    (a, b), (c, d) = move["off"]
    return ("swap", *min((a, b, c, d), (b, a, d, c), (c, d, a, b), (d, c, b, a)))


@pytest.mark.parametrize("beta", [2.5, 3.0, 3.5])
def test_hotter_than_the_babe_engines_are_offered_every_move_still_has_the_quiet_engine_s_chance(beta):
    law, n = C.at_beta(LAW, beta), 40
    for seed, sweeps in ((1, 3), (2, 100), (3, 20000)):
        edges = sheet_moves.run(law, n, [], seed, moves_to=sweeps * n)["edges"]
        asked: dict = {}
        for move in Q.moves(law, n, edges):
            asked[_named(move)] = asked.get(_named(move), 0.0) + move["chance"]
        given = babe_draws._given(C.at_beta(LAW, 4.0), n, edges)
        given[5] = beta
        import ctypes
        bound = ctypes.c_double()
        count = babe_draws._library().gsd_draws_told(*given, 0, np.zeros(5, dtype=np.int32), np.zeros(2), ctypes.byref(bound))
        who, what = np.zeros(5 * count + 5, dtype=np.int32), np.zeros(2 * count + 2)
        babe_draws._library().gsd_draws_told(*given, count, who, what, ctypes.byref(bound))
        found: dict = {}
        for (kind, a, b, c, d), (_price, chance) in zip(who[:5 * count].reshape(-1, 5).tolist(), what[:2 * count].reshape(-1, 2).tolist(), strict=True):
            name = _named({"off": ((a, b), (c, d))} if babe_draws.KINDS[kind] == "swapped" else {"toggle": (a, b)})
            found[name] = found.get(name, 0.0) + chance
        assert found.keys() == asked.keys() and max(abs(found[name] / asked[name] - 1.0) for name in asked) < 1e-12


def test_the_moves_kept_after_coming_back_to_remembered_graphs_are_a_whole_count_s():
    goal = -4.0 * 48 - E.configuration_energy(LAW, 48, [])
    for key in range(3):
        made = C.run(LAW, 48, [], key, stages=[(20000, 3.2), (None, 4.0)], goal=goal, target=2e6, only=C.MEMORY, check=True)
        assert made["weighed"] < made["changes"]
        assert E.configuration_energy(LAW, 48, made["edges"]) - E.configuration_energy(LAW, 48, []) == pytest.approx(made["energy_change"])


def test_the_new_ways_come_to_the_sheet_after_as_many_sweeps_as_the_sheet_engine(monkeypatch):
    goal, profile = -4.0 * 36 - E.configuration_energy(LAW, 36, []), T.moving(T.STRAIGHT, 2.8, 3.6, 5e4)
    came = {}
    for place, (way, to) in enumerate((("engines", 128), ("memory", 128), ("handed over", 0))):
        monkeypatch.setattr(C, "BY_THE_ENGINES_TO", to)
        came[way] = [C.run(LAW, 36, [], 1000 * place + key, stages=T.stages(profile), goal=goal, only=C.MEMORY if way == "memory" else None)["first"] for key in range(24)]
    assert stats.ks_2samp(came["engines"], came["memory"]).pvalue > 1e-3 and stats.ks_2samp(came["engines"], came["handed over"]).pvalue > 1e-3


@pytest.mark.parametrize("only", WAYS)
def test_a_run_says_when_it_came_there_and_with_which_graph_and_a_longer_one_says_the_same(only):
    goal = -4.0 * 36 - E.configuration_energy(LAW, 36, [])
    made = C.run(LAW, 36, [], 5, stages=[(None, 3.3)], goal=goal, held_times=1.0, only=only)
    assert made["ended"] == C.HELD and made["after"] == pytest.approx(made["first"]) and made["sweeps"] == pytest.approx(2 * made["first"])
    assert all(piece["sheet"]["flat"] for piece in closed_sheets.pieces(36, made["first_edges"]))
    short = C.run(LAW, 36, [], 5, stages=[(None, 3.3)], goal=goal, target=made["first"] / 2, only=only)
    assert short["first"] is None and short["ended"] == C.TARGET and short["sweeps"] == pytest.approx(made["first"] / 2)
    few = C.run(LAW, 36, [], 5, stages=[(None, 3.3)], goal=goal, most=50, only=only)
    assert few["ended"] == C.EVENTS and 50 <= few["changes"] <= 50 + C.LOOKED_AGAIN


def test_a_sheet_put_down_stays_when_cold_and_is_lost_when_hot():
    cold, hot = (T.stays(LAW, 64, beta, 1, sweeps=2e5) for beta in (4.0, 1.5))
    assert cold["held"] > 0.99 and hot["held"] < 0.05 and hot["at_the_end"] > 0


def test_a_law_no_quick_engine_makes_is_refused():
    assert C.covers(LAW, 256) and not C.covers(dict(LAW, dynamics=dict(LAW["dynamics"], zero_temperature=True)), 64)
    with pytest.raises(ValueError):
        C.run(dict(LAW, dynamics=dict(LAW["dynamics"], zero_temperature=True)), 64, [], 1, stages=[(None, 3.0)], goal=0.0)
    with pytest.raises(ValueError):
        C.run(LAW, 64, [], 1, stages=[(10, 3.0), (5, 3.5), (None, 4.0)], goal=0.0)
