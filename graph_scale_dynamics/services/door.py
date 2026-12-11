from __future__ import annotations

import json
import threading
from http.server import ThreadingHTTPServer

from graph_scale_dynamics.services import dashboard_record

DOOR_WAIT_SECONDS = 0.5
RETRY_AFTER_SECONDS = 2
FULL = {"error": "the server is answering as many as it holds; ask again shortly", "retryable": True}


def refusal() -> bytes:
    body = json.dumps(FULL).encode()
    return (b"HTTP/1.1 503 Service Unavailable\r\nContent-Type: application/json; charset=utf-8\r\n"
            + f"Retry-After: {RETRY_AFTER_SECONDS}\r\nContent-Length: {len(body)}\r\n".encode()
            + b"Cache-Control: no-store\r\nConnection: close\r\n\r\n" + body)


class BoundedServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 128
    door_wait_seconds = DOOR_WAIT_SECONDS
    record_name = "dashboard"

    def __init__(self, server_address, handler_class, *args, max_request_threads: int = 64, **kwargs):
        if max_request_threads < 1:
            raise ValueError("max_request_threads must be positive")
        self.max_request_threads = int(max_request_threads)
        self._request_slots = threading.BoundedSemaphore(self.max_request_threads)
        self.refused_at_the_door = 0
        self.record = dashboard_record.Record(self.record_name)
        super().__init__(server_address, dashboard_record.timed(handler_class, self.record), *args, **kwargs)

    @property
    def busy(self) -> int:
        return self.max_request_threads - int(self._request_slots._value)

    def process_request(self, request, client_address):
        if not self._request_slots.acquire(timeout=self.door_wait_seconds):
            self.refused_at_the_door += 1
            try:
                request.settimeout(1.0)
                request.sendall(refusal())
            except OSError:
                pass
            finally:
                self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except BaseException:
            self._request_slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._request_slots.release()


    def start_record(self, extra=None) -> None:
        self.record.start(lambda: {"door": load(self), **(extra() if callable(extra) else {})})


def load(server) -> dict | None:
    if not isinstance(server, BoundedServer):
        return None
    return {"limit": server.max_request_threads, "busy": server.busy, "refused": server.refused_at_the_door}
