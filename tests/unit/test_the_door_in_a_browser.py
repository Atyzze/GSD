from __future__ import annotations

from http.server import ThreadingHTTPServer
import os
import shutil
import subprocess
import threading
from pathlib import Path

import pytest

from graph_scale_dynamics.infrastructure.request_policy import WRONG_TOKEN_WAIT_SECONDS
from graph_scale_dynamics.services.api import admin_link, focus_route
from graph_scale_dynamics.services.api import main as api_main
from graph_scale_dynamics.services.web import main as web_main

ROOT = Path(__file__).resolve().parents[2]
UI_DIR = ROOT / "graph_scale_dynamics" / "resources" / "ui"
SMOKE = ROOT / "tests" / "ui" / "candidate_smoke.js"
DOOR = ROOT / "tests" / "ui" / "door_check.js"
TOKEN = "this-run-s-admin-token"
PHRASE = "open-the-fleet-for-a-while"
ENDED = ("campaign 8, where this law ran this size, has ended it (stopped) and ran its chains at another length than "
         "the push runs them: push the law to this size, and more seeds run in the push's campaign")

node = shutil.which("node")
requires_node = pytest.mark.skipif(node is None, reason="node is not installed")


class _Repo:
    def __init__(self, _target=None):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return None

    def close(self):
        pass

    def get_flag(self, _key, default=""):
        return default


@pytest.fixture
def dashboard(monkeypatch, tmp_path: Path):
    acted: list[dict] = []

    def act(_repo, body: dict, **_given) -> dict:
        acted.append(dict(body))
        if body.get("do") == "more_seeds" and int(body.get("n") or 0) == 4096:
            raise ValueError(ENDED)
        return {"ok": True, "did": body.get("do"), "said": "3 seeds queued at N=16,384"}

    monkeypatch.setattr(api_main, "Repo", _Repo)
    monkeypatch.setattr(focus_route, "Repo", _Repo)
    monkeypatch.setattr(focus_route, "act", act)
    monkeypatch.setattr(focus_route, "answer", lambda _repo: {})
    monkeypatch.setattr(admin_link, "_said", lambda _line: None)
    studies = tmp_path / "GSD"
    folder = studies / "187" / "main"
    folder.mkdir(parents=True)
    held = studies / admin_link.PASSPHRASE_FILE
    held.write_text(PHRASE + "\n", encoding="utf-8")
    monkeypatch.setattr(admin_link, "passphrase_from_environment", lambda: admin_link.Passphrase(
        folder / admin_link.PASSPHRASE_FILE, above=admin_link.files_above(folder)))
    api = ThreadingHTTPServer(("127.0.0.1", 0), api_main.build_handler(
        "unused", str(tmp_path / "blobs"), TOKEN, 0, bind_host="127.0.0.1", snapshot_tmp=tmp_path / "tmp",
        calibration_root=tmp_path / "calibration", repository_root=tmp_path, internal_token="internal"))
    web = ThreadingHTTPServer(("127.0.0.1", 0), web_main.build_handler(
        api_host="127.0.0.1", api_port=api.server_address[1], bind_host="127.0.0.1", allowed_hosts=(),
        base_path="", report_root=None))
    for server in (api, web):
        threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{web.server_address[1]}", acted, held
    for server in (api, web):
        server.shutdown()
        server.server_close()


@requires_node
def test_the_admin_link_opened_once_a_press_in_a_new_tab_a_passphrase_for_its_tab_and_a_wrong_token_held(
        dashboard, tmp_path: Path):
    base, acted, held = dashboard
    dump = tmp_path / "law.json"
    smoke = subprocess.run([node, str(SMOKE), str(UI_DIR)], capture_output=True, text=True, timeout=300,
                           env=dict(os.environ, GSD_LAW_DUMP=str(dump)))
    assert smoke.returncode == 0 and dump.is_file(), smoke.stdout[-2000:] + smoke.stderr[-2000:]
    result = subprocess.run([node, str(DOOR), str(dump), base, TOKEN, PHRASE, ENDED, str(held)],
                            capture_output=True, text=True, timeout=600,
                            env=dict(os.environ, GSD_WRONG_TOKEN_WAIT_MS=str(int(1000 * WRONG_TOKEN_WAIT_SECONDS))))
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    assert result.returncode == 0 and result.stdout.startswith("OK the door"), result.stdout[-6000:] + result.stderr[-2000:]
    presses = [(each.get("do"), each.get("n"), each.get("count"), each.get("starts")) for each in acted]
    assert presses == [("more_seeds", 16384, 3, None), ("more_seeds", 4096, 3, None),
                       ("more_seeds", 16384, 3, ["square"])], (
        "the server acted on the presses that carried the browser's token, and on nothing a viewer sent", acted)
    assert all(each.get("campaign") == "1" and each.get("law") for each in acted)
