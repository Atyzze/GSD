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
