from __future__ import annotations

from http.server import ThreadingHTTPServer
import http.client
import threading
from pathlib import Path
from types import SimpleNamespace

import pytest

from graph_scale_dynamics.observability import incidents
from graph_scale_dynamics.services.api import main as api_main
from graph_scale_dynamics.services.api import revisions
from graph_scale_dynamics.services.web import main as web_main

TOKEN = "the-admin-token"


class _Repo:
    def __init__(self, _target=None):
        self.conn = SimpleNamespace(execute=lambda _sql, *_a: SimpleNamespace(fetchall=lambda: [], fetchone=lambda: None))

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        pass

    def close(self):
        pass

    def get_flag(self, _key, default=""):
        return default

    def campaign(self, _campaign_id):
        return None


def _ask(port: int, path: str, **headers):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
    conn.request("GET", path, headers={"Host": "127.0.0.1", "X-GSD-Admin-Token": TOKEN, **headers})
    response = conn.getresponse()
    body = response.read()
    conn.close()
    return response.status, response.getheader("ETag"), body


@pytest.fixture
def ports(monkeypatch, tmp_path: Path):
    incidents.clear()
    monkeypatch.setattr(api_main, "Repo", _Repo)
    said = {"reading": 1}
    monkeypatch.setattr(api_main.evidence_sources, "performance_payload", lambda _repo, campaign: dict(said, campaign=campaign))
    var = tmp_path / "var"
    (var / "log").mkdir(parents=True)
    api = ThreadingHTTPServer(("127.0.0.1", 0), api_main.build_handler(
        "unused", str(tmp_path / "blobs"), TOKEN, 0, snapshot_tmp=tmp_path / "tmp", calibration_root=var / "calibration",
        repository_root=tmp_path, internal_token="inside"))
    web = ThreadingHTTPServer(("127.0.0.1", 0), web_main.build_handler(
        api_host="127.0.0.1", api_port=api.server_address[1], bind_host="127.0.0.1", allowed_hosts=(), base_path="",
        report_root=None))
    for server in (api, web):
        threading.Thread(target=server.serve_forever, daemon=True).start()
    yield api.server_address[1], web.server_address[1], said
    for server in (api, web):
        server.shutdown()
        server.server_close()
    incidents.clear()


def test_the_tag_is_the_answer_s_own_and_only_a_read_that_was_answered_whole_carries_one():
    tag = revisions.tag_of(b'{"a":1}')
    assert tag == revisions.tag_of(b'{"a":1}') != revisions.tag_of(b'{"a":2}') and tag.startswith('"')
    assert revisions.answer("GET", 200, b'{"a":1}', None) == (200, b'{"a":1}', tag)
    assert revisions.answer("GET", 200, b'{"a":1}', tag) == (304, b"", tag)
    assert revisions.answer("GET", 200, b'{"a":1}', f'"other", W/{tag}') == (304, b"", tag)
    assert revisions.answer("GET", 200, b'{"a":2}', tag)[0] == 200
    assert revisions.answer("POST", 200, b'{"a":1}', tag) == (200, b'{"a":1}', None)
    assert revisions.answer("GET", 503, b'{"busy":1}', tag) == (503, b'{"busy":1}', None)


def test_a_page_asking_with_the_revision_it_saw_is_answered_unchanged_with_no_body_through_the_web(ports):
    api, web, said = ports
    for port in (api, web):
        said["reading"] = 1
        status, tag, body = _ask(port, "/api/performance/c1")
        assert status == 200 and tag and b'"reading": 1' in body.replace(b'":1', b'": 1'), (port, status, body[:200])
        again, same, nothing = _ask(port, "/api/performance/c1", **{"If-None-Match": tag})
        assert (again, same, nothing) == (304, tag, b""), (port, again, same, nothing)
        said["reading"] = 2
        moved, other, fresh = _ask(port, "/api/performance/c1", **{"If-None-Match": tag})
        assert moved == 200 and other != tag and b"2" in fresh, (port, moved, fresh[:200])
