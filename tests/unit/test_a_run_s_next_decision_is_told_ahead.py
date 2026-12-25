from __future__ import annotations

import math
import shutil
import subprocess
from pathlib import Path

import pytest

from graph_scale_dynamics.operations import next_decision as D
from graph_scale_dynamics.operations import run_window as W
from graph_scale_dynamics.scaleflow.one_shot import SAVE_EVERY_UNITS

ROOT = Path(__file__).resolve().parents[2]
node = shutil.which("node")
RUNS = [
    ([(128000, 20.2), (256000, 23.9), (512000, 28.1), (1024000, 33.9), (2048000, 40.6), (4096000, 49.7), (8192000, 58.2), (16384000, 68.0), (32768000, 78.6), (65536000, 93.9), (131072000, 121.7), (262144000, 176.3), (524288000, 271.8), (1048576000, 474.4)],
     [(65262933, 92.8), (98030933, 108.1), (130525867, 120.5), (163840000, 133.7), (196608000, 147.7), (229376000, 162.4), (262144000, 174.9), (294912000, 188.0), (327680000, 201.8), (360448000, 212.8), (393216000, 224.1), (425984000, 235.6), (458752000, 247.0), (491520000, 257.6), (524288000, 270.1), (557056000, 285.3), (585454933, 296.2), (618222933, 307.4), (650990933, 316.7), (683758933, 325.4), (716526933, 337.0), (749294933, 356.0), (782062933, 373.5), (814830933, 388.1), (847598933, 398.6), (880366933, 410.7), (913134933, 423.9), (945902933, 435.7), (978670933, 447.8), (1011438933, 458.5), (1044206933, 471.3)]),
    ([(128000, 19.3), (256000, 22.2), (512000, 26.7), (1024000, 31.6), (2048000, 37.5), (4096000, 44.9), (8192000, 50.8), (16384000, 58.0), (32768000, 69.3), (65536000, 88.6), (131072000, 117.7), (262144000, 171.1), (524288000, 263.8), (1048576000, 465.8)],
     [(65262933, 87.0), (98030933, 103.6), (130525867, 116.1), (163840000, 130.6), (196608000, 144.3), (229376000, 157.1), (262144000, 170.0), (294912000, 182.7), (327680000, 194.1), (360448000, 205.0), (393216000, 215.7), (425984000, 226.5), (458752000, 236.4), (491520000, 249.9), (524288000, 262.3), (557056000, 277.5), (589824000, 290.6), (600746667, 296.5), (633514667, 305.3), (666282667, 316.2), (699050667, 326.4), (731818667, 336.3), (764586667, 354.5), (797354667, 372.3), (830122667, 385.9), (862890667, 397.3), (895658667, 407.4), (928426667, 419.3), (961194667, 430.9), (993962667, 442.7), (1004885333, 448.2), (1037653333, 460.2)])]


def _rows(decisions):
    return [{"sweeps": sweeps, "seconds": seconds} for sweeps, seconds in decisions]


def _at_the_old_pace(before, now, coming):
    (a, spent), (b, then) = before
    return (coming - now) * (then - spent) / (b - a)


