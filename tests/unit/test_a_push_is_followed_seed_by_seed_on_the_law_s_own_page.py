from __future__ import annotations

from datetime import datetime, timezone

from graph_scale_dynamics.operations import push

NOW = datetime(2026, 12, 2, 10, 0, 0, tzinfo=timezone.utc)


def _job(n: int, seed: int, status: str, *, tried: int = 0, spent: float = 0.0, started: str | None = None,
         campaign: str = "11", error: str | None = None) -> dict:
    return {"campaign_id": campaign, "n": n, "seed": seed, "status": status, "error": error, "tried": tried,
            "spent": spent, "started": started}


def test_a_seed_is_whole_running_taking_up_its_state_stored_waiting_or_failed():
    assert push.state_of("done", 1, None) == push.WHOLE
    assert push.state_of("leased", 0, 4.0) == push.RUNNING, "a first run is running from its first second"
    assert push.state_of("leased", 2, 4.0) == push.UNFREEZING, "a run that goes on from a saved state takes it up first"
    assert push.state_of("leased", 2, 40.0) == push.RUNNING
    assert push.state_of("queued", 1, None) == push.STORED and push.state_of("queued", 0, None) == push.WAITING
    assert push.state_of("failed", 1, None) == push.FAILED and push.state_of("lost", 0, None) == push.FAILED
    assert set(push.RUN_WORDS) == set(push.RUN_STATES)


def test_each_size_says_every_seed_s_state_its_time_so_far_its_spread_and_what_is_left():
    rows = [_job(16384, 0, "done", tried=1, spent=300.0), _job(16384, 1, "done", tried=1, spent=360.0),
            _job(16384, 2, "done", tried=2, spent=420.0),
            _job(65536, 0, "leased", started="2026-12-02T09:50:00Z"),
            _job(65536, 1, "leased", tried=1, spent=500.0, started="2026-12-02T09:59:55Z"),
            _job(65536, 2, "queued", tried=1, spent=700.0),
            _job(262144, 0, "queued"), _job(262144, 1, "failed", tried=1, spent=12.0, error="out of memory"),
            _job(262144, 2, "queued")]
    found = push.runs(rows, {65536: 1500.0, 262144: 9000.0}, now=NOW)
    assert found["contract"] == push.RUNS_CONTRACT and found["live"] and [size["n"] for size in found["sizes"]] == [16384, 65536, 262144]
    first, second, third = found["sizes"]
    assert first["whole"] and first["counts"] == {push.WHOLE: 3} and first["left_seconds"] is None
    assert (first["low_seconds"], first["typical_seconds"], first["high_seconds"]) == (300.0, 360.0, 420.0)
    assert first["typical_from"] == "its own seeds at this size"
    assert [seed["state"] for seed in second["seeds"]] == [push.RUNNING, push.UNFREEZING, push.STORED]
    assert [seed["seconds"] for seed in second["seeds"]] == [600.0, 505.0, 700.0], (
        "a running seed's time is what it spent before plus this run; a stored one's is what it spent")
    assert [seed["before"] for seed in second["seeds"]] == [None, 500.0, 700.0]
    assert [seed["left_seconds"] for seed in second["seeds"]] == [900.0, 995.0, 800.0] and second["left_seconds"] == 995.0
    assert second["typical_from"] == "priced from the sizes below" and not second["whole"]
    assert third["counts"] == {push.FAILED: 1, push.WAITING: 2} and third["seeds"][1]["error"] == "out of memory"
    assert third["left_seconds"] == 9000.0 and third["seeds"][1].get("left_seconds") is None


def test_a_seed_run_in_two_campaigns_shows_its_furthest_state_and_a_law_all_whole_is_not_live():
    rows = [_job(4096, 0, "queued", campaign="12"), _job(4096, 0, "done", tried=1, spent=25.0, campaign="8"),
            _job(4096, 1, "done", tried=1, spent=30.0, campaign="8")]
    found = push.runs(rows, {}, now=NOW)
    assert [(seed["seed"], seed["state"], seed["campaign"]) for seed in found["sizes"][0]["seeds"]] == [
        (0, push.WHOLE, "8"), (1, push.WHOLE, "8")]
    assert found["live"] is False and found["sizes"][0]["whole"]
    assert push.runs([], {}, now=NOW) == {"contract": push.RUNS_CONTRACT, "sizes": [], "live": False, "words": dict(push.RUN_WORDS),
                                          "climbing": [], "push_campaign": None}
    unpriced = push.runs([_job(1048576, 0, "queued")], {}, now=NOW)["sizes"][0]
    assert unpriced["typical_seconds"] is None and unpriced["left_seconds"] is None and unpriced["typical_from"] is None


def test_a_seed_that_ended_and_runs_on_shows_its_run_beside_its_reading():
    rows = [dict(_job(16384, seed, "done", tried=1, spent=900.0), job_id=f"first{seed}") for seed in (0, 1, 2)]
    rows += [dict(_job(16384, 0, "leased", tried=1, spent=100.0, started="2026-12-02T09:55:00Z"), job_id="on0"),
             dict(_job(16384, 1, "queued"), job_id="on1"), dict(_job(16384, 2, "leased", started="2026-12-02T09:50:00Z", campaign="12"), job_id="x2")]
    found = push.runs(rows, {}, now=NOW)
    size = found["sizes"][0]
    assert size["counts"] == {push.WHOLE: 3} and size["whole"] and found["live"], "the three readings stand while a seed runs on"
    assert [(one["seed"], one["state"], one["seconds"], one["again"]) for one in size["again"]] == [(0, push.RUNNING, 400.0, True), (1, push.WAITING, 0.0, True)]
    assert "again" not in push.runs(rows[:3], {}, now=NOW)["sizes"][0] and not push.runs(rows[:3], {}, now=NOW)["live"]
