from __future__ import annotations

import threading

import pytest

from graph_scale_dynamics.db import repo as repo_module
from graph_scale_dynamics.db.connection import STATEMENT_TIMEOUT_MS
from graph_scale_dynamics.services.api import campaign_manager as cm
from graph_scale_dynamics.services.api import main as api_main
from graph_scale_dynamics.services.api import readings_route
from tests.support import dashboard_servers as D


@pytest.fixture
def served(monkeypatch, tmp_path):
    found = D.serve(monkeypatch, tmp_path)
    yield found
    D.stop(found)


def _asking(port: int, path: str, answers: list, count: int) -> list[threading.Thread]:
    threads = [threading.Thread(target=lambda: answers.append(D.ask(port, path)[:2]), daemon=True)
               for _ in range(count)]
    for thread in threads:
        thread.start()
    return threads


def test_one_scan_of_the_study_however_many_pages_ask(served, monkeypatch):
    monkeypatch.setattr(cm, "_AGGREGATES", {})
    monkeypatch.setattr(repo_module, "Repo", D.Repo)
    gate, scans = threading.Event(), []

    def slow_scan(repo):
        scans.append(threading.current_thread().name)
        assert gate.wait(20)
        return {"generation": len(scans)}

    monkeypatch.setattr(cm, "_slow_scan", slow_scan)
    monkeypatch.setattr(cm, "overview", lambda repo, cache_root=None, *, slow, campaigns: {"slow": slow})
    answers: list = []
    threads = _asking(served.web, "/api/campaigns/overview", answers, 10)
    try:
        assert D.wait_for(lambda: len(answers) == 10, 15.0), answers
        assert scans == ["gsd-campaigns-overview"], f"{len(scans)} scans ran, or one ran inside a page's request"
        assert served.slots.in_use == 0, "the scan holds no viewer's slot while it runs"
        assert all(status == 503 and body.get("retryable") and "gathered once" in body["error"]
                   for status, body in answers), answers
    finally:
        gate.set()
        for thread in threads:
            thread.join(timeout=20)
    assert D.wait_for(lambda: D.ask(served.web, "/api/campaigns/overview")[0] == 200, 10.0)
    status, body, _ = D.ask(served.web, "/api/campaigns/overview")
    assert status == 200 and body["slow"] == {"generation": 1} and len(scans) == 1, (status, body, scans)
    assert body["aggregates"]["refreshing"] is False and body["aggregates"]["error"] is None


def test_a_scan_longer_than_any_page_waits_is_not_cut_at_the_page_s_deadline(served, monkeypatch):
    monkeypatch.setattr(cm, "_AGGREGATES", {})
    monkeypatch.setattr(repo_module, "Repo", D.Repo)
    seen: list = []

    def slow_scan(repo):
        seen.append(STATEMENT_TIMEOUT_MS.get())
        return {"generation": 1}

    monkeypatch.setattr(cm, "_slow_scan", slow_scan)
    monkeypatch.setattr(cm, "overview", lambda repo, cache_root=None, *, slow, campaigns: {"slow": slow})
    D.ask(served.web, "/api/campaigns/overview")
    assert D.wait_for(lambda: seen, 5.0)
    assert seen == [None], "the shared scan ran under one page's statement timeout"


def test_readers_waiting_for_a_shared_answer_hold_no_slot(served, monkeypatch):
    gate, computed = threading.Event(), []

    def structure(repo, campaign_id, law):
        computed.append(law)
        assert gate.wait(20)
        return {"law": law}

    monkeypatch.setattr(readings_route, "structure", structure)
    monkeypatch.setattr(api_main.evidence_sources, "schema_payload", lambda repo: {"tables": []})
    answers: list = []
    threads = _asking(served.web, "/structure-data/c1/law-a", answers, 4)
    try:
        assert D.wait_for(lambda: computed == ["law-a"], 10.0)
        assert D.wait_for(lambda: served.slots.snapshot()["waiting"] == 0, 2.0)
        assert served.slots.in_use == 1, "the three that wait for the answer hold no slot"
        status, _body, _ = D.ask(served.web, "/api/schema")
        assert status == 200, "the slots the waiters would have held are free for another page"
    finally:
        gate.set()
        for thread in threads:
            thread.join(timeout=20)
    assert sorted(answers) == [(200, {"law": "law-a"})] * 4 and computed == ["law-a"], (answers, computed)


def test_a_slow_reader_holds_no_slot(served, monkeypatch):
    rows = ["x" * 1000] * 20000
    monkeypatch.setattr(api_main.evidence_sources, "schema_payload", lambda repo: {"rows": rows})
    sock = D.send_only(served.api, "/api/schema")
    try:
        assert D.wait_for(lambda: served.slots.taken >= 1 and served.slots.in_use == 0, 10.0), (
            "the slot is still held while a reader that has not read the answer is being written to")
        head = sock.recv(64)
    finally:
        sock.close()
    assert head.startswith(b"HTTP/1.0 200")
    assert D.wait_for(lambda: served.slots.in_use == 0 and served.slots.snapshot()["waiting"] == 0, 5.0)
