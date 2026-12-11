from __future__ import annotations

from http.server import ThreadingHTTPServer
import http.client
import io
import json
import shutil
import threading
from pathlib import Path

import pytest

from graph_scale_dynamics.operations import imports
from graph_scale_dynamics.services.api import focus_route
from graph_scale_dynamics.services.api import main as api_main
from graph_scale_dynamics.services.web import main as web_main
from tests.unit import test_writes_through_the_web_process as W

pytestmark = pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")


@pytest.fixture(scope="module")
def a_dex(tmp_path_factory) -> Path:
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.reporting import science_contract
    made = D.merge([], science=science_contract.science()[0], made_by={"study": "190", "build": 1026,
                                                                       "folder": "a test folder"})
    return D.write(made, tmp_path_factory.mktemp("made"), "190")


def test_a_dex_uploaded_lands_in_the_import_folder_byte_for_byte_under_its_own_name(a_dex, tmp_path):
    folder = tmp_path / "import"
    raw = a_dex.read_bytes()
    found = imports.receive(folder, a_dex.name, io.BytesIO(raw), len(raw))
    assert (folder / a_dex.name).read_bytes() == raw
    assert found["kind"] == "dex" and found["study"] == "190" and found["bytes"] == len(raw)
    assert not [p for p in folder.iterdir() if p.name.startswith(".")], "no part file is left behind"
    assert [b["name"] for b in imports.listing(folder)["bundles"]] == [a_dex.name], "listed as a dex put there by hand"


def test_an_upload_never_replaces_what_the_folder_holds(a_dex, tmp_path):
    folder = tmp_path / "import"
    folder.mkdir()
    (folder / a_dex.name).write_bytes(b"kept")
    raw = a_dex.read_bytes()
    with pytest.raises(ValueError, match="in the import folder already"):
        imports.receive(folder, a_dex.name, io.BytesIO(raw), len(raw))
    assert (folder / a_dex.name).read_bytes() == b"kept"


@pytest.mark.parametrize("name", ["../dex_190.tar.zst", "dex_190.tar", ".dex_190.tar.zst", "dex 190.tar.zst",
                                  "a/dex_190.tar.zst", ""])
def test_a_name_that_is_not_an_archive_s_own_is_refused(a_dex, tmp_path, name):
    raw = a_dex.read_bytes()
    with pytest.raises(ValueError, match="not the name of a .tar.zst archive"):
        imports.receive(tmp_path / "import", name, io.BytesIO(raw), len(raw))
    assert not list((tmp_path / "import").iterdir())


def test_bytes_that_are_not_a_zstd_archive_are_refused_and_nothing_is_kept(tmp_path):
    folder = tmp_path / "import"
    text = b'{"contract": "gsd-dex-3"}' * 10
    with pytest.raises(ValueError, match="does not begin as a zstd archive"):
        imports.receive(folder, "dex_190_2026-12-09T07-20-07Z.tar.zst", io.BytesIO(text), len(text))
    assert not list(folder.iterdir()), "a dex that arrived as text never enters the folder"


def test_a_cut_upload_and_an_unreadable_archive_leave_nothing(a_dex, tmp_path):
    folder = tmp_path / "import"
    raw = a_dex.read_bytes()
    with pytest.raises(ValueError, match="ended after"):
        imports.receive(folder, a_dex.name, io.BytesIO(raw[:1000]), len(raw))
    junk = imports.ZSTD_MAGIC + b"\x00" * 64
    with pytest.raises(ValueError, match="not a dex or a study bundle this folder can read"):
        imports.receive(folder, "dex_9_2026-12-09T07-20-07Z.tar.zst", io.BytesIO(junk), len(junk))
    assert not list(folder.iterdir())


