from __future__ import annotations

import time

import pytest

from graph_scale_dynamics.db.connection import STATEMENT_TIMEOUT_MS
from graph_scale_dynamics.services.api import dashboard_limit
from graph_scale_dynamics.services.api import main as api_main
from graph_scale_dynamics.services.web import main as web_main
from tests.support import dashboard_servers as D


@pytest.fixture
def served(monkeypatch, tmp_path):
    found = D.serve(monkeypatch, tmp_path)
    yield found
    D.stop(found)


def _proxy_seconds(route: str) -> float:
    found = next((seconds for prefix, seconds in web_main.SLOW_ROUTES if route.startswith(prefix)), 0.0)
    return max(1.5, found)


def test_the_time_given_shrinks_from_the_proxy_to_the_database(served, monkeypatch):
    seen: list[dict] = []
    real_wait = dashboard_limit.slot_wait

    def slot_wait(handler):
        left = dashboard_limit.remaining(handler)
        waited = real_wait(handler)
        seen.append({"left": left, "slot_wait": waited})
        return waited

    def payload(*_args, **_kwargs):
        seen[-1]["statement_ms"] = STATEMENT_TIMEOUT_MS.get()
        return {"lines": []}

    monkeypatch.setattr(dashboard_limit, "slot_wait", slot_wait)
    monkeypatch.setattr(api_main.evidence_sources, "performance_payload", payload)
    monkeypatch.setattr(api_main.evidence_sources, "schema_payload", payload)
    for route in ("/api/performance/c1", "/api/schema"):
        status, _body, _ = D.ask(served.web, route)
        assert status == 200, route
        given = _proxy_seconds(route)
        got = seen[-1]
        assert got["left"] is not None and given - 1.0 < got["left"] < given, (route, got)
        assert got["slot_wait"] <= min(dashboard_limit.SLOT_WAIT_SECONDS, got["left"] / 2.0), (route, got)
        assert got["statement_ms"] / 1000.0 < given, (route, got)
    status, _body, _ = D.ask(served.api, "/api/schema")
    assert status == 200 and seen[-1]["left"] is None
    assert seen[-1]["statement_ms"] == int(dashboard_limit.VIEWER_STATEMENT_SECONDS * 1000), (
        "asked without a deadline, a viewer's read still stops long before the fleet's 300 s")
    assert STATEMENT_TIMEOUT_MS.get() is None, "the request's limit does not leak out of it"


def test_work_whose_asker_has_left_is_not_started(served, monkeypatch):
    called: list[int] = []
    monkeypatch.setattr(api_main.evidence_sources, "schema_payload", lambda repo: called.append(1) or {})
    past = f"{time.time() - 1.0:.3f}"
    opened = D.Repo.opened
    for path in ("/api/schema", "/api/campaigns", "/api/structure/c1/law-z"):
        status, body, _ = D.ask(served.api, path, **{dashboard_limit.DEADLINE_HEADER: past})
        assert status == 503 and body == dashboard_limit.LATE, (path, status, body)
    assert called == [] and D.Repo.opened == opened, "a request no one waits for opened the database"
