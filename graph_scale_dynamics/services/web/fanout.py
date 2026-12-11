from __future__ import annotations

import http.client
import queue
import threading
import time

EVENTS_PATH = "/api/events"
FOLLOWERS = 200
QUEUE_FRAMES = 64
RETRY_SECONDS = 2.0
HELLO_WAIT_SECONDS = 5.0
QUIET_SECONDS = 20.0
LINGER_SECONDS = 30.0
UNREACHABLE = b'{"error":"the event stream is not reachable; the page polls instead","retryable":true}'
FULL = b'{"error":"the event stream has as many followers as it holds; the page polls instead","retryable":true}'
PING = b": ping\n\n"


def is_hello(frame: bytes) -> bool:
    return any(line.strip() == b"event: hello" for line in frame.splitlines())


class Fanout:
    def __init__(self, connect, headers: dict, *, most: int = FOLLOWERS, clock=time.monotonic):
        self.connect, self.headers, self.most, self.clock = connect, dict(headers), int(most), clock
        self._lock = threading.Lock()
        self._followers: set[queue.Queue] = set()
        self._hello: bytes | None = None
        self._ready = threading.Event()
        self._running = False
        self._alone_since: float | None = None
        self.refused = self.dropped = self.opened = self.frames = 0

    def snapshot(self) -> dict:
        with self._lock:
            return {"limit": self.most, "open": len(self._followers), "upstream": self._ready.is_set(),
                    "upstream_opened": self.opened, "refused": self.refused, "dropped_slow": self.dropped,
                    "frames": self.frames}

    def _join(self) -> queue.Queue | None:
        with self._lock:
            if len(self._followers) >= self.most:
                self.refused += 1
                return None
            mine: queue.Queue = queue.Queue(QUEUE_FRAMES)
            self._followers.add(mine)
            self._alone_since = None
            start, self._running = not self._running, True
        if start:
            threading.Thread(target=self._upstream, name="gsd-events-fanout", daemon=True).start()
        return mine

    def _leave(self, mine: queue.Queue) -> None:
        with self._lock:
            self._followers.discard(mine)
            if not self._followers:
                self._alone_since = self.clock()

    def _tell(self, frame: bytes) -> None:
        with self._lock:
            self.frames += 1
            followers = list(self._followers)
        for mine in followers:
            try:
                mine.put_nowait(frame)
            except queue.Full:
                with self._lock:
                    self.dropped += 1
                    self._followers.discard(mine)
                try:
                    mine.get_nowait()
                    mine.put_nowait(None)
                except (queue.Empty, queue.Full):
                    pass

    def _lingered(self) -> bool:
        with self._lock:
            done = (not self._followers and self._alone_since is not None
                    and self.clock() - self._alone_since >= LINGER_SECONDS)
            if done:
                self._running = False
            return done

    def _upstream(self) -> None:
        while not self._lingered():
            conn = self.connect()
            try:
                conn.request("GET", EVENTS_PATH, headers=self.headers)
                answer = conn.getresponse()
                if answer.status != 200:
                    answer.read()
                    raise OSError(f"the API answered {answer.status}")
                with self._lock:
                    self.opened += 1
                frame: list[bytes] = []
                while not self._lingered():
                    line = answer.fp.readline()
                    if not line:
                        break
                    frame.append(line)
                    if line not in (b"\n", b"\r\n"):
                        continue
                    whole, frame = b"".join(frame), []
                    if is_hello(whole):
                        self._hello = whole
                        self._ready.set()
                    self._tell(whole)
            except (OSError, http.client.HTTPException):
                pass
            finally:
                self._ready.clear()
                conn.close()
            if not self._lingered():
                time.sleep(RETRY_SECONDS)

    def follow(self, handler) -> bool:
        mine = self._join()
        if mine is None:
            handler._send(FULL, "application/json; charset=utf-8", 503)
            return False
        try:
            if not self._ready.wait(HELLO_WAIT_SECONDS) or self._hello is None:
                handler._send(UNREACHABLE, "application/json; charset=utf-8", 503)
                return False
            handler.send_response(200)
            handler.send_header("Content-Type", "text/event-stream; charset=utf-8")
            handler.send_header("Cache-Control", "no-store")
            handler.send_header("Connection", "close")
            handler.send_header("X-Accel-Buffering", "no")
            handler.end_headers()
            handler.close_connection = True
            handler.wfile.write(self._hello)
            handler.wfile.flush()
            while True:
                try:
                    frame = mine.get(timeout=QUIET_SECONDS)
                except queue.Empty:
                    frame = PING
                if frame is None:
                    return True
                if is_hello(frame):
                    continue
                handler.wfile.write(frame)
                handler.wfile.flush()
        except OSError:
            return False
        finally:
            self._leave(mine)
