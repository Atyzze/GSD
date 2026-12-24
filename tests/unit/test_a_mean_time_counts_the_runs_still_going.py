from __future__ import annotations

import pytest

from graph_scale_dynamics.operations import run_times as R


def test_a_run_longer_than_the_others_were_is_in_the_mean_before_it_ends():
    assert R.mean([10.0, 20.0]) == 15.0 and R.mean([], []) is None
    assert R.mean([10.0, 20.0], [600.0]) == 410.0, "one that has run for ten minutes, told to go on for ten more"
    assert R.mean([10.0, 20.0], [3.0] * 14 + [15.0]) == 15.0, "those no longer than the rest say nothing yet: sixteen workers at the start of a size do not stretch it"
    assert R.mean([], [30.0, 50.0]) == 80.0, "none has ended: as long again as they have gone"


def test_a_run_past_the_mean_is_told_as_long_again_and_never_nothing():
    assert R.left_of(10.0, 40.0) == 30.0 and R.left_of(40.0, 40.0) == 0.0 and R.left_of(5.0, None) is None
    assert R.left_of(12_945.0, 48.0) == 12_945.0


def test_a_check_does_not_end_before_its_longest_seed(monkeypatch):
    from datetime import datetime, timezone

    from graph_scale_dynamics.operations import eta
    now = datetime(2026, 12, 23, 19, 33, tzinfo=timezone.utc)
    monkeypatch.setattr(eta, "timed", lambda _repo, _home: {64: (60.0, 100)})
    monkeypatch.setattr(eta, "ended_laws", lambda _repo, _home: set())
    monkeypatch.setattr(eta, "workers_of", lambda _repo: 16)
    cells = {("a", 64): {"done": 23, "leased": 1}}
    monkeypatch.setattr(eta.run_times, "running", lambda _repo, **_asked: [])
    asked = dict(home="4", laws=["a"], sizes=[64], seeds=24, cells=cells, recorded={}, now=now)
    assert eta.read(None, **asked)["dex_ends_utc"] == "2026-12-23T19:33:03Z", "one seed of a minute over sixteen workers"
    monkeypatch.setattr(eta.run_times, "running", lambda _repo, **_asked: [{"n": 64, "seconds": 12_960.0}])
    found = eta.read(None, **asked)
    assert found["longest_left_seconds"] == 12_960.0 and found["dex_seconds"] == pytest.approx(12_960.0) and found["dex_ends_utc"] == "2026-12-23T23:09:00Z"
