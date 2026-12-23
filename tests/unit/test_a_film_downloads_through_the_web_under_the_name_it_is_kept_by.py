from __future__ import annotations

import hashlib
import http.client
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from graph_scale_dynamics.operations import films, law_code
from graph_scale_dynamics.research import film as F
from graph_scale_dynamics.services.web import main as web

LAW = "334ee9a54f99bd5f360c3da8dd0103cad67305aa066ddac825afe868c98ecdca"
NAME = F.file_name(law_code.name(LAW, 22), 256, "square", 15)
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
    server = web.BoundedThreadingHTTPServer(("127.0.0.1", 0), web.build_handler(
        api_host="127.0.0.1", api_port=api.server_address[1], bind_host="127.0.0.1", allowed_hosts=(), base_path="",
        reports=None))
    for each in (api, server):
        threading.Thread(target=each.serve_forever, daemon=True).start()
    yield server.server_address[1]
    for each in (server, api):
        each.shutdown()
        each.server_close()


def _film(start="tesseract", n=64, seed=0, name="C22 334e~03cad673~cdca"):
    return {"law": LAW, "n": n, "start": start, "seed": seed, "name": name}


def test_a_film_is_named_for_its_class_its_law_its_size_its_start_and_its_seed():
    assert NAME == "C22_334e~03cad673~cdca_N256_square_seed15.mp4", "the class first, then the law by its short id, as every page writes it"
    assert films.file_of(_film("given", 4096, 3)) == "C22_334e~03cad673~cdca_N4096_random_seed3.mp4", "the random start as the page names it"
    assert films.file_of(_film()) == "C22_334e~03cad673~cdca_N64_tesseract_seed0.mp4"
    for unclassed in (law_code.name(LAW), "C? 334e~03cad673~cdca", None):
        assert films.file_of(_film("empty", 64, 7, unclassed)) == "C0_334e~03cad673~cdca_N64_empty_seed7.mp4", "a law in no class yet is C0"


@pytest.mark.parametrize("before, now", [
    ("334e~03cad673~cdca_N64_4D_seed0.mp4", "C22_334e~03cad673~cdca_N64_tesseract_seed0.mp4"),
    ("334e~03cad673~cdca_N64_tesseract_seed0.mp4", "C22_334e~03cad673~cdca_N64_tesseract_seed0.mp4"),
    ("C0_334e~03cad673~cdca_N64_tesseract_seed0.mp4", "C22_334e~03cad673~cdca_N64_tesseract_seed0.mp4"),
    ("knot_d2.013_334e~03cad673~cdca_N64_4D_seed0.mp4", "knot_d2.013_C22_334e~03cad673~cdca_N64_tesseract_seed0.mp4"),
    ("knot_C7_334e~03cad673~cdca_N64_tesseract_seed0.mp4", "knot_C22_334e~03cad673~cdca_N64_tesseract_seed0.mp4"),
    ("mine_C22_334e~03cad673~cdca_N64_tesseract_seed0.mp4", "mine_C22_334e~03cad673~cdca_N64_tesseract_seed0.mp4")],
    ids=["as 4D", "with no class", "classed since", "renamed by hand", "renamed and classed since", "as now"])
def test_a_film_kept_under_an_older_name_takes_today_s_and_keeps_what_was_written_before_it(tmp_path, before, now):
    (tmp_path / before).write_bytes(SMALL)
    others = ["334e~03cad673~cdca_N64_4D_seed1.mp4", "334e~03cad673~cdca_N64_fcc_seed0.mp4", "334e~03cad673~cdca_N1064_4D_seed0.mp4"]
    for other in others:
        (tmp_path / other).write_bytes(b"another")
    assert films.called_as_now(tmp_path, _film()) == tmp_path / now
    assert sorted(path.name for path in tmp_path.iterdir()) == sorted([now, *others]), "one file, and no other film is touched"
    assert (tmp_path / now).read_bytes() == SMALL
    assert films.called_as_now(tmp_path / "none", _film()) is None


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