@pytest.fixture
def through_web_upload(monkeypatch, tmp_path: Path, a_dex):
    folder = tmp_path / "import"
    monkeypatch.setattr(api_main, "Repo", W._Repo)
    monkeypatch.setattr(focus_route, "Repo", W._Repo)
    monkeypatch.setattr(focus_route, "import_folder", lambda: folder)
    monkeypatch.setattr(focus_route, "note_upload", lambda repo, found: True)
    api = ThreadingHTTPServer(("127.0.0.1", 0), api_main.build_handler(
        "unused", str(tmp_path), W.TOKEN, 8765, bind_host="127.0.0.1"))
    web = ThreadingHTTPServer(("127.0.0.1", 0), web_main.build_handler(
        api_host="127.0.0.1", api_port=api.server_address[1], bind_host="0.0.0.0",
        allowed_hosts=("snekpas.nl",), base_path="", report_root=None))
    for server in (api, web):
        threading.Thread(target=server.serve_forever, daemon=True).start()

    def send(name: str, raw: bytes, **headers):
        conn = http.client.HTTPConnection("127.0.0.1", web.server_address[1], timeout=20)
        conn.request("POST", f"/api/focus/upload?name={name}", body=raw, headers={
            "Host": "snekpas.nl", "Content-Type": "application/octet-stream", **headers})
        response = conn.getresponse()
        payload = response.read()
        conn.close()
        return response.status, json.loads(payload or b"{}")

    yield send, folder
    for server in (api, web):
        server.shutdown()
        server.server_close()


def test_the_dex_page_uploads_through_the_web_process_with_the_admin_token(through_web_upload, a_dex):
    send, folder = through_web_upload
    raw = a_dex.read_bytes()
    status, said = send(a_dex.name, raw, Origin="http://snekpas.nl", **{"X-GSD-Admin-Token": W.TOKEN})
    assert status == 200 and said["did"] == "upload" and said["kind"] == "dex", said
    assert (folder / a_dex.name).read_bytes() == raw, "streamed whole through the web process to the folder"


def test_an_upload_without_the_token_or_from_another_page_reaches_no_folder(through_web_upload, a_dex):
    send, folder = through_web_upload
    raw = a_dex.read_bytes()
    status, _said = send(a_dex.name, raw, Origin="http://snekpas.nl")
    assert status == 403
    status, _said = send(a_dex.name, raw, Origin="https://evil.example", **{"X-GSD-Admin-Token": W.TOKEN})
    assert status == 403
    status, _said = send(a_dex.name, raw, Origin="http://snekpas.nl", **{
        "X-GSD-Admin-Token": W.TOKEN, "Content-Type": "text/plain"})
    assert status == 415, "a form a cross-site page could send without a preflight is never taken"
    assert not folder.exists() or not list(folder.iterdir())


def test_a_dex_uploaded_while_another_is_in_hand_is_not_kept_and_the_answer_says_why(a_dex, tmp_path, monkeypatch):
    import contextlib
    import io

    from graph_scale_dynamics.services.api import focus_route
    folder = tmp_path / "import"
    folder.mkdir()
    body = a_dex.read_bytes()
    held = {"bundle": "dex_190_2026-12-09T07-20-07Z", "judged": 40, "laws": 106, "left": 66,
            "why": "dex_190_2026-12-09T07-20-07Z is being verified: 40 of 106 of its laws judged; another dex is "
                   "read in once the check of the one before it has ended"}
    noted = []
    monkeypatch.setattr(focus_route, "import_folder", lambda: folder)
    monkeypatch.setattr(focus_route, "Repo", lambda _path: contextlib.nullcontext(object()))
    monkeypatch.setattr(focus_route.focus, "load", lambda _repo: {})
    monkeypatch.setattr(focus_route, "note_upload", lambda _repo, found: noted.append(found) or True)

    class Handler:
        def __init__(self, name):
            self.headers = {"Content-Length": str(len(body))}
            self.rfile = io.BytesIO(body)
            self.path = f"/api/focus/upload?name={name}"
            self.answers = []
            self.close_connection = False

        def _json(self, payload, code=200):
            self.answers.append((code, payload))

    monkeypatch.setattr(focus_route, "in_hand_of", lambda _repo, _state: held)
    refused = Handler("dex_187_2026-12-06T21-43-59Z.tar.zst")
    focus_route.upload(refused, "folder", 1 << 30)
    assert refused.answers[0][0] == 409 and held["why"] in refused.answers[0][1]["error"]
    assert not list(folder.iterdir()) and not noted, "the refused dex is not left in the folder, and no upload is noted"
    monkeypatch.setattr(focus_route, "in_hand_of", lambda _repo, _state: None)
    taken = Handler("dex_187_2026-12-06T21-43-59Z.tar.zst")
    focus_route.upload(taken, "folder", 1 << 30)
    assert taken.answers[0][0] == 200 and (folder / "dex_187_2026-12-06T21-43-59Z.tar.zst").read_bytes() == body
    assert len(noted) == 1
