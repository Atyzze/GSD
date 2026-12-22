from __future__ import annotations

import gzip
import http.client
import json
import random
import shutil
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import pairwise
from pathlib import Path

import pytest

from graph_scale_dynamics.services.api import deltas, revisions
from graph_scale_dynamics.services.web import main as web_main

ROOT = Path(__file__).resolve().parents[2]
SYSTEM = ROOT / "graph_scale_dynamics" / "resources" / "ui" / "system.js"
node = shutil.which("node")


def _law(rand: random.Random, at: int) -> dict:
    return {"candidate_id": f"law-{at}", "state": rand.choice(["RUNNING", "STOPPED"]), "n": rand.choice([64, 256, 1024]),
            "eta": rand.choice([None, rand.random()]), "seeds": [rand.randint(0, 3) for _ in range(rand.randint(0, 4))],
            "why": {"said": rand.choice(["a", "b"]), **({"more": [1, {"x": rand.random()}]} if rand.random() < 0.3 else {})}}


def _next(rand: random.Random, page: dict) -> dict:
    made = json.loads(json.dumps(page))
    laws = made["laws"]
    for _ in range(rand.randint(0, 3)):
        move = rand.choice(["leave", "enter", "change", "sort", "field", "list", "type"])
        if move == "leave" and laws:
            laws.pop(rand.randrange(len(laws)))
        elif move == "enter":
            laws.insert(rand.randint(0, len(laws)), _law(rand, rand.randint(1000, 10**9)))
        elif move == "change" and laws:
            at = rand.randrange(len(laws))
            laws[at] = _law(rand, 0) | {"candidate_id": laws[at]["candidate_id"]}
        elif move == "sort":
            rand.shuffle(laws)
        elif move == "field":
            made.pop(rand.choice(["fleet", "note"]), None)
            made[rand.choice(["fleet", "note", "new"])] = rand.choice([0, False, None, "", [], {}, {"0": 1}])
        elif move == "list":
            made["counts"] = [rand.randint(0, 2) for _ in range(rand.choice([3, 3, 5]))]
        else:
            made["flag"] = rand.choice([0, 0.0, False, "0", 1, True])
    return made


def _course(seed: int, length: int = 40) -> list[dict]:
    rand = random.Random(seed)
    pages = [{"laws": [_law(rand, at) for at in range(12)], "fleet": {"workers": 2}, "note": "x", "counts": [1, 2, 3], "flag": 0}]
    while len(pages) < length:
        pages.append(_next(rand, pages[-1]))
    return pages


def _said(value) -> str:
    return json.dumps(value, separators=(",", ":"))


@pytest.mark.parametrize("seed", range(8))
def test_what_changed_laid_on_the_old_page_is_the_new_page_to_the_byte(seed):
    for old, new in pairwise(_course(seed)):
        kept, found = _said(old), deltas.between(old, new)
        assert _said(deltas.applied(old, json.loads(_said(found)))) == _said(new)
        assert _said(old) == kept, "the page held is not edited"
        assert (found is None) == (_said(old) == _said(new))


