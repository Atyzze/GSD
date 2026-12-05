from __future__ import annotations

from datetime import datetime, timezone

import pytest

from graph_scale_dynamics.operations import push

NOW = datetime(2026, 12, 5, 9, 30, 0, tzinfo=timezone.utc)
GIB = 2 ** 30
KEPT = {16384: [{"job_id": "z0", "campaign": "11", "seed": 0}]}


def _job(job: str, campaign: str, n: int, seed: int, spent: float, peak: int | None, *, status: str = "done",
         probe: float | None = 20.0) -> dict:
    return {"job_id": job, "campaign_id": campaign, "n": n, "seed": seed, "status": status, "tried": 1,
            "spent": spent, "peak": peak, "started": None, "probe_status": "done" if probe is not None else None,
            "probe_wall": probe}


def _sixteen_thousand() -> list[dict]:
    return [_job("p1", "10", 16384, 1, 80.0, int(0.18 * GIB)), _job("p2", "10", 16384, 2, 115.0, int(0.19 * GIB)),
            _job("z0", "11", 16384, 0, 105.0, int(0.17 * GIB)),
            _job("n0", "5", 16384, 0, 100.0, int(0.25 * GIB)), _job("n1", "5", 16384, 1, 60.0, int(0.16 * GIB)),
            _job("n2", "5", 16384, 2, 95.0, int(0.18 * GIB))]


def _ladder(peaks: dict[int, float]) -> list[dict]:
    rows = []
    for n, peak in sorted(peaks.items()):
        rows += [_job(f"{n}-{seed}", "10", n, seed, n / 100.0 * (1 + seed / 10), int(peak * GIB * (1 + seed / 20)))
                 for seed in range(3)]
    return rows


def test_every_column_of_a_size_reads_the_seeds_the_push_counts_its_own_and_those_it_keeps():
    chosen = push.counted(_sixteen_thousand(), prefer="10", kept=KEPT, now=NOW)
    assert sorted((row["campaign_id"], row["seed"], row["kept"]) for row in chosen) == [
        ("10", 1, False), ("10", 2, False), ("11", 0, True)], "campaign 5's seeds are not the push's to count"
    windows = push.seed_windows(chosen)
    window = windows[16384]
    assert (window["seeds"], window["low"], window["high"]) == (3, 100.0, 135.0)
    assert (window["memory"]["seeds"], window["memory"]["low"], window["memory"]["high"]) == (
        3, int(0.17 * GIB), int(0.19 * GIB)), "a seed's memory reads the very seeds of its time"
    size = push.runs(_sixteen_thousand(), now=NOW, prefer="10", kept=KEPT, windows=windows)["sizes"][0]
    assert [(seed["seed"], seed["campaign"], seed["kept"]) for seed in size["seeds"]] == [
        (0, "11", True), (1, "10", False), (2, "10", False)]
    assert size["counts"] == {push.WHOLE: 3}, "the seeds column counts the seeds the time and memory columns read"


def test_with_no_push_every_seed_of_the_law_counts_once_the_furthest_on():
    chosen = push.counted(_sixteen_thousand() + [_job("q0", "12", 16384, 3, 0.0, None, status="queued")], now=NOW)
    assert sorted(row["seed"] for row in chosen) == [0, 1, 2, 3] and not any(row["kept"] for row in chosen)
    assert push.seed_windows(chosen)[16384]["seeds"] == 3, "a seed not run yet is in the seeds, not in the window"


def test_a_seed_s_memory_is_its_smallest_seed_to_its_largest_and_priced_above_as_its_time_is():
    windows = push.seed_windows(_ladder({1024: 0.1, 4096: 0.2, 16384: 1.6, 65536: 3.2}))
    ran = windows[65536]["memory"]
    assert (ran["low"], ran["high"], ran["seeds"], ran["priced"]) == (int(3.2 * GIB), int(3.2 * GIB * 1.1), 3, False)
    assert ran["typical"] == int(3.2 * GIB * 1.05) and ran["growth"] == [0.5, 0.5]
    priced = windows[262144]["memory"]
    assert priced["priced"] and priced["from"] == [1024, 65536] and priced["seeds"] == 0
    assert priced["growth"] == [push.MEMORY_LEAST, 1.5], "each step held between N and N squared, then its least and most"
    assert priced["low"] == pytest.approx(ran["low"] * 4 ** push.MEMORY_LEAST, rel=1e-6)
    assert priced["high"] == pytest.approx(ran["high"] * 4 ** 1.5, rel=1e-6)
    assert priced["low"] <= priced["typical"] <= priced["high"]
    far = windows[4194304]["memory"]
    assert far["high"] / far["low"] > priced["high"] / priced["low"], "the span widens with every size it is carried past"
    assert windows[262144]["priced"] and windows[262144]["from"] == priced["from"], "time and memory priced from the same sizes"


def test_a_size_that_ran_with_no_peak_recorded_says_none_and_is_not_priced_over():
    windows = push.seed_windows([_job("a", "10", 4096, 0, 30.0, int(0.2 * GIB)), _job("b", "10", 16384, 0, 90.0, None)])
    assert windows[16384]["memory"] is None and not windows[16384]["priced"]
    assert windows[65536]["memory"]["from"] == [4096, 4096], "priced from the sizes whose peaks were recorded"


def test_the_push_table_s_rows_are_their_windows_time_memory_and_seeds_alike():
    windows = push.seed_windows(_ladder({64: 0.05, 256: 0.06, 1024: 0.1, 4096: 0.2, 16384: 0.8}))
    priced = push.cost(None, "law", windows=windows)
    table = {row["n"]: row for row in priced["sizes"]}
    at = table[16384]
    assert at["run"] and at["seed"] == windows[16384] and at["seconds"] == windows[16384]["typical"]
    assert at["peak_bytes"] == windows[16384]["memory"]["high"] and at["typical_bytes"] == windows[16384]["memory"]["typical"]
    assert at["runs"] == 3 and at["core_hours_spent"] == round(windows[16384]["total"] / 3600.0, 2)
    above = table[262144]
    assert not above["run"] and above["seed"]["priced"] and above["hours"] == round(windows[262144]["typical"] / 3600.0, 2)
    assert above["core_hours"] == round(3 * windows[262144]["typical"] / 3600.0, 2)
    assert [row["n"] for row in priced["sizes"]] == list(push.RUNGS) and priced["read_to"] == 16384
    assert priced["memory_words"] == push.MEMORY_WORDS and priced["counted_words"] == push.COUNTED_WORDS


def test_a_base_rung_the_law_never_ran_is_a_row_with_nothing_priced():
    windows = push.seed_windows(_ladder({1024: 0.1, 4096: 0.2}))
    table = {row["n"]: row for row in push.cost(None, "law", windows=windows)["sizes"]}
    assert (table[64]["run"], table[64]["seconds"], table[64]["seed"]) == (False, None, None)
    assert table[1024]["run"] and table[16384]["seed"]["priced"]
