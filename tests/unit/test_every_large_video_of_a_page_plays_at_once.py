from __future__ import annotations

import http.client
import json
import shutil
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import imageio_ffmpeg
import pytest

from graph_scale_dynamics.infrastructure import film_parts
from graph_scale_dynamics.operations import films
from graph_scale_dynamics.services.api import focus_route
from graph_scale_dynamics.services.web import main as web

ROOT = Path(__file__).resolve().parents[2]
MANY = 8
node = shutil.which("node")


class _Api(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        focus_route.film(self, None, {"law": ["a1"], "file": [self.path.rsplit("file=", 1)[1]]})

    def _send_file(self, path, content_type, code=200, *, download=None):
        body = Path(path).read_bytes()
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Content-Disposition", f'attachment; filename="{download}"')
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            self.close_connection = True
        return True

    def log_message(self, *args):
        pass


@pytest.fixture(scope="module")
def large(tmp_path_factory):
    path = tmp_path_factory.mktemp("video") / "large.mp4"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=108x136:rate=30:duration=40", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    "-b:v", "6M", "-minrate", "6M", "-maxrate", "6M", "-bufsize", "6M", "-x264-params", "nal-hrd=cbr", "-movflags", "+faststart", str(path)], check=True, timeout=120)
    assert path.stat().st_size > 20 << 20
    return path


@pytest.fixture
def port(monkeypatch, large):
    monkeypatch.setattr(films, "served_by_name", lambda _folder, _law, name: (large, "video/mp4", name))
    api = ThreadingHTTPServer(("127.0.0.1", 0), _Api)
    api.daemon_threads = True
    server = web.BoundedThreadingHTTPServer(("127.0.0.1", 0), web.build_handler(api_host="127.0.0.1", api_port=api.server_address[1], bind_host="127.0.0.1", allowed_hosts=(), base_path="", reports=None))
    for each in (api, server):
        threading.Thread(target=each.serve_forever, daemon=True).start()
    yield server.server_address[1]
    for each in (server, api):
        each.shutdown()
        each.server_close()


def _asked(port, **headers):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    conn.request("GET", "/api/focus/film?law=a1&file=one.mp4", headers={"Host": "127.0.0.1", **{key.replace("_", "-"): value for key, value in headers.items()}})
    return conn, conn.getresponse()


def test_a_player_that_reads_slowly_keeps_no_other_waiting(port, large):
    held = [_asked(port, Range="bytes=0-") for _ in range(MANY)]
    assert [response.status for _conn, response in held] == [206] * MANY, "none of them has read a byte yet, and every one is answered"
    for conn, _response in held:
        conn.close()


def test_the_parts_put_together_are_the_file_and_a_download_gets_it_whole(port, large):
    want, got = large.read_bytes(), b""
    while len(got) < len(want):
        conn, response = _asked(port, Range=f"bytes={len(got)}-")
        body = response.read()
        assert response.status == 206 and 0 < len(body) <= film_parts.PART_BYTES and response.getheader("Content-Range") == f"bytes {len(got)}-{len(got) + len(body) - 1}/{len(want)}"
        got += body
        conn.close()
    assert got == want
    conn, response = _asked(port)
    assert response.status == 200 and response.read() == want and response.getheader("Content-Disposition") == 'attachment; filename="one.mp4"'
    conn.close()


def test_what_a_browser_can_ask_for_beside_that(port, large):
    size, want = large.stat().st_size, large.read_bytes()
    for asked, begin, end in (("bytes=0-1", 0, 2), ("bytes=-500", size - 500, size), (f"bytes={size - 9}-{size + 50}", size - 9, size), ("bytes=100-99999999999", 100, 100 + film_parts.PART_BYTES)):
        conn, response = _asked(port, Range=asked)
        assert response.status == 206 and response.read() == want[begin:end] and response.getheader("Content-Range") == f"bytes {begin}-{end - 1}/{size}", asked
        tag = response.getheader("ETag")
        conn.close()
    conn, response = _asked(port, Range=f"bytes={size}-")
    assert response.status == 416 and response.getheader("Content-Range") == f"bytes */{size}" and response.read() == b""
    conn.close()
    assert [film_parts.part_of(asked, 10) for asked in (None, "", "bytes=-", "bytes=5-2", "lines=1-2", "bytes=0-1,4-5")] == [None] * 6, "what is no range of bytes gets the whole file"
    for given, status in ((tag, 206), ('"another"', 200)):
        conn, response = _asked(port, Range="bytes=0-1", If_Range=given)
        assert response.status == status, "a file that was made anew in between is sent whole, not as the rest of the old one"
        conn.close()


@pytest.mark.skipif(node is None, reason="node is not installed")
def test_in_a_browser_they_all_play(port):
    result = subprocess.run([node, str(ROOT / "tests" / "ui" / "large_videos_check.js"), str(port), str(MANY)], capture_output=True, text=True, timeout=200)
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    found = json.loads(result.stdout.strip().splitlines()[-1])
    assert result.returncode == 0 and found["refused"] == 0 and found["playing"] == MANY and found["looped"] == MANY, result.stdout[-2000:] + result.stderr[-2000:]
