from __future__ import annotations

import pytest

from graph_scale_dynamics.services.api import dashboard_limit
from tests.support import dashboard_servers as D


@pytest.fixture
def served(monkeypatch, tmp_path):
    found = D.serve(monkeypatch, tmp_path)
    yield found
    D.stop(found)


def test_the_capacity_page_reports_what_is_held_and_what_was_refused(served):
    held = [served.slots.acquire(timeout=1.0, route="a test's long read") for _ in range(served.slots.limit)]
    try:
        status, body, _ = D.ask(served.web, "/api/schema")
        assert status == 503 and body == dashboard_limit.BUSY
        status, body, _ = D.ask(served.web, "/api/capacity")
    finally:
        for got in held:
            if got:
                served.slots.release()
    assert status == 200 and body["contract"] == "gsd-capacity-1", body
    viewers = body["slots"]["dashboard"]
    assert viewers["limit"] == served.slots.limit and viewers["in_use"] == served.slots.limit, viewers
    assert {holder["route"] for holder in viewers["holders"]} == {"a test's long read"}
    assert viewers["refused"] >= 1 and viewers["oldest_seconds"] is not None
    assert body["slots"]["control"]["in_use"] == 0 and body["slots"]["control"]["limit"] >= 1
    assert body["request_threads"]["limit"] == 16 and 1 <= body["request_threads"]["busy"] <= 16
    assert body["event_streams"]["limit"] == 8 and body["event_streams"]["open"] == 0
    assert body["web"]["connections"]["limit"] == 512 and body["web"]["connections"]["busy"] >= 1
    assert body["web"]["connections"]["refused"] == 0 and body["web"]["event_followers"]["open"] == 0
    status, after, _ = D.ask(served.web, "/api/capacity")
    assert status == 200 and after["slots"]["dashboard"]["in_use"] == 0 and after["slots"]["dashboard"]["holders"] == []
