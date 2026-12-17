from __future__ import annotations

import http.client
import time
from http.server import BaseHTTPRequestHandler

from graph_scale_dynamics.services import dashboard_record as R
from graph_scale_dynamics.services import door
from tests.support import dashboard_servers as D


def test_a_route_is_named_without_its_ids():
    assert R.route_of("/api/overview/study") == "/api/overview/study"
    assert R.route_of("/api/overview/12?x=1") == "/api/overview/*"
    assert R.route_of("/api/candidate/62275f96ffa93d8b") == "/api/candidate/*"
    assert R.route_of("/api/laws/C9%20ffff~ffffffff~ffff") == "/api/laws/*"
    assert R.route_of("/assets/app.js") == "/assets/app.js"


def test_a_minute_is_one_row_of_routes_cpu_and_memory():
    record = R.Record("api", minute=60.0)
    began = record._began
    for seconds in (0.01, 0.02, 0.03):
        record.answered("/api/overview/study", 200, seconds)
    record.answered("/api/overview/7", 503, 0.5)
    record.answered("/api/events", 200, 300.0)
    assert record.roll(began + 59.0) is None, "a row is a whole minute"
    row = record.roll(began + 60.0)
    assert row["process"] == "api" and row["contract"] == R.CONTRACT and row["cpu_cores"] is not None
    assert row["routes"]["/api/overview/study"] == {"n": 3, "4xx": 0, "5xx": 0, "p50_ms": 20.0, "p99_ms": 30.0,
                                                   "max_ms": 30.0}
    assert row["routes"]["/api/overview/*"]["5xx"] == 1
    assert row["routes"]["/api/events"] == {"n": 1, "4xx": 0, "5xx": 0, "p50_ms": None, "p99_ms": None,
                                            "max_ms": None}, "a stream is counted, its time not kept"
    summary = R.summarize([row])
    assert summary["answered"] == 5 and summary["server_errors"] == 1
    assert summary["slowest"][0]["route"] == "/api/overview/*", "the stream is never the slowest"


def test_the_rows_a_process_has_not_sent_are_its_newest():
    record = R.Record("web", minute=1.0)
    for _ in range(3):
        record.roll(record._began + 1.0)
    rows, rolled = record.since(0)
    assert len(rows) == 3 and rolled == 3
    assert record.since(rolled) == ([], 3)
    record.roll(record._began + 1.0)
    assert len(record.since(rolled)[0]) == 1


def test_the_door_times_every_request_it_answers():
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_GET(self):
            body = b"ok" if self.path.startswith("/a") else b"no"
            self.send_response(200 if self.path.startswith("/a") else 404)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = door.BoundedServer(("127.0.0.1", 0), Handler, max_request_threads=4)
    import threading
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        conn = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=10)
        for path in ("/a/1", "/a/2", "/b"):
            conn.request("GET", path)
            conn.getresponse().read()
        time.sleep(0.6)
        conn.close()
        assert D.wait_for(lambda: sum(n[0] for n in server.record._said.values()) == 3)
        row = server.record.roll(server.record._began + 60.0)
    finally:
        server.shutdown()
        server.server_close()
    assert row["routes"]["/a/*"]["n"] == 2 and row["routes"]["/a/*"]["p99_ms"] is not None
    assert row["routes"]["/b"]["4xx"] == 1
    assert row["routes"]["/a/*"]["max_ms"] < 500.0, "the idle wait of a kept-alive connection is not counted"


def test_the_web_s_rows_reach_the_api_and_the_bundle_s_answer(monkeypatch, tmp_path):
    from graph_scale_dynamics.services.web import main as web_main
    served = D.serve(monkeypatch, tmp_path)
    try:
        record = R.Record("web", minute=1.0)
        record.answered("/api/overview/study", 200, 0.04)
        record.roll(record._began + 1.0)
        beat = web_main.RuntimeImportHeartbeat("127.0.0.1", served.api, None, record=record)
        beat._token = D.INTERNAL
        assert beat.publish_once(), "the web's import set and its new rows are handed over"
        assert not beat.publish_once(), "nothing new, nothing sent"
        status, found, _ = D.ask(served.api, "/api/capacity?rows=1", **{"X-GSD-Admin-Token": D.TOKEN})
        assert status == 200
        rows = found["record_rows"]["rows"]
        assert [row["process"] for row in rows] == ["web"] and rows[0]["routes"]["/api/overview/study"]["n"] == 1
        assert found["record"]["processes"]["web"]["answered"] == 1
        status, plain, _ = D.ask(served.api, "/api/capacity", **{"X-GSD-Admin-Token": D.TOKEN})
        assert "record_rows" not in plain and "record" in plain
        status, through_web, _ = D.ask(served.web, "/api/capacity", **{"X-GSD-Admin-Token": D.TOKEN})
        assert status == 200 and through_web["web"]["record"]["contract"] == R.CONTRACT
    finally:
        D.stop(served)


def test_the_record_is_kept_in_the_folder_s_log_and_read_back_whole(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "MOST_FILE_BYTES", 4096)
    record = R.Record("api", minute=1.0)
    record.keep_in(R.file_of(tmp_path))
    record.answered("/api/overview/study", 200, 0.01)
    record.roll(record._began + 1.0)
    record.keep("web", [{"process": "web", "routes": {}, "rss_mb": 50.0}])
    rows = R.read_rows(tmp_path / "log" / R.FILE)
    assert [row["process"] for row in rows] == ["api", "web"]
    path = R.file_of(tmp_path)
    cut, last = False, path.stat().st_size
    for _ in range(2000):
        record.roll(record._began + 1.0)
        size = path.stat().st_size
        cut, last = cut or size < last, size
        if cut:
            break
    assert cut, "1087: rolled until the file passed its size and was cut back, whatever a row's length"
    kept = R.read_rows(R.file_of(tmp_path))
    assert R.file_of(tmp_path).stat().st_size <= 4096 and kept and all(row["process"] == "api" for row in kept), (
        "past its size the file keeps its newest half, whole rows only")
