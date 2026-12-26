from __future__ import annotations

import ctypes
import heapq
import json
import math
import random
from collections import Counter

import numpy as np
import pytest

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import babe_draws as D
from graph_scale_dynamics.research import cooled_moves as C
from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.research import sheet_moves
from graph_scale_dynamics.research import temperature_curve as K
from graph_scale_dynamics.research import temperature_curve_reading as R
from graph_scale_dynamics.research import temperature_curve_study as S
from graph_scale_dynamics.research import temperature_profile as T

DESIGN = json.loads(S.DESIGN.read_text(encoding="utf-8"))
BABE = S.law_of(DESIGN)
quick = pytest.mark.skipif(bool(sheet_moves.lacking(needs=D.NEEDS)), reason="this processor lacks the engines' instructions")


def _begun(degree: int, n: int, start: str, factor: float, seed: int = 0) -> dict:
    return K.begin(degree, n, start, factor, S.beta_of(DESIGN, n, factor), seed, DESIGN["dense"])


def test_the_curve_is_the_one_gsd2_runs_and_the_law_is_babe():
    assert [round(S.beta_of(DESIGN, n, 1.0), 2) for n in DESIGN["sizes"]] == [3.19, 3.57, 3.95, 4.33, 4.71]
    assert DESIGN["law"]["id"].startswith("a283415b10db0ffe") and DESIGN["sizes"] == [64, 128, 256, 512, 1024] and DESIGN["degrees"] == [4, 3, 5]
    assert len(DESIGN["factors"]) == 10 and DESIGN["seeds"] * len(DESIGN["factors"]) == 100 and DESIGN["starts"] == ["empty", "random"] and DESIGN["dense"] == DESIGN["cap"] == 32.0
    with pytest.raises(ValueError, match="and not a283415b"):
        S.law_of(dict(DESIGN, law=dict(DESIGN["law"], square=7.0)))


@quick
@pytest.mark.parametrize(("degree", "factor", "pieces"), [(4, 1.0, None), (3, 0.5, 8), (5, 1.3, None)])
def test_a_dense_graph_and_an_empty_one_both_come_to_the_lowest_energy(degree, factor, pieces):
    for start in (K.EMPTY, K.RANDOM):
        ended = K.go_on(BABE, _begun(degree, 64, start, factor))
        law = K.law_of(BABE, degree)
        assert ended["ended"] == K.THERE and E.configuration_energy(law, 64, ended["edges"]) == pytest.approx(T.goal_of(law, 64)) == pytest.approx(-64.0 * degree)
        assert ended["course"][0][1] == (32.0 if start == K.RANDOM else 0.0) and len(ended["edges"]) == 32 * degree
        if pieces is not None:
            assert K.ended_as(degree, 64, ended["edges"])["pieces"] == pieces
        held = K.stays(BABE, ended)
        assert 0.0 < held["held"] <= 1.0


@quick
@pytest.mark.parametrize("start", [K.EMPTY, K.RANDOM])
def test_a_run_that_is_stopped_after_every_part_is_the_run_that_is_not(start, tmp_path):
    whole = K.go_on(BABE, _begun(4, 64, start, 1.0, 3))
    state = _begun(4, 64, start, 1.0, 3)
    while state["ended"] is None:
        state = json.loads(json.dumps(K.go_on(BABE, state, cpu_to=state["cpu"] + 1e-12), default=float))
    assert [tuple(pair) for pair in state["edges"]] == whole["edges"]
    assert all(state[key] == whole[key] for key in ("sweeps", "changes", "part", "course", "makers"))
    (tmp_path / "stop").touch()
    stopped = K.go_on(BABE, _begun(4, 256, K.EMPTY, 1.0, 3), stop_file=str(tmp_path / "stop"))
    assert stopped["ended"] is None and stopped["changes"] < 5_000_000


