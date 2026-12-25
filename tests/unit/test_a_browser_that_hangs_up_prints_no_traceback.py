from __future__ import annotations

import http.client
import socket
import struct
import threading
import time

import pytest

from graph_scale_dynamics.services.web import main as web

PAGE = b"GET /assets/law_badge.js HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n"
HANGS_UP = {
    "before it asks": (b"", False),
    "between two requests": (PAGE, True),
    "inside the request line": (b"GET /asse", False),
    "inside the headers": (b"GET / HTTP/1.1\r\nHost: 127", False),
    "inside the body": (b"POST /api/x HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: 50\r\n\r\nabc", False),
}


@pytest.fixture
def served():
    server = web.BoundedThreadingHTTPServer(("127.0.0.1", 0), web.build_handler(
        api_host="127.0.0.1", api_port=9, bind_host="127.0.0.1", allowed_hosts=(), base_path="", reports=None))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()
    server.server_close()


def _until_busy_is(server, count: int) -> None:
    ends = time.monotonic() + 10
    while server.busy != count:
        assert time.monotonic() < ends, f"{server.busy} connections held, {count} expected"
        time.sleep(0.005)


def _reset(sock) -> None:
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
    sock.close()


def _status(server) -> int:
    conn = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=10)
    try:
        conn.request("GET", "/assets/law_badge.js", headers={"Host": "127.0.0.1"})
        response = conn.getresponse()
        response.read()
        return response.status
    finally:
        conn.close()


@pytest.mark.parametrize("moment", HANGS_UP)
def test_a_connection_reset_is_quiet_frees_its_slot_and_the_next_reader_is_answered(served, capfd, moment):
    sent, answered = HANGS_UP[moment]
    sock = socket.create_connection(served.server_address, timeout=10)
    _until_busy_is(served, 1)
    if sent:
        sock.sendall(sent)
    if answered:
        response = http.client.HTTPResponse(sock)
        response.begin()
        assert response.status == 200 and response.read()
    _reset(sock)
    _until_busy_is(served, 0)
    assert capfd.readouterr().err == ""
    assert _status(served) == 200


def test_a_fault_of_our_own_still_prints_its_traceback(served, capfd, monkeypatch):
    def broken(self):
        raise RuntimeError("a fault of our own")

    monkeypatch.setattr(served.RequestHandlerClass, "_dispatch", broken)
    with pytest.raises((http.client.HTTPException, OSError)):
        _status(served)
    _until_busy_is(served, 0)
    said = capfd.readouterr().err
    assert "Traceback" in said and "RuntimeError: a fault of our own" in said
