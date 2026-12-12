from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.operations import quiet_report as Q


class _Flags:
    def __init__(self, record: dict | None = None, statuses: dict[str, str] | None = None):
        self.flags = {Q.QUIET_REPORT_KEY: json.dumps(record)} if record else {}
        self.statuses = statuses or {}

    def get_flag(self, key, default=""):
        return self.flags.get(key, default)

    def set_flag(self, key, value):
        self.flags[key] = value

    def campaign(self, campaign_id):
        status = self.statuses.get(str(campaign_id))
        return {"campaign_id": str(campaign_id), "status": status} if status else None


@pytest.mark.parametrize("stage", Q.ACTIVE_STAGES)
def test_the_study_is_held_from_the_first_pause_to_the_bundle_written(stage):
    assert Q.holds_the_study(_Flags({"stage": stage}))


@pytest.mark.parametrize("record", [None, {"stage": Q.DONE}])
def test_the_study_runs_when_no_bundle_is_being_made(record):
    assert not Q.holds_the_study(_Flags(record))


def test_a_campaign_that_ended_while_paused_is_said_so_and_is_no_resume_failure(monkeypatch):
    from graph_scale_dynamics.operations import campaign_control as control
    record = {"contract": Q.QUIET_REPORT_CONTRACT, "stage": Q.RESUMING, "paused": ["1", "23", "24", "9"],
              "campaigns": ["1"], "reported": [], "error": None, "only": False}
    repo = _Flags(record, {"1": "active", "23": "completed", "24": "completed", "9": "active"})
    monkeypatch.setattr(control, "resume", lambda _repo, cid, reason="": {"ok": cid in ("1",)})
    monkeypatch.setattr(control, "set_reporting_focus", lambda *_a: None)
    found = Q.step(repo)
    assert found["resumed"] == ["1"] and found["ended_while_paused"] == ["23", "24"], (
        "study 192, 09:22: 23 and 24 ended in the zone search while paused and were said as not resumed")
    assert found["error"] == "could not resume 9", "a campaign still active and not resumed is still an error"


def test_the_controller_takes_no_step_of_the_focus_or_the_scouts_while_a_bundle_is_made(monkeypatch):
    from graph_scale_dynamics.operations import kept_runs
    from graph_scale_dynamics.operations import ticks as T
    from graph_scale_dynamics.services.controller import main as M
    called = []

    def mark(name, value=None):
        def act(*_a, **_k):
            called.append(name)
            return value
        return act

    monkeypatch.setattr(M.focus, "load", lambda _repo: {})
    monkeypatch.setattr(M.class_rest, "may_rest", lambda _held: set())
    monkeypatch.setattr(M.class_rest, "wake_owed", mark("wake", []))
    monkeypatch.setattr(M.auto_extend, "extend_if_all_finished", mark("extend"))
    monkeypatch.setattr(M.study_map, "step", mark("map"))
    monkeypatch.setattr(M.focus, "step", mark("focus"))
    monkeypatch.setattr(M.push_ladder, "tick", mark("push"))
    monkeypatch.setattr(M.paper_shadow, "tick", mark("paper"))
    monkeypatch.setattr(M.scouts, "tick", mark("scouts"))
    monkeypatch.setattr(kept_runs, "sweep", mark("kept"))
    from graph_scale_dynamics.operations import graph_keep
    monkeypatch.setattr(graph_keep, "mark", mark("graphs"))
    from graph_scale_dynamics.operations import central_work
    monkeypatch.setattr(central_work, "tick", mark("central"))
    monkeypatch.setattr(M, "dex_pass", mark("dex"))
    monkeypatch.setattr(T, "passed", lambda *_a: None)

    class _Log:
        def write(self, *_a, **_k):
            pass

    for stage, wanted in ((Q.DRAINING, {"push", "paper", "kept", "graphs", "dex"}),
                          (None, {"wake", "extend", "map", "focus", "push", "paper", "scouts", "kept", "graphs",
                                  "central", "dex"})):
        called.clear()
        monkeypatch.setattr(Q, "holds_the_study", lambda _repo, stage=stage: stage is not None)
        M.finish_pass(object(), _Log(), [])
        assert set(called) == wanted, (stage, sorted(called))
