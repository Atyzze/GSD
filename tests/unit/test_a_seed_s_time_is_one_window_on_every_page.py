from __future__ import annotations

from datetime import datetime, timezone

import pytest

from graph_scale_dynamics.operations import push, push_ladder


def _ran(n: int, seed: int, spent: float, probe: float | None, *, campaign: str = "8", status: str = "done") -> dict:
    return {"campaign_id": campaign, "n": n, "seed": seed, "status": status, "tried": 1, "spent": spent, "started": None,
            "probe_status": "done" if probe is not None else None, "probe_wall": probe}


def _ladder() -> list[dict]:
    rows = []
    for n, seconds in ((64, 2.0), (256, 3.0), (1024, 9.0), (4096, 33.0), (16384, 144.0)):
        rows += [_ran(n, seed, seconds * factor, seconds / 10) for seed, factor in enumerate((0.9, 1.0, 1.2))]
    return rows


def test_a_size_it_ran_is_its_fastest_seed_to_its_slowest_each_its_run_and_its_read_together():
    windows = push.seed_windows(_ladder() + [_ran(65536, 0, 600.0, None)], {65536: 50.0})
    at = windows[16384]
    assert (at["low"], at["high"], at["seeds"], at["priced"]) == (round(0.9 * 144 + 14.4, 1), round(1.2 * 144 + 14.4, 1), 3, False)
    assert at["typical"] == round(144 + 14.4, 1) and at["evolve"] == 144.0 and at["probe"] == 14.4
    alone = windows[65536]
    assert alone["low"] == alone["high"] == 650.0, "a seed whose probes have not read it yet takes the probes' price"


def test_a_size_above_is_priced_from_every_size_it_ran_the_least_and_the_most_growth_between_any_two():
    windows = push.seed_windows(_ladder())
    at = windows[65536]
    typical = {n: windows[n]["typical"] for n in (64, 256, 1024, 4096, 16384)}
    import math
    steps = [math.log(typical[b] / typical[a]) / math.log(b / a)
             for a, b in ((64, 256), (256, 1024), (1024, 4096), (4096, 16384))]
    held = [min(push.TIME_MOST, max(push.TIME_LEAST, g)) for g in steps]
    assert at["priced"] and at["from"] == [64, 16384]
    assert at["growth"] == [round(min(held), 2), round(max(held), 2)]
    assert at["low"] == pytest.approx(windows[16384]["low"] * 4 ** min(held), abs=0.1)
    assert at["high"] == pytest.approx(windows[16384]["high"] * 4 ** max(held), abs=0.1)
    assert at["low"] <= at["typical"] <= at["high"]
    far = windows[1048576]
    assert far["high"] / far["low"] > at["high"] / at["low"], "the window widens with every size it is carried past"
    assert min(held) == push.TIME_LEAST, "the small sizes, ruled by start-up, grow slower than N: held at N"


def test_the_time_left_counts_down_from_the_same_window_its_typical_inside_it():
    windows = push.seed_windows(_ladder(), {65536: 70.0})
    clock = datetime(2026, 12, 4, 9, 20, 0, tzinfo=timezone.utc)
    rows = _ladder() + [dict(_ran(65536, seed, 0.0, None, campaign="10", status="leased"), started="2026-12-04T09:14:00Z")
                        for seed in range(3)]
    size = {s["n"]: s for s in push.runs(rows, now=clock, prefer="10", windows=windows)["sizes"]}[65536]
    window = windows[65536]
    assert size["window"] == window
    assert size["left_window"] == [round(window["low"] - 360.0, 1), round(window["high"] - 360.0, 1)]
    assert size["left_window"][0] <= size["left_seconds"] <= size["left_window"][1], (
        "the typical time left lies inside the window the time a seed column shows")
    assert size["typical_seconds"] + size["probe_seconds"] == pytest.approx(window["typical"], abs=0.2)
    assert size["ends_window_utc"][0] < size["ends_window_utc"][1]


def test_a_seed_past_the_slow_end_of_its_window_has_nothing_left_and_says_so():
    windows = {65536: {"n": 65536, "low": 600.0, "high": 700.0, "typical": 650.0, "evolve": 600.0, "probe": 50.0}}
    assert push.window_left(windows[65536], {"seconds": 720.0, "probe_seconds": 10.0}) == [0.0, 0.0]
    assert push.window_left(windows[65536], {"seconds": 640.0, "probe_seconds": 20.0}) == [0.0, 40.0]
    assert push.window_left(None, {"seconds": 1.0}) is None


def test_the_law_page_s_rows_carry_the_window_beside_their_run_times():
    found = [{"n": n, "runs": 3, "seconds": s, "peak_bytes": 10_000_000 * i, "edges": None}
             for i, (n, s) in enumerate(((64, 2.0), (256, 3.0), (1024, 9.0), (4096, 33.0), (16384, 144.0)), 1)]
    windows = push.seed_windows(_ladder())
    rows = {row["n"]: row for row in push.cost(None, "law", found=found, windows=windows)["sizes"]}
    assert rows[4096]["seed"] == windows[4096] and rows[65536]["seed"] == windows[65536]
    assert rows[4096]["seconds"] == windows[4096]["typical"], "a row with its window reads its time from it, as every column does"
    assert "seed" not in push.cost(None, "law", found=found)["sizes"][0], "a caller with no windows gets the rows as before"


def test_the_rung_under_way_ends_when_its_youngest_seed_is_read_not_a_whole_run_from_now():
    evolved, read = push_ladder._rung_times(1000.0, 624.0, 1, 420.0, 80.0)
    assert (evolved, read) == (1204.0, 1284.0), "624 s a run, its youngest seed 420 s in, then its probes"
    assert push_ladder._rung_times(1000.0, 624.0, 2, 420.0, 80.0) == (1828.0, 1908.0), "a second pass is a whole run"
    assert push_ladder._rung_times(1000.0, 624.0, 1, None, 0.0) == (1624.0, 1624.0), "a rung not begun takes a whole run"
    assert push_ladder._rung_times(1000.0, 624.0, 1, 900.0, 80.0) == (1000.0, 1080.0), "a seed past its time has no run left"
    assert push_ladder._rung_times(1000.0, None, 1, None, 0.0) is None
