from __future__ import annotations


def test_every_page_hears_the_one_stream_the_web_service_follows():
    import threading
    import time

    from graph_scale_dynamics.services.web import fanout

    opened, all_in = [], threading.Event()

    class Upstream:
        status = 200

        def __init__(self):
            lines = [b"retry: 5000\n", b"event: hello\n", b"data: {}\n", b"\n"]
            self.lines = lines + [b"event: work\n", b'data: {"runs": true}\n', b"\n"]
            self.fp = self

        def readline(self):
            if self.lines and self.lines[0].startswith(b"event: work"):
                all_in.wait(10)
            if self.lines:
                return self.lines.pop(0)
            time.sleep(0.2)
            return b""

        def read(self):
            return b""

    class Conn:
        def request(self, method, path, headers=None):
            assert (method, path) == ("GET", "/api/events")
            opened.append(path)

        def getresponse(self):
            return Upstream()

        def close(self):
            pass

    class Page:
        def __init__(self):
            self.wfile, self.sent, self.close_connection, self.status = self, {}, False, None
            self.written, self.heard = b"", threading.Event()

        def send_response(self, code):
            self.status = code

        def send_header(self, key, value):
            self.sent[key] = value

        def end_headers(self):
            pass

        def write(self, data):
            self.written += data
            if b"event: work" in self.written:
                self.heard.set()
                raise BrokenPipeError("the page closed")

        def flush(self):
            pass

    fan = fanout.Fanout(Conn, {"Host": "api"})
    pages = [Page() for _ in range(12)]
    for page in pages:
        threading.Thread(target=fan.follow, args=(page,), daemon=True).start()
    assert D_wait(lambda: fan.snapshot()["open"] == len(pages))
    all_in.set()
    assert all(page.heard.wait(10) for page in pages), [page.written for page in pages]
    assert all(page.status == 200 and page.sent["Content-Type"].startswith("text/event-stream") for page in pages)
    assert all(page.written.count(b"event: hello") == 1 for page in pages), "one hello to each page, from the stream"
    assert opened == ["/api/events"], f"{len(opened)} streams opened upstream for {len(pages)} pages"
    assert D_wait(lambda: fan.snapshot()["open"] == 0), "a page that closed is let go"


def D_wait(predicate, seconds=10.0):
    import time
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.02)
    return predicate()
