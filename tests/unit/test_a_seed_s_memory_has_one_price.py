from __future__ import annotations

import math

import pytest

from graph_scale_dynamics.operations import depth_reach, push, push_ladder, push_reach

GIB = 1024 ** 3
PEAKS = {16_384: [int(0.5 * GIB), int(0.52 * GIB), int(0.6 * GIB)],
         65_536: [int(2.0 * GIB), int(2.1 * GIB), int(2.8 * GIB)]}


def test_a_size_not_run_is_the_window_of_the_largest_size_grown_and_the_push_asks_its_highest_and_a_tenth():
    found = push.seed_memory(PEAKS, 262_144)
    step = math.log(2.1 / 0.52) / math.log(4)
    assert found["priced"] and found["from"] == [16_384, 65_536] and found["growth"] == [round(step, 2)] * 2
    assert found["low"] == pytest.approx(PEAKS[65_536][0] * 4 ** step, rel=1e-6), "the lowest peak, grown as the typical seed"
    assert found["high"] == pytest.approx(PEAKS[65_536][2] * 4 ** step, rel=1e-6), "and the highest"
    assert found["asks"] == math.ceil(found["high"] * depth_reach.SAFETY)
    ran = push.seed_memory(PEAKS, 65_536)
    assert not ran["priced"] and ran["asks"] == ran["high"] == PEAKS[65_536][2], "a size that ran asks what it took"
    assert push.seed_memory({}, 65_536) is None and push.seed_memory({262_144: [GIB]}, 65_536) is None


def test_the_reach_s_line_and_the_table_s_column_are_one_number():
    table = push.memory_windows(PEAKS, set(PEAKS), [16_384, 65_536, 262_144, 1_048_576])
    for n in (262_144, 1_048_576):
        asked = push_reach.needs(PEAKS, n)
        assert asked["needs_bytes"] == math.ceil(table[n]["high"] * depth_reach.SAFETY) and not asked["run"], n
        assert asked["from"] == "N=16,384 to N=65,536"
    assert push_reach.needs(PEAKS, 65_536) == {"needs_bytes": PEAKS[65_536][2], "run": True,
                                               "from": "its own run at N=65,536"}
    assert push_reach.needs({65_536: int(2.8 * GIB)}, 262_144)["needs_bytes"] == math.ceil(int(2.8 * GIB) * 4 * 1.1), (
        "one size alone grows in step with N")
    sizes = [{"n": n, "peaks": seen, "peak_bytes": max(seen)} for n, seen in PEAKS.items()]
    assert push_reach.peaks_of(sizes) == PEAKS and push_reach.peaks_of([{"n": 64, "peak_bytes": 5}]) == {64: [5]}


def test_the_ladder_buys_a_size_at_the_same_price(monkeypatch):
    monkeypatch.setattr(push_ladder, "asked", lambda *_a: None)
    priced = push_ladder.price(None, "10", "L", {}, 262_144, 100 * GIB, peaks=PEAKS)
    window = push.seed_memory(PEAKS, 262_144)
    assert priced["grown_bytes"] == priced["needs_bytes"] == window["asks"], "the first seed is asked at the highest"
    assert priced["expected_bytes"] == window["typical"], "each seed is held at the typical and the ladder's slack"
    assert priced["fits"] and not push_ladder.price(None, "10", "L", {}, 262_144, window["asks"] - 1, peaks=PEAKS)["fits"]
    partly = {262_144: {"typical_bytes": 9 * GIB}}
    assert push_ladder.price(None, "10", "L", partly, 262_144, 100 * GIB,
                             peaks={**PEAKS, 262_144: [9 * GIB]})["grown_bytes"] == window["asks"], (
        "a size under way is still judged by what the sizes below it priced")


def test_the_seeds_priced_are_the_seeds_a_push_row_counts():
    rows = [{"n": 64, "seed": 0, "campaign_id": "10", "job_id": "a", "status": "done", "spent": 3.0, "peak": 100},
            {"n": 64, "seed": 0, "campaign_id": "8", "job_id": "b", "status": "done", "spent": 3.0, "peak": 900},
            {"n": 64, "seed": 1, "campaign_id": "10", "job_id": "c", "status": "leased", "spent": 1.0, "peak": 70},
            {"n": 256, "seed": 0, "campaign_id": "8", "job_id": "d", "status": "done", "spent": 9.0, "peak": 400}]
    assert push.seed_peaks(None, "L", "10", kept={}, rows=rows) == {64: [100], 256: [400]}, (
        "at a size the push runs, its own seeds; a run under way has no peak to count yet")
    assert push.seed_peaks(None, "L", None, kept={}, rows=rows)[64] in ([100], [900]), "a law not pushed: one a seed"
    assert "one window" in push.ONE_PRICE
