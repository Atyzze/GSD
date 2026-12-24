from __future__ import annotations

import json

from graph_scale_dynamics.operations import helper_program, study_export
from graph_scale_dynamics.services.api import study_route
from tests.support import dashboard_servers as D


class _Flags:
    def __init__(self):
        self.flags = {}

    def get_flag(self, key, default=""):
        return self.flags.get(key, default)

    def set_flag(self, key, value):
        self.flags[key] = value


def test_one_export_at_a_time_and_a_stop_ends_its_program(monkeypatch, tmp_path):
    repo, started, stopped = _Flags(), [], []
    monkeypatch.setattr(helper_program, "start", lambda module, arguments, root, *, log: started.append((module, arguments, log)) or helper_program.mark())
    monkeypatch.setattr(helper_program, "stop", lambda module, found, **_k: stopped.append(found["pid"]) or True)
    assert study_export.state(repo)["state"] == "none"
    assert study_export.request(repo, "cancel", db="x", root=tmp_path)[1] == 409
    said, code = study_export.request(repo, "start", db="x", root=tmp_path)
    assert code == 202 and said["state"] == "making" and started == [(study_export.MODULE, ["--db", "x", "--root", tmp_path], study_export.LOG)]
    assert study_export.request(repo, "start", db="x", root=tmp_path)[1] == 409 and len(started) == 1
    assert study_export.request(repo, "cancel", db="x", root=tmp_path) == (study_export.state(repo), 200)
    assert stopped and study_export.state(repo)["state"] == "stopped"
    assert study_export.request(repo, "again", db="x", root=tmp_path)[1] == 400


def test_a_program_that_died_is_said_failed_and_a_new_export_may_start(monkeypatch, tmp_path):
    repo = _Flags()
    gone = dict(helper_program.mark(), pid=2 ** 22 + 5)
    repo.set_flag(study_export.FLAG, json.dumps({"state": "making", "started": 1.0, "by": gone}))
    assert (study_export.state(repo)["state"], study_export.state(repo)["why"]) == ("failed", study_export.LOST)
    monkeypatch.setattr(helper_program, "start", lambda *a, **k: helper_program.mark())
    assert study_export.request(repo, "start", db="x", root=tmp_path)[1] == 202


def test_the_page_reads_the_study_through_the_web_and_a_viewer_can_start_nothing(monkeypatch, tmp_path):
    monkeypatch.setattr(study_route, "read", lambda db_path, key: {"state": "none"} if key == study_route.EXPORT else {"hours": 12.5})
    asked = []
    monkeypatch.setattr(study_export, "request", lambda repo, action, **kw: asked.append(action) or ({"state": "making"}, 202))
    found = D.serve(monkeypatch, tmp_path)
    try:
        status, body, _ = D.ask(found.web, "/api/study-bundles")
        assert status == 200 and body["operations"] == {"hours": 12.5} and body["export"]["state"] == "none" and body["bundles"] == []
        assert D.ask(found.web, "/api/study-bundles/export", "POST", {"action": "start"})[0] == 403 and asked == []
        status, body, _ = D.ask(found.web, "/api/study-bundles/export", "POST", {"action": "start"}, **{"X-GSD-Admin-Token": D.TOKEN})
        assert status == 202 and asked == ["start"]
        assert D.ask(found.web, "/api/study-bundles")[1]["export"]["state"] == "making", "the page's next read says it at once"
    finally:
        D.stop(found)


def test_the_folder_keeps_its_log_by_itself_while_runs_end(monkeypatch, tmp_path):
    from graph_scale_dynamics.db import connection
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.reporting import study_bundle
    repo, started, logs, ended = _Flags(), [], [], []
    repo.db_target = "x"
    monkeypatch.setattr(connection, "service_database_reference", lambda target: target)
    monkeypatch.setattr(helper_program, "start", lambda module, arguments, root, *, log: started.append(arguments) or helper_program.mark())
    monkeypatch.setattr(study_bundle, "listed", lambda base: list(logs))
    monkeypatch.setattr(study_export, "a_run_ended_since", lambda _repo, utc: any(utc is None or one > utc for one in ended))
    monkeypatch.setattr(focus, "load", lambda _repo: {"study": "201"})
    clock = [study_export.datetime.fromisoformat("2026-12-24T10:00:00+00:00").timestamp()]

    def later(seconds):
        clock[0] += seconds
        return study_export.keep(repo, tmp_path, now=clock[0])
    assert later(0) is None, "nothing has run yet"
    ended.append("2026-12-24T10:00:30Z")
    assert later(30) is None, "looked at once a minute"
    assert later(60) is not None and started[-1][-1] == study_export.BY_ITSELF
    assert later(120) is None, "one at a time"
    repo.set_flag(study_export.FLAG, json.dumps({"state": "made", "at": clock[0]}))
    logs.append({"filename": "log_201_a.zip", "built_utc": "2026-12-24T10:03:00Z", "seconds": 400.0})
    ended.append("2026-12-24T10:20:00Z")
    assert later(3700) is None, "it took 400 s, so the next waits for twenty times that"
    assert later(4400) is not None and len(started) == 2
    repo.set_flag(study_export.FLAG, json.dumps({"state": "stopped", "at": clock[0], "why": study_export.STOPPED}))
    assert later(3500) is None, "one stopped by hand is not begun again at once"
    logs.insert(0, {"filename": "log_201_b.zip", "built_utc": "2026-12-24T12:20:00Z", "seconds": 4.0})
    assert later(90000) is None, "no run has ended since the last"


def test_the_time_left_of_a_log_is_told_from_the_last_one_and_from_how_this_one_goes():
    steps = [{"step": "campaigns", "seconds": 1.0}, {"step": "focus", "seconds": 4.0}, {"step": "tables", "seconds": 5.0}, {"step": "archive", "seconds": 2.0}]
    last = [{"filename": "log_2.zip", "seconds": 12.0, "steps": steps}, {"filename": "log_1.zip", "seconds": 90.0, "steps": []}]
    assert study_export.timed({"state": "none"}, []) == {"state": "none"}, "no log yet: nothing is told"
    assert study_export.timed({"state": "made", "took": 12.0}, last)["last_seconds"] == 12.0
    began = {"state": "making", "started": 100.0}
    assert study_export.timed(began, last, clock=lambda: 100.0)["left_seconds"] == 12.0
    half = dict(began, step={"step": "tables", "at": 105.0, "done": steps[:2]})
    assert study_export.timed(half, last, clock=lambda: 107.0)["left_seconds"] == 5.0, "three seconds of this step and the two of the last"
    slow = dict(began, step={"step": "tables", "at": 110.0, "done": [{"step": "campaigns", "seconds": 2.0}, {"step": "focus", "seconds": 8.0}]})
    assert study_export.timed(slow, last, clock=lambda: 110.0)["left_seconds"] == 14.0, "it goes at half the pace of the last"
    assert study_export.timed(slow, last, clock=lambda: 900.0)["left_seconds"] == 4.0, "never less than what is still to come"
