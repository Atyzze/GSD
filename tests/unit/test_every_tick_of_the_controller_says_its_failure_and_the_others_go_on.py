from __future__ import annotations

import json

from graph_scale_dynamics.operations import films, lifecycle_recovery, own_films, ticks
from graph_scale_dynamics.services.controller import main as controller


class Repo:
    def __init__(self):
        self.flags: dict[str, str] = {}
        self.conn = self

    def get_flag(self, key, default=""):
        return self.flags.get(key, default)

    def set_flag(self, key, value):
        self.flags[key] = value

    def rollback_if_open(self):
        self.rolled = True


class Log:
    def __init__(self):
        self.said: list[tuple[str, dict]] = []

    def write(self, event, **fields):
        self.said.append((event, fields))


def _broken():
    from graph_scale_dynamics.operations import register
    return register.verdict_of({"agree": "not a count"}, None)


def test_a_tick_that_fails_is_noted_with_where_and_cleared_when_it_passes():
    repo, log = Repo(), Log()
    assert ticks.run(repo, log, ticks.PUSH, _broken, event="push_ladder_failed", errors=(ValueError,)) is None
    assert ticks.run(repo, log, ticks.PUSH, _broken, event="push_ladder_failed", errors=(ValueError,)) is None
    now = ticks.failing(repo)
    assert list(now) == [ticks.PUSH] and now[ticks.PUSH]["times"] == 2 and "ValueError" in now[ticks.PUSH]["error"]
    assert now[ticks.PUSH]["where"].startswith("operations/register.py, counter_agreement, line "), (
        "the place named is the last line of the tree the error went through, not the tick's own")
    assert [event for event, _ in log.said] == ["push_ladder_failed", "push_ladder_failed"]
    assert log.said[-1][1]["times"] == 2
    alerts = lifecycle_recovery.ticks_failing_alerts(ticks.failing(repo))
    assert len(alerts) == 1 and alerts[0]["code"] == lifecycle_recovery.TICK_FAILING and alerts[0]["severity"] == "error"
    assert "the push's ladder has failed 2 times" in alerts[0]["headline"]
    assert ticks.run(repo, log, ticks.PUSH, lambda: {"queued": 0}, event="push_ladder_failed") == {"queued": 0}
    assert ticks.failing(repo) == {} and repo.flags[ticks.FLAG] == "", "a tick that passes is no longer failing"
    kept = ticks.ever(repo)
    assert kept["times"] == 2 and kept["ticks"] == {ticks.PUSH: 2} and kept["tick"] == ticks.PUSH, (
        "what failed is kept for the bundle after it passes")
    assert lifecycle_recovery.ticks_failing_alerts(ticks.failing(repo)) == []
    assert ticks.for_the_bundle(repo)["ever"]["times"] == 2


def test_an_error_a_tick_does_not_own_still_passes_through():
    repo, log = Repo(), Log()
    try:
        ticks.run(repo, log, ticks.SCOUTS, lambda: 1 / 0, event="scouts_failed", errors=(KeyError,))
    except ZeroDivisionError:
        pass
    else:
        raise AssertionError("an error the tick does not name is not swallowed")
    assert ticks.failing(repo) == {}


def test_the_controller_s_pass_notes_each_failing_tick_and_runs_the_rest(monkeypatch, tmp_path):
    repo, log = Repo(), Log()
    ran = []
    monkeypatch.setattr(controller, "is_engine_campaign", lambda _spec: False)
    monkeypatch.setattr(controller.study_map, "step", lambda _repo: None)
    monkeypatch.setattr(controller.focus, "step", lambda _repo: ran.append("focus") or None)
    monkeypatch.setattr(controller.push_ladder, "tick", lambda _repo: ran.append("push") or _broken())
    monkeypatch.setattr(controller.told_ahead, "tick", lambda _repo: ran.append("paper") or None)
    monkeypatch.setattr(controller.scouts, "tick", lambda _repo: ran.append("scouts") or None)
    monkeypatch.setattr(films, "due", lambda _repo: [])
    monkeypatch.setattr(own_films, "tick", lambda _repo, _blobs: None)
    monkeypatch.setattr(controller, "_dex_pass", lambda *_a: ran.append("dex") or (_ for _ in ()).throw(
        ValueError("the dex is not readable")))
    controller.finish_pass(repo, log, [], root=tmp_path, blobs=None)
    assert ran == ["focus", "push", "paper", "scouts", "dex"], "every tick runs though two of them fail"
    now = ticks.failing(repo)
    assert sorted(now) == sorted([ticks.PUSH, ticks.DEX])
    assert "ValueError: the dex is not readable" == now[ticks.DEX]["error"]
    assert json.loads(repo.flags[ticks.EVER_FLAG])["times"] == 2
    assert {event for event, _ in log.said} >= {"push_ladder_failed", "dex_failed"}
