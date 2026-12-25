from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.research import babe_draws, babe_late, babe_moves, quiet_moves, sheet_moves
from graph_scale_dynamics.services.worker import drawn_stretches as W
from graph_scale_dynamics.services.worker import engine_registry as R
from graph_scale_dynamics.services.worker import quiet_phase as P
from tests.unit.test_the_edges_of_a_law_are_walked_out_to_and_halved import _spec

NAME = "rust" if R.available_engines()["rust"]["available"] else R.REFERENCE
needs_the_registers = pytest.mark.skipif(bool(sheet_moves.lacking(needs=babe_draws.NEEDS)), reason="the engines for sheets need AVX-512")


def _run(n, sweeps, checkpoint=None, contract=P.DRAWN, **more):
    return P.simulate_of(NAME, {P.KEY: contract})(_spec(), n, 7, target_sweeps=sweeps, resume_checkpoint=checkpoint, mean_degree_cap=32.0, only="empty", **more)


def _whole(course, sweeps, changes):
    assert course[0]["from"] == 0 and course[-1]["to"] == sweeps and all(one["to"] == after["from"] for one, after in zip(course, course[1:], strict=False)), course
    assert all(one["by"] != after["by"] for one, after in zip(course, course[1:], strict=False)) and sum(one["changes"] for one in course) == changes


def test_every_name_is_that_of_an_engine_there_is():
    assert set(P.NAMES) == {engine.CONTRACT for engine in (quiet_moves, sheet_moves, babe_moves, babe_draws, babe_late)}


@needs_the_registers
@pytest.mark.parametrize("n, contract, later", [(64, P.SOONER, {"sheet"}), (300, P.DRAWN, {"babe draws", "babe"}), (64, P.EVERY_SIZE, {"babe draws", "sheet"}), (300, P.EVERY_SIZE, {"babe draws", "babe"})])
def test_a_run_says_from_which_sweep_to_which_each_engine_ran_and_what_it_changed(n, contract, later):
    P.SPENT.begin()
    [chain] = _run(n, 9_000, contract=contract)["sampling_checkpoint"]["chains"]
    course = P.SPENT.said()[P.COURSE]
    _whole(course, 9_000, sum(chain["accepted"].values()))
    assert course[0]["by"] == ("babe draws" if contract == P.EVERY_SIZE else NAME) and {one["by"] for one in (course if contract == P.EVERY_SIZE else course[1:])} & later and {one["by"] for one in course} <= {NAME, *later}
    assert json.loads(json.dumps(course)) == course


@needs_the_registers
def test_a_run_saved_and_gone_on_with_tells_the_same_course_and_what_was_lost_of_it_is_not_in_it(monkeypatch):
    monkeypatch.setattr(W, "goes_on_by", lambda _spec, _n, edges: W.BY_DRAWS if len(edges) % 3 == 0 else W.BY_LISTS)
    monkeypatch.setattr(W, "WEIGHED_AGAIN", 7)

    def told():
        return [(one["by"], one["from"], one["to"], one["changes"]) for one in P.SPENT.said()[P.COURSE]]
    P.SPENT.begin()
    [chain] = _run(300, 4_000)["sampling_checkpoint"]["chains"]
    whole = told()
    _whole(P.SPENT.said()[P.COURSE], 4_000, sum(chain["accepted"].values()))
    assert len(whole) > 3, "it went over more than once"
    P.SPENT.begin()
    first = _run(300, 2_900)
    saved = json.loads(json.dumps(P.SPENT.said()))
    _run(300, 3_500, first["sampling_checkpoint"])
    P.SPENT.begin(saved)
    _run(300, 4_000, first["sampling_checkpoint"])
    assert told() == whole
    P.SPENT.begin(saved)
    _run(300, 3_500, first["sampling_checkpoint"])
    _run(300, 4_000, first["sampling_checkpoint"])
    assert told() == whole, "a part made twice is told once"


@needs_the_registers
def test_a_run_drawn_from_its_first_move_and_cut_anywhere_tells_the_same_course(tmp_path):
    def told():
        return [(one["by"], one["from"], one["to"], one["changes"]) for one in P.SPENT.said()[P.COURSE]]
    P.SPENT.begin()
    [chain] = _run(256, 60_000, contract=P.EVERY_SIZE)["sampling_checkpoint"]["chains"]
    whole = told()
    _whole(P.SPENT.said()[P.COURSE], 60_000, sum(chain["accepted"].values()))
    P.SPENT.begin()
    checkpoint = None
    for sweeps in (37, 700, 5_000, 41_000, 60_000):
        saved, made = json.loads(json.dumps(P.SPENT.said())), _run(256, sweeps, checkpoint, contract=P.EVERY_SIZE)
        P.SPENT.begin(saved)
        made, checkpoint = _run(256, sweeps, checkpoint, contract=P.EVERY_SIZE), made["sampling_checkpoint"]
    assert told() == whole
    stop = tmp_path / "stop"
    stop.touch()
    P.SPENT.begin()
    held = _run(256, 60_000, stop_file=str(stop), contract=P.EVERY_SIZE)
    assert held["stopped"] and (P.COURSE not in P.SPENT.said() or P.SPENT.said()[P.COURSE][-1]["to"] * 256 == held["sampling_checkpoint"]["in_segment"]["next_move"])


def test_a_law_the_quiet_phase_does_not_cover_is_told_as_the_engine_s_own_whole():
    P.SPENT.begin()
    warm = P.simulate_of(NAME, {P.KEY: P.DRAWN})(_spec(), 2048, 1, target_sweeps=3, only="empty") if not W.covers(_spec(), 2048) else P.simulate_of(NAME, {P.KEY: P.SOONER})(_spec(), 2048, 1, target_sweeps=3, only="empty")
    [one] = P.SPENT.said()[P.COURSE]
    [chain] = warm["sampling_checkpoint"]["chains"]
    assert (one["by"], one["from"], one["to"], one["changes"]) == (NAME, 0, 3, sum(chain["accepted"].values()))