@pytest.mark.parametrize("decisions,inside", RUNS)
def test_on_two_recorded_runs_it_is_nearer_than_the_pace_of_the_stretch_before(decisions, inside):
    told, old = [], []
    for at in range(3, len(decisions) - 1):
        (now, spent), (coming, came) = decisions[at], decisions[at + 1]
        found = D.told(_rows(decisions[:at + 1]), now, spent, coming)
        assert found["gone_seconds"] == 0.0 and found["since"] == {"sweeps": now, "seconds": spent}
        told.append(abs(math.log(found["left_seconds"] / (came - spent))))
        old.append(abs(math.log(_at_the_old_pace(decisions[at - 1:at + 1], now, coming) / (came - spent))))
    assert sorted(told)[len(told) // 2] < 0.6 * sorted(old)[len(old) // 2] and max(told[-4:]) < 0.3, (told, old)


def test_inside_a_stretch_it_is_near_and_says_how_near():
    held, of = 0, 0
    for decisions, inside in RUNS:
        for now, spent in inside:
            coming, came = next(one for one in decisions if one[0] >= now)
            since = max([0, *(sweeps for sweeps, _seconds in decisions if sweeps <= now)])
            if came - spent < 5.0:
                continue
            found = D.told(_rows([one for one in decisions if one[0] <= now]), now, spent, coming)
            assert abs(math.log(found["left_seconds"] / (came - spent))) < 0.35, (now, since, found, came - spent)
            held, of = held + (abs(found["left_seconds"] - (came - spent)) <= found["within_seconds"] + 2.0), of + 1
    assert of >= 30 and held >= 0.8 * of, (held, of)


def test_a_pace_that_changes_on_the_way_is_followed():
    rows, past, spent = _rows([(1_000_000, 100.0), (2_000_000, 200.0)]), [], 200.0
    for at in range(2_050_000, 4_000_000, 50_000):
        past.append((at, spent := spent + (5.0 if at <= 3_000_000 else 10.0)))
    whole = [D.told(rows, at, seconds, 4_000_000) for at, seconds in past]
    seen = [D.told(rows, at, seconds, 4_000_000, past[:place]) for place, (at, seconds) in enumerate(past)]
    truth = [10.0 * (4_000_000 - at) / 50_000 for at, _seconds in past]
    assert [round(one["left_seconds"], 1) for one in seen[:20]] == [round(one["left_seconds"], 1) for one in whole[:20]], "until the middle the whole stretch counts"
    assert all(abs(a["left_seconds"] - c) <= abs(b["left_seconds"] - c) for a, b, c in zip(seen[22:], whole[22:], truth[22:], strict=True)) and abs(seen[-9]["left_seconds"] / truth[-9] - 1) < 0.01 < 0.2 < abs(whole[-9]["left_seconds"] / truth[-9] - 1), (seen[-9], whole[-9], truth[-9])


def test_a_pace_that_swings_widens_the_give_or_take_and_a_steady_one_does_not():
    rows, at, coming = _rows([(1_000_000, 100.0), (2_000_000, 200.0)]), 3_000_000, 4_000_000
    steady = [(2_000_000 + 50_000 * step, 200.0 + 5.0 * step) for step in range(1, 20)]
    swings, spent = [], 200.0
    for step in range(1, 20):
        swings.append((2_000_000 + 50_000 * step, spent := spent + (2.5 if step % 8 < 4 else 7.5)))
    calm, wild, blind = (D.told(rows, at, seconds, coming, past) for seconds, past in ((300.0, steady), (spent + 5.0, swings), (300.0, ())))
    assert calm["within_seconds"] == blind["within_seconds"] and wild["within_seconds"] / wild["left_seconds"] > 2 * calm["within_seconds"] / calm["left_seconds"], (calm, wild, blind)


def test_what_the_page_s_answer_says_of_itself_is_filled_in():
    assert W.SAID.endswith(D.SAID) and "{" not in W.SAID + D.SAID, W.SAID


def test_the_give_or_take_never_promises_the_second():
    last = D.told(_rows([(1_000_000, 100.0), (2_000_000, 200.0)]), 3_960_000, 396.0, 4_000_000)
    assert abs(last["left_seconds"] - 4.0) < 0.1 and last["within_seconds"] == D.SECONDS_AT_LEAST == 10.0, last


def test_the_saves_a_page_saw_are_kept_for_as_many_runs_and_saves_as_it_needs(monkeypatch):
    monkeypatch.setattr(W, "_SAVES", type(W._SAVES)())
    for at in range(W.SAVES_KEPT + 20):
        found = W.saves_seen("one", float(at), 2.0 * at)
    assert len(found) == W.SAVES_KEPT and found[-1] == (W.SAVES_KEPT + 19.0, 2.0 * (W.SAVES_KEPT + 19)) and W.saves_seen("one", found[-1][0], found[-1][1]) == found
    for run in range(W.RUNS_FOLLOWED):
        W.saves_seen(f"run {run}", 1.0, 1.0)
    assert len(W._SAVES) == W.RUNS_FOLLOWED and "one" not in W._SAVES


def test_it_says_nothing_before_there_is_anything_to_go_by():
    assert D.told([], 0, 0.0, 250) is None
    first = D.told([], 100, 5.0, 250)
    assert first["left_seconds"] == 7.5 and first["gone_seconds"] == 5.0 and first["since"] == {"sweeps": 0, "seconds": 0.0}
    even = D.told(_rows([(250 * 2 ** k, 2.0 * 2 ** k) for k in range(6)]), 12_000, 96.0, 16_000)
    assert even["left_seconds"] == 32.0 and even["within_seconds"] == D.SECONDS_AT_LEAST and even["pace"] == pytest.approx(125.0)
    assert D.told(_rows([(250, 2.0)]), 500, 4.0, 500)["left_seconds"] == 0.0
    again = _rows([(250, 2.0), (250, 2.0), (500, 2.0), (1000, 6.0)])
    assert D.told(again, 1000, 6.0, 2000)["left_seconds"] > 0, "a stretch that took no time is passed over"


def test_the_next_picture_comes_a_fixed_work_after_the_last_or_with_the_decision():
    units = SAVE_EVERY_UNITS // 1000
    history = [{"cumulative_sweeps": 1000, "wall_seconds_so_far": 10.0, "work_units": 1000 * units, "failures": []}, {"cumulative_sweeps": 2000, "wall_seconds_so_far": 20.0, "work_units": 2000 * units, "failures": []}, {"cumulative_sweeps": 4000, "wall_seconds_so_far": 40.0, "work_units": 4000 * units, "failures": []}]
    saved = {"n": 10, "history": history, "multiplier": 32, "consecutive": 0, "cap": None, "moves": 50_000, "seconds": 50.0}
    found = W.decisions_of(saved, {"dynamics": {"sweeps": 250}}, {})["next"]
    assert found["left_seconds"] == 30.0 and found["picture"] == {"sweeps": 6000, "left_seconds": 10.0, "every_seconds": 10.0, "with_the_decision": False}
    late = W.decisions_of(dict(saved, moves=75_000, seconds=75.0), {"dynamics": {"sweeps": 250}}, {})["next"]
    assert late["picture"] == {"sweeps": 8000, "left_seconds": 5.0, "every_seconds": 10.0, "with_the_decision": True}
    assert W.decisions_of(dict(saved, history=[]), {"dynamics": {"sweeps": 250}}, {})["next"]["picture"] is None, "before the first decision nobody knows what a sweep weighs"


def test_what_is_said_of_a_run_says_how_the_next_decision_is_reckoned():
    assert W.SAID.endswith(D.SAID) and "{" not in W.SAID


@pytest.mark.skipif(node is None, reason="node is not installed")
def test_the_bar_fills_with_the_time_and_says_when():
    result = subprocess.run([node, str(ROOT / "tests" / "ui" / "run_next_check.js"), str(ROOT / "graph_scale_dynamics" / "resources" / "ui")], capture_output=True, text=True, timeout=240)
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    assert result.returncode == 0 and result.stdout.strip() == "OK", result.stdout[-4000:] + result.stderr[-2000:]
