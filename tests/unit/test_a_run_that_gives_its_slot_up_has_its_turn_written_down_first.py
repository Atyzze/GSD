from __future__ import annotations

import pytest

from graph_scale_dynamics.scheduling import longer_runs, pressed
from graph_scale_dynamics.services.worker import main as worker
from tests.unit.test_an_oom_after_a_pause_is_an_oom import _Repo, _run, host

__all__ = ["host"]


class _InOrder(_Repo):
    def __init__(self):
        super().__init__(paused=False)
        self.said = []

    def release_job(self, *args, **kwargs):
        self.said.append(("released", kwargs.get("defer_seconds")))
        return True

    def close_attempt(self, attempt_id, code, peak, wall, error, resource, error_class=None):
        super().close_attempt(attempt_id, code, peak, wall, error, resource, error_class)
        self.said.append(("closed", error, error_class))


@pytest.mark.parametrize("reason", [pressed.TURN_REASON, longer_runs.YIELD_REASON])
def test_another_worker_that_looks_the_moment_the_slot_is_free_sees_the_turn_it_had(host, monkeypatch, tmp_path, reason):
    monkeypatch.setattr(worker, "paused_reason", lambda repo, campaign: None)
    monkeypatch.setattr(worker, "mode_yield_reason", lambda repo, job: reason)
    repo = _InOrder()
    _run(monkeypatch, tmp_path, repo, 75, None)
    assert repo.said == [("closed", f"preempted: {reason}", "preempted_fleet_mode"), ("released", None)], (
        "who goes first is read from the attempts: with the slot free before this one is written, the next worker takes the same run again")
