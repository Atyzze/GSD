from __future__ import annotations

import socket
import time

from tests.support import dashboard_servers as D


def test_a_page_is_answered_while_a_room_of_browsers_holds_its_connections_open(monkeypatch, tmp_path):
    served = D.serve(monkeypatch, tmp_path)
    idle = []
    try:
        for _ in range(150):
            idle.append(socket.create_connection(("127.0.0.1", served.web), timeout=5))
        time.sleep(0.5)
        started = time.monotonic()
        status, body, _ = D.ask(served.web, "/api/access", timeout=5.0)
        assert status == 200, (status, body)
        assert time.monotonic() - started < 2.0, "a page waited behind connections that asked nothing"
    finally:
        for sock in idle:
            sock.close()
        D.stop(served)


def test_a_full_door_refuses_at_once_and_says_when_to_ask_again(monkeypatch, tmp_path):
    import http.client
    import json

    from graph_scale_dynamics.services import door
    from graph_scale_dynamics.services.web import main as web_main

    monkeypatch.setattr(web_main, "MAX_CONCURRENT_REQUESTS", 3)
    served = D.serve(monkeypatch, tmp_path)
    idle = []
    try:
        for _ in range(3):
            idle.append(socket.create_connection(("127.0.0.1", served.web), timeout=5))
        time.sleep(0.3)
        started = time.monotonic()
        conn = http.client.HTTPConnection("127.0.0.1", served.web, timeout=5)
        conn.request("GET", "/api/access", headers={"Host": "127.0.0.1"})
        answer = conn.getresponse()
        body = json.loads(answer.read())
        conn.close()
        assert answer.status == 503 and answer.getheader("Retry-After") == str(door.RETRY_AFTER_SECONDS)
        assert body == door.FULL and time.monotonic() - started < 2.0
        web = next(server for server in served.servers if server.server_address[1] == served.web)
        assert door.load(web) == {"limit": 3, "busy": 3, "refused": 1}
    finally:
        for sock in idle:
            sock.close()
        D.stop(served)


def test_a_large_answer_goes_compressed_to_a_browser_that_takes_it_and_keeps_its_revision(monkeypatch, tmp_path):
    import gzip
    import http.client
    import json

    from graph_scale_dynamics.services.api import main as api_main

    payload = {"tables": [{"name": f"table_{i}", "columns": ["campaign_id", "law", "n", "seed"]} for i in range(200)]}
    monkeypatch.setattr(api_main.evidence_sources, "schema_payload", lambda repo: payload)
    served = D.serve(monkeypatch, tmp_path)
    try:
        conn = http.client.HTTPConnection("127.0.0.1", served.web, timeout=10)
        conn.request("GET", "/api/schema", headers={"Host": "127.0.0.1", "Accept-Encoding": "gzip, br"})
        first = conn.getresponse()
        packed = first.read()
        assert first.status == 200 and first.getheader("Content-Encoding") == "gzip"
        assert json.loads(gzip.decompress(packed)) == payload and len(packed) < len(json.dumps(payload)) / 4
        tag = first.getheader("ETag")
        assert tag.startswith('W/"') and "Accept-Encoding" in first.getheader("Vary")
        conn.request("GET", "/api/schema", headers={"Host": "127.0.0.1", "Accept-Encoding": "gzip",
                                                    "If-None-Match": tag})
        again = conn.getresponse()
        assert again.status == 304 and again.read() == b""
        conn.request("GET", "/api/schema", headers={"Host": "127.0.0.1"})
        plain = conn.getresponse()
        assert plain.getheader("Content-Encoding") is None and json.loads(plain.read()) == payload
        conn.close()
    finally:
        D.stop(served)