def _told(spec: dict, n: int, edges, beta: float) -> dict:
    law, library, bound = C.at_beta(spec, beta), K._drawing()._library(), ctypes.c_double()
    given = K._given(law, n, np.array(edges, dtype=np.int32).reshape(-1, 2))
    count = library.gsd_draws_told(*given, 0, np.zeros(5, dtype=np.int32), np.zeros(2), ctypes.byref(bound))
    who, what = np.zeros(5 * count + 5, dtype=np.int32), np.zeros(2 * count + 2)
    library.gsd_draws_told(*given, count, who, what, ctypes.byref(bound))
    out: Counter = Counter()
    for (kind, a, b, c, d), (_price, chance) in zip(who[:5 * count].reshape(-1, 5).tolist(), what[:2 * count].reshape(-1, 2).tolist(), strict=True):
        gone, came = ({frozenset((a, b)), frozenset((c, d))}, {frozenset((a, c)), frozenset((b, d))}) if D.KINDS[kind] == "swapped" else ({frozenset((a, b))}, set())
        out[(frozenset(gone), frozenset(came))] += chance
    return out


@quick
@pytest.mark.parametrize("degree", [3, 4, 5])
def test_every_move_has_the_chance_the_quiet_engine_gives_it_far_from_the_curve_too(degree):
    n, law = 64, K.law_of(BABE, degree)
    for factor in (0.35, 0.6, 1.0, 1.4):
        beta, state = S.beta_of(DESIGN, n, factor), _begun(degree, n, K.EMPTY, factor, 5)
        for _part in range(3):
            state = K.go_on(BABE, state, cpu_to=state["cpu"] + 1e-12)
            if state["ended"] or K.draws_a_try(C.at_beta(law, beta), n, np.array(state["edges"])) is None:
                break
            theirs: Counter = Counter()
            for move in Q.moves(C.at_beta(law, beta), n, [tuple(sorted(pair)) for pair in state["edges"]]):
                theirs[(frozenset(map(frozenset, move["off"])), frozenset(map(frozenset, move["on"]))) if "off" in move else (frozenset({frozenset(move["toggle"])}), frozenset())] += move["chance"]
            mine = _told(law, n, state["edges"], beta)
            least = 1e-9 * max(theirs.values())
            assert {move for move, chance in mine.items() if chance > least} == {move for move, chance in theirs.items() if chance > least}
            assert all(mine[move] == pytest.approx(chance, rel=1e-9) for move, chance in theirs.items() if chance > least)


@quick
def test_the_first_finished_graph_comes_when_the_weighed_engine_says_it_does():
    n, degree, factor, seeds = 16, 3, 0.9, 120
    law = C.at_beta(K.law_of(BABE, degree), S.beta_of(DESIGN, n, factor))
    goal = T.goal_of(law, n) - E.configuration_energy(law, n, [])
    mine = np.sort([K.go_on(BABE, _begun(degree, n, K.EMPTY, factor, seed))["sweeps"] for seed in range(seeds)])
    theirs = np.sort([C.run(law, n, [], 10 ** 6 + seed, stages=[(None, law["dynamics"]["beta"])], goal=goal, only=C.ENGINES)["first"] for seed in range(seeds)])
    every = np.concatenate([mine, theirs])
    apart = np.abs(np.searchsorted(mine, every, side="right") - np.searchsorted(theirs, every, side="right")).max() / seeds
    assert apart < 1.95 * math.sqrt(2 / seeds)


