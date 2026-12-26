from __future__ import annotations

import http.client
import shutil
import subprocess
import threading
from pathlib import Path

import imageio_ffmpeg
import pytest

from graph_scale_dynamics.operations import run_window
from graph_scale_dynamics.services.web import main as web

ROOT = Path(__file__).resolve().parents[2]
UI_DIR = ROOT / "graph_scale_dynamics" / "resources" / "ui"

node = shutil.which("node")


@pytest.mark.skipif(node is None, reason="node is not installed")
def test_the_page_draws_the_graph_its_curves_and_its_presses_in_a_browser(tmp_path):
    video = tmp_path / "film.mp4"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=108x136:rate=30:duration=4",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video)], check=True, timeout=60)
    result = subprocess.run([node, str(ROOT / "tests" / "ui" / "run_page_check.js"), str(UI_DIR), str(video)], capture_output=True, text=True, timeout=240)
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    assert result.returncode == 0 and result.stdout.strip().endswith("OK"), result.stdout[-4000:] + result.stderr[-2000:]


def test_the_web_serves_it_at_the_run_s_own_address():
    server = web.BoundedThreadingHTTPServer(("127.0.0.1", 0), web.build_handler(api_host="127.0.0.1", api_port=9, bind_host="127.0.0.1", allowed_hosts=(), base_path="", reports=None))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        def got(path):
            conn = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=30)
            conn.request("GET", path, headers={"Host": "127.0.0.1"})
            answer = conn.getresponse()
            body = answer.read()
            conn.close()
            return answer.status, body
        status, body = got("/run/" + "a1" * 32)
        assert status == 200 and b'id="runPage"' in body and b"__GSD_" not in body and b'href="../assets/system.css' in body
        assert got("/run/")[0] == 404 and got("/run/a/b")[0] == 404
    finally:
        server.shutdown()
        server.server_close()


def test_a_run_s_curves_are_thinned_by_powers_of_ten_and_keep_their_two_ends():
    trajectory = [{"move": 64 * at - 1 if at else 0, "energy": -2.0 * at, "mean_degree": at / 100, "proposed_add": 60 * at, "accepted_add": 6 * at, **({"largest_component": 32} if at % 7 == 0 else {})} for at in range(20001)]
    found = run_window.curves(trajectory, 64)
    assert len(found["sweeps"]) <= run_window.POINTS + 2 and found["sweeps"][0] < 1 and found["sweeps"][-1] == 20000
    assert found["h"][-1] == -625.0 and found["largest"][-1] == 0.5 and found["taken"][0] is None and all(share == pytest.approx(0.1) for share in found["taken"][1:])
    early = sum(1 for sweep in found["sweeps"] if sweep <= 141)
    assert 0.25 < early / len(found["sweeps"]) < 0.65, "about as many points for the first half of the powers of ten as for the second"
    assert run_window.curves([], 64) == {}


def test_the_moves_a_run_takes_are_told_by_what_they_do():
    trajectory = [{"move": 64 * at - 1 if at else 0, "energy": -2.0, "mean_degree": 4.0, "proposed_add": 30 * at, "accepted_add": 3 * at, "proposed_swap": 20 * at, "accepted_swap": 10 * at, "proposed_delete": 0, "accepted_delete": 0} for at in range(40)]
    found = run_window.curves(trajectory, 64, {"moves": 64 * 50, "energy": -128.0, "edges": [(0, 1)] * 128})
    assert {name: found[name][5] for name in found if name.startswith("taken")} == {"taken": pytest.approx(0.26), "taken_add": pytest.approx(0.1), "taken_swap": pytest.approx(0.5), "taken_delete": None}
    assert found["sweeps"][-1] == 50 and all(found[name][0] is None and found[name][-1] is None and len(found[name]) == len(found["sweeps"]) for name in found if name.startswith("taken"))


def _saved(side: int, name: str) -> dict:
    edges = [(x + side * y, (x + 1) % side + side * y) for x in range(side) for y in range(side)] + [(x + side * y, x + side * ((y + 1) % side)) for x in range(side) for y in range(side)]
    return {"edges": edges, "graph": name, "energy": -4.0 * side * side, "moves": 7 * side * side}


def test_a_graph_shown_in_motion_is_sent_as_its_links_and_what_it_looks_like_and_only_once():
    one = _saved(8, "small")
    told = run_window.in_motion(one, 64, ("job-s", "small"), None, 4)
    assert (told["drawn"], told["sweeps"], told["energy"], told["looks"], told["right"], told["same"]) == ("small", 7.0, -4.0, "torus", 1.0, False) and len(told["edges"]) == 128 and told["sheets"]["whole"]
    again = run_window.in_motion(one, 64, ("job-s", "small"), "small", 4)
    assert again["same"] is True and "edges" not in again and again["looks"] == "torus"


def test_a_graph_too_large_to_move_is_drawn_beside_the_page_and_sent_once(monkeypatch):
    waiting = []
    monkeypatch.setattr(run_window, "drawn_beside", lambda saved, n, key, real=run_window.drawn_beside: real(saved, n, key, begin=waiting.append))
    one, two = (_saved(12, "one"), 144, ("job-l", "one")), (_saved(12, "two"), 144, ("job-l", "two"))
    first = run_window.graph_of(*one, None)
    assert first["none"] == run_window.DRAWING and "a torus" in first["sheets"]["said"] and run_window.graph_of(*one, None)["none"] and len(waiting) == 1, "asked for once"
    waiting.pop()()
    told = run_window.graph_of(*one, None)
    assert told["drawn"] == "one" and told["sweeps"] == 7 and len(told["place"]) == 144 and len(told["edges"]) == 288
    again = run_window.graph_of(*one, "one")
    assert again["same"] is True and not {"place", "edges", "degrees"} & set(again) and again["key"] == told["key"]
    before = run_window.graph_of(*two, "one")
    assert before["same"] is True and before["drawn"] == "one" and len(waiting) == 1, "the one before stands until the new one is there"
    waiting.pop()()
    assert run_window.graph_of(*two, "one")["drawn"] == "two" and len(run_window.graph_of(*two, "one")["place"]) == 144


@pytest.mark.parametrize("sheets, said, whole", [
    ([(64, None)], "no closed sheet yet", False),
    ([(60, None), (4, None)], "no closed sheet yet, in 2 pieces, the largest of 60 nodes", False),
    ([(64, "torus")], "a closed sheet of squares: a torus, 8 steps round and 8 long", True),
    ([(48, "torus"), (16, None)], "48 nodes: a closed sheet of squares: a torus, 8 steps round and 8 long; the other piece is none", False)], ids=["none", "in pieces", "a torus", "a torus and a rest"])
def test_what_surface_the_graph_is_is_said_piece_by_piece(sheets, said, whole):
    found = run_window.sheets_of([{"nodes": nodes, "sheet": None if name is None else {"faces": "squares", "name": name, "width": 8, "length": 8.0}} for nodes, name in sheets])
    assert (found["said"], found["whole"]) == (said, whole)
