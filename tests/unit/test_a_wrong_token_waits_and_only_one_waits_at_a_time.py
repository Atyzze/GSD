from __future__ import annotations

from http.server import ThreadingHTTPServer
import http.client
import json
import threading
import time
from pathlib import Path

import pytest

from graph_scale_dynamics.infrastructure.request_policy import ADMIN_TOKEN_HEADER, WRONG_TOKEN_WAIT_SECONDS
from graph_scale_dynamics.services.api import admin_link
from graph_scale_dynamics.services.api import main as api_main
from graph_scale_dynamics.services.web import main as web_main

TOKEN = "this-run-s-token"
PHRASE = "open-the-fleet"
WRONG = "a-guess"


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


def _link(tmp_path: Path, **more) -> admin_link.AdminLink:
    held = tmp_path / admin_link.PASSPHRASE_FILE
    held.write_text(PHRASE + "\n", encoding="utf-8")
    return admin_link.AdminLink(TOKEN, say=lambda _line: None, passphrase=admin_link.Passphrase(held), **more)


def test_a_wrong_token_is_answered_after_the_wait_and_counted_and_a_right_one_at_once(tmp_path: Path):
    waited: list[float] = []
    link = _link(tmp_path, wait=waited.append)
    assert link.judge(TOKEN) == admin_link.Judged("current", "link")
    assert link.judge(PHRASE) == admin_link.Judged("current", "passphrase")
    assert link.judge("") == admin_link.Judged("none") and waited == [], "no token and a right one never wait"
    assert link.judge(WRONG) == admin_link.Judged("stale") and waited == [WRONG_TOKEN_WAIT_SECONDS]
    assert link.judge("an-earlier-run-s-token").state == "stale" and len(waited) == 2
    guesses = link.payload("", loopback=True)["guesses"]
    assert guesses["wrong"] == 2 and guesses["not_judged"] == 0 and guesses["wait_seconds"] == WRONG_TOKEN_WAIT_SECONDS
    assert WRONG_TOKEN_WAIT_SECONDS == 1.0, "the fixed second the plan names"


def test_reading_a_token_never_waits_and_counts_nothing(tmp_path: Path):
    waited: list[float] = []
    link = _link(tmp_path, wait=waited.append)
    assert [link.state(each) for each in (TOKEN, PHRASE, WRONG, "")] == ["current", "current", "stale", "none"]
    assert link.read(PHRASE).by == "passphrase" and link.matches(TOKEN) and not link.matches(WRONG)
    assert waited == [] and link.payload("", loopback=True)["guesses"]["wrong"] == 0


def test_while_one_wrong_token_waits_only_this_run_s_link_is_judged(tmp_path: Path):
    waiting, let_go = threading.Event(), threading.Event()

    def held(_seconds: float) -> None:
        waiting.set()
        assert let_go.wait(30)

    link = _link(tmp_path, wait=held)
    first: list[admin_link.Judged] = []
    guess = threading.Thread(target=lambda: first.append(link.judge(WRONG)))
    guess.start()
    assert waiting.wait(30)
    assert link.judge(PHRASE) == admin_link.Judged("busy"), "the passphrase is not judged while a wrong token waits"
    assert link.judge("another-guess") == admin_link.Judged("busy"), "nor is a second guess, so none learns anything"
    assert link.judge(TOKEN) == admin_link.Judged("current", "link"), "this run's own link is never kept out"
    assert link.judge("") == admin_link.Judged("none")
    let_go.set()
    guess.join(30)
    assert first == [admin_link.Judged("stale")]
    assert link.judge(PHRASE) == admin_link.Judged("current", "passphrase"), "the wait over, the passphrase is taken"
    assert link.payload("", loopback=True)["guesses"]["not_judged"] == 2
    assert link.refusal(admin_link.Judged("busy"), "admin token required") == {
        "error": "admin token required", "hint": admin_link.BUSY_HINT, "retryable": True}


def test_a_right_passphrase_is_never_made_to_wait_by_another_right_one(tmp_path: Path):
    waited: list[float] = []
    link = _link(tmp_path, wait=waited.append)
    found: list[str] = []
    asking = [threading.Thread(target=lambda: found.append(link.judge(PHRASE).state)) for _ in range(24)]
    for each in asking:
        each.start()
    for each in asking:
        each.join(30)
    assert found == ["current"] * 24 and waited == []


def test_guesses_are_said_on_the_console_at_most_once_a_minute_and_never_the_token(tmp_path: Path):
    said: list[str] = []
    now = [0.0]
    held = tmp_path / admin_link.PASSPHRASE_FILE
    held.write_text(PHRASE + "\n", encoding="utf-8")
    link = admin_link.AdminLink(TOKEN, say=said.append, clock=lambda: now[0], wait=lambda _s: None,
                                passphrase=admin_link.Passphrase(held))
    for _ in range(5):
        link.judge(WRONG)
    assert len(said) == 1 and "1 wrong token(s)" in said[0] and WRONG not in said[0]
    now[0] = admin_link.SAY_EVERY_SECONDS + 1
    link.judge(WRONG)
    assert len(said) == 2 and "6 wrong token(s)" in said[1] and PHRASE not in "".join(said)