def _simulated(best, cores: int = 16, wide: float = 0.12, seed: int = 1, design: dict = DESIGN) -> tuple[dict, list, dict]:
    draw, rows, states, need, busy, inside, clock = random.Random(seed), {}, {}, {}, [], set(), 0.0
    price = dict(zip(design["sizes"], (0.15, 3.0, 20.0, 200.0, 400.0), strict=False))
    while True:
        legs, over, cells = S.owed(design, rows, states)
        over = [run for run in over if S.run_name(run) not in inside]
        for run in over:
            rows[S.run_name(run)] = dict(run, **states.pop(S.run_name(run), {"cpu": 0.0, "sweeps": 0.0}))
        if over:
            continue
        for leg in legs[:4 * cores]:
            name = S.run_name(leg)
            if len(busy) < cores and name not in inside:
                x = math.log(leg["factor"] / best(leg["degree"], leg["n"]))
                need.setdefault(name, draw.expovariate(1.0) * price[leg["n"]] * math.exp((x / wide) ** 2 / 2) if x > -3 * wide else math.inf)
                end = min(need[name], leg["cpu_to"])
                heapq.heappush(busy, (clock + end - leg["spent"], name, end, leg))
                inside.add(name)
        if not busy:
            return rows, cells, need
        clock, name, end, leg = heapq.heappop(busy)
        inside.discard(name)
        if end >= need[name]:
            states.pop(name, None)
            rows[name] = {"contract": S.ROW, **{key: leg[key] for key in ("degree", "n", "start", "factor", "seed", "beta")}, "ended": K.THERE, "cpu": end, "sweeps": end * 1e6, "changes": 1, "held": 1.0, "pieces": 1, "as": {"a torus": 1}}
        else:
            states[name] = {"cpu": end, "sweeps": end * 1e6}


@pytest.fixture(scope="module")
def played():
    small = dict(DESIGN, sizes=DESIGN["sizes"][:3])
    truth = {4: 1.0, 3: 0.5, 5: 1.27}
    rows, cells, _need = _simulated(lambda degree, _n: truth[degree], design=small)
    return small, truth, rows, cells


def test_the_study_ends_with_the_best_temperature_between_two_worse_ones_wherever_it_lies(played):
    design, truth, rows, cells = played
    assert len(cells) == 9 and all(cell.closed for cell in cells)
    for cell in cells:
        assert set(design["factors"]) <= set(cell.factors) and cell.factors[0] < truth[cell.degree] < cell.factors[-1]
        near = sorted(cell.factors, key=lambda factor: abs(math.log(factor / truth[cell.degree])))[0]
        assert abs(math.log(near / truth[cell.degree])) < 0.09
        for factor in cell.factors:
            ended = Counter(rows[S.run_name(run)]["ended"] for run in cell.runs(factor))
            assert sum(ended.values()) == 20
            if not any(rows[S.run_name(run)]["ended"] == K.THERE for run in cell.first(factor)):
                assert ended[S.LEFT_OUT] == 16 and ended[S.GIVEN_UP] == 4, "four runs that do not come there are enough to leave a temperature"
        assert sum(rows[S.run_name(run)]["ended"] == K.THERE for run in cell.runs(near)) >= 17
    assert S.owed(design, rows, {})[0] == []


def test_a_degree_no_temperature_brings_there_is_left_after_its_first_size_and_costs_a_bounded_time():
    design = dict(DESIGN, sizes=DESIGN["sizes"][:3], degrees=[4, 5])
    rows, cells, _need = _simulated(lambda degree, n: 1.0 if degree == 4 or n == 64 else 1e9, design=design)
    assert [(cell.degree, cell.n) for cell in cells] == [(4, 64), (4, 128), (4, 256), (5, 64), (5, 128)] and all(cell.closed for cell in cells)
    left = cells[-1]
    assert left.nothing_there() and set(design["factors"]) < set(left.factors) and len(left.factors) <= 14
    spent = [row["cpu"] for row in rows.values() if (row["degree"], row["n"]) == (5, 128)]
    assert max(spent) <= design["rules"]["at_most_cpu"]["128"] and sum(one > 0 for one in spent) == 4 * len(left.factors)
    assert R.words(design, R.judge(design, list(rows.values())), S.how_far(design, rows, {}, cells, 0)).count("No temperature brought three graphs there at degree 5, N=128") == 1


