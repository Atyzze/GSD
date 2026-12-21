from __future__ import annotations

import hashlib
import http.client
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from graph_scale_dynamics.operations.report_home import root_for
from graph_scale_dynamics.research import film as F
from graph_scale_dynamics.services.web import main as web

LAW = "334ee9a54f99bd5f360c3da8dd0103cad67305aa066ddac825afe868c98ecdca"
NAME = F.file_name(LAW, 256, "square", 15)
SMALL, LARGE = b"\x00\x00\x00\x18ftypisom" + b"x" * 4000, b"\x00\x00\x00\x18ftypisom" + b"y" * (6 << 20)


class _Api(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        body = LARGE if "large" in self.path else SMALL
        self.send_response(200)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Content-Disposition", f'attachment; filename="{NAME}"')
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


@pytest.fixture
def port(tmp_path):
    api = ThreadingHTTPServer(("127.0.0.1", 0), _Api)
    api.daemon_threads = True
    report_root = root_for(tmp_path / "reports", "1")
    (report_root / "reports").mkdir(parents=True)
    server = web.BoundedThreadingHTTPServer(("127.0.0.1", 0), web.build_handler(
        api_host="127.0.0.1", api_port=api.server_address[1], bind_host="127.0.0.1", allowed_hosts=(), base_path="",
        report_root=report_root))
    for each in (api, server):
        threading.Thread(target=each.serve_forever, daemon=True).start()
    yield server.server_address[1]
    for each in (server, api):
        each.shutdown()
        each.server_close()


def test_a_film_is_named_for_its_law_its_size_its_start_and_its_seed():
    assert NAME == "334e~03cad673~cdca_N256_square_seed15.mp4", "the law by its short id, as every page writes it"
    assert F.file_name(LAW, 4096, "given", 3) == "334e~03cad673~cdca_N4096_random_seed3.mp4", "the random start as the page names it"
    assert F.file_name(LAW, 64, "tesseract", 0) == "334e~03cad673~cdca_N64_4D_seed0.mp4"
    assert F.file_name(LAW, 64, "empty", 7) == "334e~03cad673~cdca_N64_empty_seed7.mp4"


@pytest.mark.parametrize("path", ["/api/focus/film?attempt=a&part=film", "/api/focus/film?attempt=large&part=film"],
                         ids=["small", "streamed"])
def test_the_web_passes_a_film_s_name_on_so_the_browser_saves_it_as_kept(port, path):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    conn.request("GET", path, headers={"Host": "127.0.0.1"})
    response = conn.getresponse()
    body = response.read()
    conn.close()
    want = LARGE if "large" in path else SMALL
    assert response.status == 200 and response.getheader("Content-Type") == "video/mp4"
    assert response.getheader("Content-Disposition") == f'attachment; filename="{NAME}"'
    assert hashlib.sha256(body).hexdigest() == hashlib.sha256(want).hexdigest()