@pytest.mark.skipif(node is None, reason="node is not installed")
def test_the_browser_lays_it_on_as_the_server_does():
    steps = [[old, deltas.between(old, new)] for seed in range(8) for old, new in pairwise(_course(seed))]
    source = SYSTEM.read_text(encoding="utf-8")
    script = source[source.index("  function applied(old, delta) {"):source.index("  function createHttpClient(")] + """
let text = ''; process.stdin.on('data', d => { text += d; }).on('end', () => {
  console.log(JSON.stringify(JSON.parse(text).map(([old, delta]) => {
    const kept = JSON.stringify(old), made = applied(old, delta);
    if (JSON.stringify(old) !== kept) throw new Error('the page held was edited');
    return made; }))); });
"""
    out = subprocess.run([node, "-e", script], input=_said(steps), capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr[-2000:]
    expected = [new for seed in range(8) for new in _course(seed)[1:]]
    assert json.loads(out.stdout) == expected
    assert [list(made) for made in json.loads(out.stdout)] == [list(new) for new in expected], "the fields keep the server's order"


def _body(value) -> bytes:
    return _said(value).encode("utf-8")


def test_an_answer_is_sent_as_what_changed_only_to_a_page_that_asks_so_and_only_from_an_answer_it_was_given():
    held = deltas.Held()
    laws = [{"candidate_id": str(at), "law": "H = edges " * 8} for at in range(40)]
    old, new = _body({"laws": laws, "at": 1}), _body({"laws": laws[1:], "at": 2})
    first, second = revisions.tag_of(old), revisions.tag_of(new)
    assert held.answer(deltas.MANNER, None, first, old) is None, "a first read is whole"
    assert held.answer(None, first, second, new) is None, "a reader that does not ask for it is given the whole answer"
    assert held.answer(deltas.MANNER, '"never sent"', second, new) is None
    said = held.answer(deltas.MANNER, f'"another", W/{first}', second, new)
    assert said is not None and len(said) < 0.05 * len(new)
    assert deltas.applied(json.loads(old), json.loads(said)) == json.loads(new)
    assert held.snapshot()["sent"] == 1 and held.snapshot()["bytes_not_sent"] == len(new) - len(said)
    other = _body({"other": "x" * 5000})
    assert held.answer(deltas.MANNER, second, revisions.tag_of(other), other) is None, "nothing in common: the whole answer is shorter"


def test_the_answers_held_are_bounded_and_the_oldest_leaves_first():
    held, bodies = deltas.Held(most_bytes=10_000), [_body({"at": at, "pad": "x" * 3000}) for at in range(6)]
    for body in bodies:
        held.keep(revisions.tag_of(body), body)
    assert held.snapshot()["bodies"] == 3 and held.bytes <= 10_000
    newest = _body({"at": 9, "pad": "x" * 3000})
    assert held.answer(deltas.MANNER, revisions.tag_of(bodies[0]), revisions.tag_of(newest), newest) is None
    assert held.answer(deltas.MANNER, revisions.tag_of(bodies[-1]), revisions.tag_of(newest), newest) is not None


def test_a_file_s_change_is_left_beside_it_and_given_to_a_reader_of_the_file_before(tmp_path):
    body = tmp_path / "landscape.json"
    old = {"revision": "a", "points": [{"candidate_id": str(at), "d": at / 7} for at in range(300)]}
    new = {"revision": "b", "points": [*old["points"], {"candidate_id": "new", "d": 2.0}]}
    body.write_bytes(_body(old))
    before = deltas.read_before(body)
    assert deltas.leave_beside(body, before, new, len(_body(new)))
    path = deltas.since_of(body, "a")
    said = json.loads(path.read_bytes())
    assert (said["since"], said["revision"]) == ("a", "b") and deltas.applied(old, said["delta"]) == new
    assert deltas.since_of(body, "older") is None and deltas.since_of(body, None) is None
    assert deltas.since_of(tmp_path / "another.json", "a") is None
    assert not deltas.leave_beside(body, before, old, len(_body(old))), "the same revision has no change"
    assert not deltas.leave_beside(body, b"{torn", new, 10_000) and not deltas.leave_beside(body, None, new, 10_000)


@pytest.fixture
def through_the_web():
    given = {"body": _body({"laws": [{"candidate_id": str(at), "law": "H = edges " * 6} for at in range(60)], "at": 0})}

    class Api(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_GET(self):
            code, body, tag = revisions.answer("GET", 200, given["body"], self.headers.get("If-None-Match"), self.headers.get("A-IM"))
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("ETag", tag)
            if code == deltas.STATUS:
                self.send_header(deltas.SAID, deltas.MANNER)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_args):
            pass

    api = ThreadingHTTPServer(("127.0.0.1", 0), Api)
    web = ThreadingHTTPServer(("127.0.0.1", 0), web_main.build_handler(
        api_host="127.0.0.1", api_port=api.server_address[1], bind_host="127.0.0.1", allowed_hosts=(), base_path="", report_root=None))
    for server in (api, web):
        threading.Thread(target=server.serve_forever, daemon=True).start()

    def ask(**headers):
        conn = http.client.HTTPConnection("127.0.0.1", web.server_address[1], timeout=20)
        conn.request("GET", "/api/overview/1", headers={"Host": "127.0.0.1", **headers})
        response = conn.getresponse()
        body = response.read()
        conn.close()
        return response, gzip.decompress(body) if response.getheader("Content-Encoding") == "gzip" else body

    yield given, ask
    for server in (web, api):
        server.shutdown()
        server.server_close()


def test_the_web_carries_the_question_and_the_change_and_packs_it(through_the_web):
    given, ask = through_the_web
    first, body = ask(**{"A-IM": deltas.MANNER, "Accept-Encoding": "gzip"})
    tag = first.getheader("ETag")
    assert first.status == 200 and tag
    old = json.loads(body)
    assert ask(**{"A-IM": deltas.MANNER, "If-None-Match": tag})[0].status == 304
    new = {"laws": [{**row, "state": "RUNNING"} for row in old["laws"]], "at": 1}
    given["body"] = _body(new)
    second, said = ask(**{"A-IM": deltas.MANNER, "If-None-Match": tag, "Accept-Encoding": "gzip"})
    assert second.status == deltas.STATUS and second.getheader("IM") == deltas.MANNER and second.getheader("ETag") != tag
    assert second.getheader("Content-Encoding") == "gzip" and len(said) > 1024
    assert deltas.applied(old, json.loads(said)) == new
    plain, whole = ask(**{"If-None-Match": tag})
    assert plain.status == 200 and json.loads(whole) == new, "a reader that knows no changes is given the page"