def test_a_known_best_is_read_and_the_curve_is_judged_by_it(played):
    design, truth, rows, _cells = played
    judged = R.judge(design, list(rows.values()))
    met = []
    for degree, factor in truth.items():
        for n, cell in judged["cells"][str(degree)].items():
            best = cell["best"][R.SWEEPS]
            assert best["factor"] == pytest.approx(factor, rel=0.1), (degree, n)
            met.append(best["factor_in"][0] <= factor <= best["factor_in"][1])
    assert sum(met) >= len(met) - 3
    answers = {(one["degree"], one["asks"]): one["answer"] for one in judged["verdicts"]}
    good = [answers[(degree, f"is the curve within 1.25 times the best at every size, by {R.TOLD_BY[R.BOTH]}")] for degree in (4, 3, 5)]
    assert good == ["yes", "no", "no"]
    line = judged["lines"]["4"][R.SWEEPS]
    assert line["rate_in"][0] < 0.55 < line["rate_in"][1] and line["own"] == pytest.approx(0.9, abs=0.6)
    text = R.words(design, judged)
    assert "beta = 0.9 + 0.55 x ln N" in text and "—" not in text


def test_the_two_measures_are_told_apart_where_they_differ():
    rows = [{"degree": 4, "n": 64, "start": start, "factor": factor, "beta": factor * 3.19, "seed": seed, "ended": K.THERE, "sweeps": 1e6 * math.exp((math.log(factor / 1.0) / 0.1) ** 2 / 2) * (1 + 0.01 * seed), "changes": 5,
             "cpu": math.exp((math.log(factor / 1.2) / 0.1) ** 2 / 2) * (1 + 0.01 * seed), "yard": [0.05], "held": 1.0, "pieces": 1, "as": {"a torus": 1}}
            for factor in (0.9, 1.0, 1.1, 1.2, 1.3) for seed in range(10) for start in ("empty", "random")]
    cell = R.of_cell(R.evened(rows))
    assert cell["best"][R.SWEEPS]["factor"] == pytest.approx(1.0, rel=0.02) and cell["best"][R.CPU]["factor"] == pytest.approx(1.2, rel=0.02) and 1.05 < cell["best"][R.BOTH]["factor"] < 1.15
    told = next(one for one in R.judge(dict(DESIGN, sizes=[64], degrees=[4]), rows)["verdicts"] if one["asks"].startswith("do sweeps"))
    assert told["answer"] == "no"


def test_a_no_needs_runs_that_show_it():
    said = lambda costs, low, high: R.on_the_curve({"curve_costs": costs, "curve_costs_in": [low, high]}, 1.25)
    assert (said(1.1, 1.0, 1.9), said(1.4, 1.1, 2.0), said(1.6, 1.3, 2.0), said(None, math.nan, math.nan), R.on_the_curve(None, 1.25)) == (True, None, False, False, None)


def test_a_slow_core_is_evened_out():
    rows = R.evened([{"cpu": 1.0, "yard": [0.05]}, {"cpu": 2.0, "yard": [0.1]}, {"cpu": 1.0, "yard": [0.05]}, {"cpu": 3.0}])
    assert [row["cpu_even"] for row in rows] == [1.0, 1.0, 1.0, 3.0]


@quick
def test_a_small_study_runs_is_stopped_goes_on_and_writes_its_page(tmp_path):
    design = dict(DESIGN, degrees=[4], sizes=[64], factors=[0.95, 1.05, 1.15], seeds=2, rules=dict(DESIGN["rules"], few=2, enough_there=1, wider=dict(DESIGN["rules"]["wider"], least=0.9, most=1.2)))
    told = []
    cells = S.run(design, BABE, tmp_path, 2, say=told.append, shown=S.shown_as_page)
    rows, states = S.kept(tmp_path)
    assert all(cell.closed for cell in cells) and len(rows) >= 12 and not states and "cost of one" not in told
    page = (tmp_path / S.PAGE).read_text(encoding="utf-8")
    assert "data:image/png;base64," in page and "The best temperature at each size" in page
    before = (tmp_path / S.ROWS).read_bytes()
    S.run(design, BABE, tmp_path, 1, say=told.append)
    assert (tmp_path / S.ROWS).read_bytes() == before, "what is done is not done again"
    with pytest.raises(ValueError, match="another design"):
        S.run(dict(design, seeds=3), BABE, tmp_path, 1, say=told.append)