def test_who_is_admin_learns_whether_a_passphrase_is_in_force_and_nobody_reads_its_text(tmp_path: Path):
    link = _link(tmp_path, wait=lambda _s: None)
    for token in (TOKEN, PHRASE):
        told = link.access(link.judge(token), loopback=True)
        assert told["passphrase"]["in_force"] is True and told["passphrase"]["own_folder"] is True
        assert PHRASE not in json.dumps(told) and TOKEN not in json.dumps(told)
    assert link.access(link.judge(TOKEN), loopback=True)["by"] == "link"
    assert link.access(link.judge(PHRASE), loopback=True)["by"] == "passphrase"
    for token in ("", WRONG):
        told = link.access(link.judge(token), loopback=True)
        assert "passphrase" not in told and told["by"] is None, "a viewer is not told whether guessing could pay"
    assert "passphrase" not in link.access(link.judge(TOKEN), loopback=False)


@pytest.fixture
def api(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(api_main, "Repo", _Repo)
    monkeypatch.setattr(admin_link, "_said", lambda _line: None)
    held = tmp_path / admin_link.PASSPHRASE_FILE
    held.write_text(PHRASE + "\n", encoding="utf-8")
    monkeypatch.setenv(admin_link.PASSPHRASE_ENV, str(held))
    handler = api_main.build_handler("unused", str(tmp_path / "blobs"), TOKEN, 0, snapshot_tmp=tmp_path / "tmp",
                                     calibration_root=tmp_path / "calibration", repository_root=tmp_path,
                                     internal_token="internal")
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server.server_address[1]
    server.shutdown()
    server.server_close()


def _ask(port: int, method: str, path: str, token: str | None, body: dict | None = None, host: str = "127.0.0.1"):
    headers = {"Host": host}
    if token:
        headers[ADMIN_TOKEN_HEADER] = token
    if body is not None:
        headers["Content-Type"] = "application/json"
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    started = time.monotonic()
    conn.request(method, path, body=None if body is None else json.dumps(body), headers=headers)
    response = conn.getresponse()
    raw = response.read()
    took = time.monotonic() - started
    conn.close()
    try:
        return response.status, json.loads(raw or b"{}"), took
    except ValueError:
        return response.status, {}, took


def test_the_api_holds_a_wrong_token_on_every_route_that_reads_it_and_once_a_request(api):
    least, most = WRONG_TOKEN_WAIT_SECONDS, 2 * WRONG_TOKEN_WAIT_SECONDS
    status, answer, took = _ask(api, "GET", "/api/access", WRONG)
    assert status == 200 and answer["link"] == "stale" and least <= took < most, (answer, took)
    status, answer, took = _ask(api, "POST", "/api/campaigns/manage", WRONG, {"action": "fleet_workers", "workers": 2})
    assert status == 403 and least <= took < most, ("a refused write reads the token three times and waits once", took)
    status, _answer, took = _ask(api, "GET", "/api/supervisor-log", WRONG)
    assert status == 403 and least <= took < most, "the console answers a guess no sooner than the door does"
    for token in (None, TOKEN, PHRASE):
        status, answer, took = _ask(api, "GET", "/api/access", token)
        assert status == 200 and took < least / 2, (token, took)
    assert _ask(api, "GET", "/api/access", None)[1]["guesses"]["wrong"] == 3


def test_a_write_met_while_a_wrong_token_waits_is_told_to_try_again(api):
    started = threading.Event()

    def guess():
        started.set()
        _ask(api, "GET", "/api/access", WRONG)

    held = threading.Thread(target=guess)
    held.start()
    assert started.wait(30)
    time.sleep(WRONG_TOKEN_WAIT_SECONDS / 4)
    status, answer, took = _ask(api, "POST", "/api/pause", PHRASE, {"paused": True})
    held.join(30)
    assert status == 403 and answer.get("retryable") is True and "try again" in answer["hint"], answer
    assert took < WRONG_TOKEN_WAIT_SECONDS / 2, "what is not judged is answered at once"
    assert _ask(api, "GET", "/api/access", PHRASE)[1]["admin"] is True


def test_the_web_process_waits_for_a_held_token_longer_than_for_a_viewer(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(api_main, "Repo", _Repo)
    monkeypatch.setattr(admin_link, "_said", lambda _line: None)
    monkeypatch.setenv("GSD_WEB_API_TIMEOUT_SECONDS", "0.5")
    api = ThreadingHTTPServer(("127.0.0.1", 0), api_main.build_handler(
        "unused", str(tmp_path), TOKEN, 8765, bind_host="127.0.0.1"))
    web = ThreadingHTTPServer(("127.0.0.1", 0), web_main.build_handler(
        api_host="127.0.0.1", api_port=api.server_address[1], bind_host="0.0.0.0",
        allowed_hosts=("snekpas.nl",), base_path="", report_root=None))
    for server in (api, web):
        threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        status, answer, took = _ask(web.server_address[1], "GET", "/api/access", WRONG, host="snekpas.nl")
        assert status == 200 and answer["link"] == "stale" and took >= WRONG_TOKEN_WAIT_SECONDS, (
            "the web process must not call the API unavailable while it holds a wrong token", status, answer)
        status, answer, _took = _ask(web.server_address[1], "GET", "/api/access", TOKEN, host="snekpas.nl")
        assert status == 200 and answer["link"] == "current" and answer["admin"] is True
    finally:
        for server in (api, web):
            server.shutdown()
            server.server_close()
