from __future__ import annotations

import pytest

from graph_scale_dynamics.operations import study_export
from graph_scale_dynamics.services.api import dashboard_limit
from tests.support import dashboard_servers as D


@pytest.fixture
def served(monkeypatch, tmp_path):
    monkeypatch.setattr(study_export, "request", lambda repo, action="start", **kw: ({"accepted": True}, 202))
    found = D.serve(monkeypatch, tmp_path)
    yield found
    D.stop(found)


def test_the_export_and_pause_buttons_answer_while_viewers_hold_every_slot(served):
    taken = [served.slots.acquire(timeout=1.0, route="a viewer's long read") for _ in range(served.slots.limit)]
    try:
        assert all(taken) and served.slots.in_use == served.slots.limit
        status, body, _ = D.ask(served.web, "/api/schema")
        assert status == 503 and body == dashboard_limit.BUSY, "every viewer's slot is held"
        for path, sent in (("/api/study-bundles/export", {"action": "start"}),
                           ("/api/pause", {"paused": True}), ("/api/pause", {"paused": False})):
            status, body, seconds = D.ask(served.web, path, "POST", sent, **{"X-GSD-Admin-Token": D.TOKEN})
            assert status in (200, 202) and seconds < 2.0, (path, status, body, seconds)
    finally:
        for got in taken:
            if got:
                served.slots.release()
