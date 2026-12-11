from __future__ import annotations

from http.server import ThreadingHTTPServer
import http.client
import json
import socket
import threading
import time
from pathlib import Path
from types import SimpleNamespace

from graph_scale_dynamics.services.api import main as api_main
from graph_scale_dynamics.services.api import readings_route
from graph_scale_dynamics.services.web import main as web_main

TOKEN = "the-admin-token"
INTERNAL = "the-internal-token"


class Raw:
    def notifies(self, timeout=None, stop_after=None):
        time.sleep(min(0.2, float(timeout or 0)))
        return []


class Rows:
    def __init__(self, rows):
        self.rows = list(rows)

    def fetchall(self):
        return list(self.rows)

    def fetchone(self):
        return self.rows[0] if self.rows else None


class Conn:
    raw = Raw()

    def execute(self, sql, *_args):
        if "FROM campaigns" in str(sql):
            return Rows([{"campaign_id": "c1"}])
        return Rows([])

    def listen_for_work(self):
        return None


class Repo:
    opened = 0
    flags: dict = {}

    def __init__(self, target="folder-schema:fake"):
        Repo.opened += 1
        self.db_target = str(target)
        self.conn = Conn()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def close(self):
        return None

    def get_flag(self, key, default=""):
        return Repo.flags.get(key, default)

    def set_flag(self, key, value):
        Repo.flags[key] = value

    def campaign(self, campaign_id):
        return {"campaign_id": str(campaign_id), "status": "active", "spec": {}}

    def active_campaigns(self):
        return [{"campaign_id": "c1", "status": "active", "spec": {}}]

    def all_campaigns(self):
        return [{"campaign_id": "c1", "status": "active", "spec": {}}]

    def publish_runtime_imports(self, *_args, **_kwargs):
        return False


def serve(monkeypatch, tmp_path: Path, *, bounded: bool = True):
    Repo.opened, Repo.flags = 0, {}
    monkeypatch.setattr(api_main, "Repo", Repo)
    monkeypatch.setattr(readings_route, "Repo", Repo)
    handler = api_main.build_handler(
        "folder-schema:fake", str(tmp_path / "blobs"), TOKEN, 0, bind_host="127.0.0.1",
        snapshot_tmp=tmp_path / "tmp", calibration_root=tmp_path / "calibration", repository_root=tmp_path,
        internal_token=INTERNAL, report_root=tmp_path / "reports", report_campaign_id="c1")
    if bounded:
        api = api_main.BoundedThreadingHTTPServer(("127.0.0.1", 0), handler, max_request_threads=16)
    else:
        api = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    web_handler = web_main.build_handler(api_host="127.0.0.1", api_port=api.server_address[1], bind_host="127.0.0.1",
                                         allowed_hosts=(), base_path="", report_root=None)
    web = (web_main.BoundedThreadingHTTPServer if bounded else ThreadingHTTPServer)(("127.0.0.1", 0),
                                                                                            web_handler)
    for server in (api, web):
        threading.Thread(target=server.serve_forever, daemon=True).start()
    served = SimpleNamespace(api=api.server_address[1], web=web.server_address[1], handler=handler,
                             slots=handler.dashboard_capacity.dashboard, servers=(api, web))
    return served


def stop(served) -> None:
    for server in served.servers:
        server.shutdown()
        server.server_close()


def ask(port: int, path: str, method: str = "GET", body: dict | None = None, timeout: float = 30.0, **headers):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    sent = json.dumps(body).encode() if body is not None else None
    extra = {"Content-Type": "application/json"} if sent is not None else {}
    started = time.monotonic()
    try:
        conn.request(method, path, body=sent, headers={"Host": "127.0.0.1", **extra, **headers})
        response = conn.getresponse()
        raw = response.read()
    finally:
        conn.close()
    try:
        found = json.loads(raw or b"{}")
    except ValueError:
        found = raw.decode("utf-8", "replace")
    return response.status, found, time.monotonic() - started


def send_only(port: int, path: str) -> socket.socket:
    sock = socket.create_connection(("127.0.0.1", port), timeout=30)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4096)
    sock.sendall(f"GET {path} HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n".encode())
    return sock


def wait_for(predicate, seconds: float = 10.0, step: float = 0.02) -> bool:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(step)
    return bool(predicate())
