from __future__ import annotations

from http.server import ThreadingHTTPServer
import http.client
import json
import threading
from pathlib import Path

import pytest

from graph_scale_dynamics.services.api import admin_link
from graph_scale_dynamics.services.api import main as api_main

ROOT = Path(__file__).resolve().parents[2]
TOKEN = "this-run-s-token"
PHRASE = "open-the-fleet"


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


def test_the_passphrase_is_read_from_its_file_as_it_stands_and_a_short_one_is_none(tmp_path: Path):
    held = tmp_path / admin_link.PASSPHRASE_FILE
    link = admin_link.AdminLink(TOKEN, say=lambda _line: None, passphrase=admin_link.Passphrase(held))
    assert not link.matches(PHRASE), "no file, no passphrase"
    held.write_text("open-the-fleet\nanything after the first line is not read\n", encoding="utf-8")
    assert link.matches(PHRASE) and link.matches(TOKEN) and link.state(PHRASE) == "current"
    assert link.payload(PHRASE, loopback=True)["admin"] is True and link.payload(PHRASE, loopback=False)["admin"] is False
    assert not link.matches("open-the-flee") and not link.matches("open-the-fleet ") and not link.matches("")
    held.write_text("  another one  \n", encoding="utf-8")
    assert link.matches("another one") and not link.matches(PHRASE), "a changed file is read again, no restart"
    held.write_text("abc\n", encoding="utf-8")
    assert not link.matches("abc"), f"a passphrase shorter than {admin_link.PASSPHRASE_LEAST} is none"
    held.unlink()
    assert not link.matches("another one") and link.matches(TOKEN), "a file taken away takes the passphrase with it"
    assert not admin_link.AdminLink(TOKEN, say=lambda _line: None).matches(""), "no passphrase is given by default"


def test_the_passphrase_file_is_the_folder_s_own_and_never_shipped(monkeypatch):
    from graph_scale_dynamics import PROJECT_ROOT
    from tools import package_release as packager
    monkeypatch.delenv(admin_link.PASSPHRASE_ENV, raising=False)
    assert admin_link.passphrase_from_environment().path == Path(PROJECT_ROOT) / admin_link.PASSPHRASE_FILE
    monkeypatch.setenv(admin_link.PASSPHRASE_ENV, "/elsewhere/phrase")
    assert admin_link.passphrase_from_environment().path == Path("/elsewhere/phrase")
    assert admin_link.PASSPHRASE_FILE in packager.EXCLUDED_NAMES
    assert admin_link.PASSPHRASE_FILE in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()


@pytest.fixture
def api(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(api_main, "Repo", _Repo)
    monkeypatch.setattr(admin_link, "_said", lambda _line: None)
    held = tmp_path / admin_link.PASSPHRASE_FILE
    held.write_text("open-the-fleet\n", encoding="utf-8")
    monkeypatch.setenv(admin_link.PASSPHRASE_ENV, str(held))
    handler = api_main.build_handler("unused", str(tmp_path / "blobs"), TOKEN, 0, snapshot_tmp=tmp_path / "tmp",
                                     calibration_root=tmp_path / "calibration", repository_root=tmp_path,
                                     internal_token="internal")
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server.server_address[1]
    server.shutdown()
    server.server_close()


def _access(port: int, token: str | None) -> dict:
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
    conn.request("GET", "/api/access", headers=dict({"Host": "127.0.0.1"}, **({"X-GSD-Admin-Token": token} if token else {})))
    answer = json.loads(conn.getresponse().read() or b"{}")
    conn.close()
    return answer


def test_the_api_takes_the_passphrase_as_it_takes_this_run_s_token(api):
    assert _access(api, PHRASE)["admin"] is True and _access(api, TOKEN)["admin"] is True
    assert _access(api, "Open-the-fleet")["admin"] is False and _access(api, None)["admin"] is False
    assert PHRASE not in json.dumps(_access(api, PHRASE))

