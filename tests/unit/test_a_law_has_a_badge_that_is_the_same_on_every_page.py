from __future__ import annotations

import http.client
import json
import shutil
import subprocess
import threading
from pathlib import Path

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.research import heat_bath_beside
from graph_scale_dynamics.services.web import main as web

ROOT = Path(__file__).resolve().parents[2]
UI_DIR = ROOT / "graph_scale_dynamics" / "resources" / "ui"
node = shutil.which("node")


@pytest.mark.skipif(node is None, reason="node is not installed")
def test_the_law_above_is_the_same_whatever_is_seen_of_it_below_and_every_term_has_its_place(tmp_path):
    laws = heat_bath_beside.drawn(150, 5, zero_temperature=False) + heat_bath_beside.drawn(20, 6, zero_temperature=True)
    given = tmp_path / "laws.json"
    follows = [dict(laws[at], dynamics=dict(laws[at]["dynamics"], beta=4.07, beta_scale=dict({"scale": scale}, **({dsl.BETA_NUMBERS[scale]: value} if value else {}))))
               for at, (scale, value) in enumerate([("plus_log_N", 0.593), ("plus_log_N", -0.3), ("power", 0.14), ("power", -0.2), ("log_N", None), ("inv_log_N", None), ("inv_N", None), ("inv_sqrt_N", None)])]
    given.write_text(json.dumps({"operators": sorted(dsl.OPERATORS), "laws": laws, "follows": [{"spec": spec, "betas": {str(n): dsl.beta_at(spec, n) for n in (64, 256, 1024, 4096)}} for spec in follows]}))
    result = subprocess.run([node, str(ROOT / "tests" / "ui" / "law_badge_check.js"), str(UI_DIR), str(given)], capture_output=True, text=True, timeout=120)
    assert result.returncode == 0 and result.stdout.strip() == "OK", result.stdout[-3000:] + result.stderr[-2000:]


@pytest.mark.skipif(node is None, reason="node is not installed")
def test_every_sign_on_it_says_what_it_is_when_pointed_at_or_tapped():
    result = subprocess.run([node, str(ROOT / "tests" / "ui" / "law_badge_tips_check.js"), str(UI_DIR)], capture_output=True, text=True, timeout=240)
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    assert result.returncode == 0 and result.stdout.strip() == "OK", result.stdout[-3000:] + result.stderr[-2000:]


def test_the_pages_that_show_it_load_it_and_the_web_sends_it():
    server = web.BoundedThreadingHTTPServer(("127.0.0.1", 0), web.build_handler(api_host="127.0.0.1", api_port=9, bind_host="127.0.0.1", allowed_hosts=(), base_path="", reports=None))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        def got(path):
            conn = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=30)
            conn.request("GET", path, headers={"Host": "127.0.0.1"})
            answer = conn.getresponse()
            body = answer.read()
            conn.close()
            return answer.status, answer.getheader("Content-Type"), body
        status, kind, body = got("/assets/law_badge.js")
        assert status == 200 and kind.startswith("text/javascript") and b"GSD_BADGE" in body
        for page in ("/run/" + "a1" * 32, "/law/" + "a1" * 32):
            body = got(page)[2]
            assert 0 < body.index(b"assets/term_visual.js") < body.index(b"assets/law_badge.js"), page
    finally:
        server.shutdown()
        server.server_close()
