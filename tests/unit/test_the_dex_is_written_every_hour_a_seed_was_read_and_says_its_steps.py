from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from graph_scale_dynamics.operations import dex, helper_program

ROOT = Path(__file__).resolve().parents[2]
NODE = shutil.which("node")


class _Rows:
    def __init__(self, row):
        self._row = row

    def fetchone(self):
        return self._row


class _Repo:
    def __init__(self, seeds: int):
        self.flags: dict[str, str] = {}
        self.seeds = seeds
        self.conn = self

    def execute(self, sql, _given=()):
        assert "FROM analysis_queue" in sql
        return _Rows({"c": self.seeds})

    def get_flag(self, key, default=""):
        return self.flags.get(key, default)

    def set_flag(self, key, value):
        self.flags[key] = value


@pytest.fixture
def folder(monkeypatch, tmp_path):
    from graph_scale_dynamics.operations import focus
    written: list[str] = []
    monkeypatch.setattr(focus, "load", lambda _repo: {"study": "188"})
    monkeypatch.setattr(dex, "news", lambda *_a: None)
    monkeypatch.setattr(dex, "write_folder", lambda _repo, _root, **kw: written.append(kw.get("why")) or tmp_path)
    dex._LOOKED.clear()
    return written


def test_an_hour_on_a_seed_read_since_the_last_dex_writes_a_new_one(folder, monkeypatch, tmp_path):
    repo = _Repo(seeds=40)
    monkeypatch.setattr(dex, "written", lambda _repo: {"at": 0.0, "seeds": 37})
    assert dex.EVERY_SECONDS == 3600.0, "a fixed hourly export"
    assert dex.keep(repo, tmp_path, blobs=None, now=dex.EVERY_SECONDS - 1) is None, "not before the hour"
    dex._LOOKED.clear()
    assert dex.keep(repo, tmp_path, blobs=None, now=dex.EVERY_SECONDS + 1) == tmp_path
    assert folder == ["an hour since the last, 3 seeds read since"], (
        "a seed of a law the dex already holds is reason enough: it is one more seed of that law")


def test_an_hour_with_nothing_read_writes_nothing(folder, monkeypatch, tmp_path):
    repo = _Repo(seeds=37)
    monkeypatch.setattr(dex, "written", lambda _repo: {"at": 0.0, "seeds": 37})
    assert dex.keep(repo, tmp_path, blobs=None, now=5 * dex.EVERY_SECONDS) is None and folder == []


def test_a_write_says_its_step_while_it_runs_and_nothing_once_done():
    repo = _Repo(seeds=0)
    dex._writing(repo, "archive", 1000.0, {"own": 61.5})
    found = dex.writing(repo)
    assert found["step"] == "archive" and found["index"] == 2 and found["of"] == len(dex.WRITE_STEPS)
    assert found["done"] == {"own": 61.5} and found["words"] == "the archive written and compressed"
    dex._writing(repo, None, 1000.0, {"own": 61.5, "archive": 3.0})
    assert dex.writing(repo) is None


@pytest.mark.skipif(NODE is None, reason="node is not installed")
def test_the_dex_page_draws_the_write_under_way_and_what_the_last_took():
    page = (ROOT / "graph_scale_dynamics" / "resources" / "ui" / "map.js").read_text(encoding="utf-8")
    start = page.index("    const w=(d&&d.dex)||{},c=w.counts||{},k=w.kept||{};")
    body = page[start:page.index("  function verdictText(v)")]
    script = """
const esc = v => String(v ?? ''), say = esc, num = n => String(n), dexChangesOpen = false, dexHowOpen = false;
const SYS = {clockLocal: v => String(v), duration: s => `${Math.round(s)} s`};
function draw(d) {
""" + body.replace("  function", "function", 0) + """
console.log(JSON.stringify(draw({dex: {path: '/x/export/dex_188.tar.zst', utc: 'now', counts: {laws: 3}, kept: {},
  held_back: {laws: 5, differ_count: 1, why: 'a suggestion until verified here'},
  steps: {own: 61.5, archive: 3.0, kept: 0.4},
  writing: {step: 'archive', index: 2, of: 3, words: 'the archive written and compressed', started: Date.now() / 1000 - 70}}})));
console.log(JSON.stringify(draw({dex: {path: '/x/export/dex_192.tar.zst', utc: 'now', counts: {laws: 3}, kept: {},
  steps: {own: 413, archive: 8}, parts: {'the rungs of 9 campaigns': 41, 'the laws': 12},
  writing: {step: 'own', index: 1, of: 3, words: 'read', part: 'the runs', parts_done: 4, parts_of: 11, started: Date.now() / 1000 - 300}}})));
"""
    out = subprocess.run([NODE, "-e", script], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr[-2000:]
    html, own = (json.loads(line) for line in out.stdout.splitlines()[:2])
    assert "width:12%" in own and "step 1 of 3: read (part 5 of 11), now the runs" in own, (
        "the bar moves through the first step's parts: four of eleven done of the first of three steps")
    assert "(own: the rungs of 9 campaigns 41 s, the laws 12 s)" in own, "the last write's parts said with their times"
    assert 'id=mapDexWriting data-step="archive"' in html and "step 2 of 3: the archive written and compressed" in html
    assert "300 s so far, about <b>121 s</b> left by the last one" in own, "a write says what is left by what the last one took"
    assert "70 s so far" in html and "writing the dex…" in html and "disabled" in html
    assert "it took own 62 s, archive 3 s, kept 0 s" in html
    assert "every hour when a seed was read since the last" in html
    assert "5 laws read in held back until verified here" in html and "1 read here apart from the record" in html
    failed = json.loads(subprocess.run([NODE, "-e", script.replace("writing: {step:", "failed: {at: 9e9, why: 'OSError: no room'}, w: {step:")],
                                       capture_output=True, text=True, timeout=60).stdout.splitlines()[0])
    assert "the last write of the dex failed: OSError: no room" in failed and "write the dex now" in failed


def _writer_like(children):
    import sys

    from graph_scale_dynamics.operations import dex_writer

    def start(db, root, *, blobs, why):
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)", dex_writer.MODULE])
        children.append(child)
        import threading
        threading.Thread(target=child.wait, daemon=True).start()
        return helper_program.mark(child.pid)
    return start


def test_a_write_asked_on_the_page_runs_in_a_process_of_its_own_and_a_second_waits_for_it(monkeypatch, tmp_path):
    from graph_scale_dynamics.operations import dex_writer
    from graph_scale_dynamics.services.api import focus_route
    repo = _Repo(seeds=0)
    repo.db_target = "folder"
    children: list = []
    monkeypatch.setattr(dex_writer, "start", _writer_like(children))
    try:
        first = focus_route.write_dex(repo, tmp_path, open_repo=object)
        assert first["writing"]["step"] == "own" and first["by"]["pid"] == children[0].pid, (
            "the answer comes at once; the write runs in a process of its own, named in its claim")
        second = focus_route.write_dex(repo, tmp_path, open_repo=object)
        assert second["already"] is True, "one write at a time"
        again = focus_route.write_dex(repo, tmp_path, open_repo=object, again=True)
        assert children[0].wait(15) is not None and again["by"]["pid"] == children[1].pid, (
            "stop and write again: the first process ended, a second started")
        children[1].kill()
        children[1].wait(15)
        import time
        time.sleep(0.2)
        assert dex.writing_now(repo) is None, "a write whose process is gone does not hold the button for 4 hours"
        failed = dex.write_failed(repo)
        assert "its process" in failed["why"] and "gone before it finished" in failed["why"]
    finally:
        for child in children:
            child.kill()
    stale = dict(dex.writing(repo), started=0.0, host="another-host")
    repo.flags[dex.WRITING] = json.dumps(stale)
    assert dex.writing_now(repo) is None, "a claim of another host still lapses after 4 hours"


def test_the_write_of_the_controller_does_not_stop_the_controller(monkeypatch, tmp_path):
    from graph_scale_dynamics.operations import dex_writer
    repo = _Repo(seeds=0)
    dex.claim_writing(repo)
    assert dex.writing_now(repo)["pid"] == __import__("os").getpid()
    assert not dex_writer.stop(dex.writing(repo)), "a claim held by a process that is not a dex writer is never killed"


def test_a_write_says_the_part_of_its_step_it_is_in(monkeypatch, tmp_path):
    repo = _Repo(seeds=0)
    seen: list = []

    def of_folder_and_export(_repo, **_kw):
        dex.part("the rungs of 3 campaigns")
        seen.append(dex.writing(repo)["part"])
        dex.part("the laws")
        seen.append(dict(dex.writing(repo)["parts"]))
        raise RuntimeError("stop here")

    monkeypatch.setattr(dex, "of_folder_and_export", of_folder_and_export)
    from graph_scale_dynamics.operations import focus
    monkeypatch.setattr(focus, "load", lambda _repo: {"study": "191"})
    with pytest.raises(RuntimeError):
        dex.write_folder(repo, tmp_path, blobs=None)
    assert seen[0] == "the rungs of 3 campaigns" and list(seen[1]) == ["the rungs of 3 campaigns"]
    assert dex.writing(repo) is None, "the claim ends with the write, failed or not"


def test_the_bar_knows_how_many_parts_the_first_step_has_and_a_dex_read_twice_in_a_write_is_read_once(monkeypatch,
                                                                                                    tmp_path):
    repo = _Repo(seeds=0)
    claims: list = []

    def of_folder_and_export(_repo, **_kw):
        dex.part("the rungs of 3 campaigns")
        claims.append(dex.writing(repo))
        path = tmp_path / "dex_187.tar.zst"
        path.write_bytes(b"x")
        dex.read_part(path)
        dex.read_part(path)
        raise RuntimeError("stop here")

    reads: list = []
    monkeypatch.setattr(dex, "_read_part", lambda path: reads.append(path) or {"laws": {}})
    monkeypatch.setattr(dex, "of_folder_and_export", of_folder_and_export)
    from graph_scale_dynamics.operations import focus
    monkeypatch.setattr(focus, "load", lambda _repo: {"study": "192"})
    with pytest.raises(RuntimeError):
        dex.write_folder(repo, tmp_path, blobs=None)
    assert claims[0]["parts_of"] == dex.OWN_PARTS and claims[0]["parts_done"] == 0
    assert len(reads) == 1, "a dex read in and read again for its heal is read from disk once in a write"
    dex.read_part(tmp_path / "dex_187.tar.zst")
    assert len(reads) == 2, "outside a write nothing is kept"


def _claim_naming_no_process(started: float) -> str:
    return json.dumps({"step": "own", "index": 1, "of": len(dex.WRITE_STEPS), "words": dict(dex.WRITE_STEPS)["own"],
                       "started": started, "utc": "2026-12-10T16:04:39Z", "done": {}}, sort_keys=True)


def test_a_claim_that_names_no_process_holds_no_write(monkeypatch, tmp_path):
    import time

    from graph_scale_dynamics.operations import dex_writer
    from graph_scale_dynamics.services.api import focus_route
    repo = _Repo(seeds=0)
    repo.db_target = "folder"
    repo.flags[dex.WRITING] = _claim_naming_no_process(time.time() - 3 * 3600)
    assert dex.writing_now(repo) is None, "a claim with no process to ask is not a write under way"
    failed = dex.write_failed(repo)
    assert failed["no_process"] is True and "named no process" in failed["why"] and "set aside" in failed["why"]
    assert "step 1 of 3" in failed["why"]
    children: list = []
    monkeypatch.setattr(dex_writer, "start", _writer_like(children))
    try:
        started = focus_route.write_dex(repo, tmp_path, open_repo=object)
        assert "already" not in started and started["by"]["pid"] == children[0].pid, (
            "the page's press starts a writer of its own at once")
        assert dex.writing_now(repo)["pid"] == children[0].pid and dex.write_failed(repo) is None
    finally:
        for child in children:
            child.kill()


def test_the_hourly_write_is_not_held_by_a_claim_that_names_no_process(folder, monkeypatch, tmp_path):
    repo = _Repo(seeds=40)
    now = 5 * dex.EVERY_SECONDS
    monkeypatch.setattr(dex, "written", lambda _repo: {"at": 0.0, "seeds": 37})
    repo.flags[dex.WRITING] = _claim_naming_no_process(now - 3 * 3600)
    assert dex.keep(repo, tmp_path, blobs=None, now=now) == tmp_path
    assert folder == ["an hour since the last, 3 seeds read since"]


def test_stop_and_write_again_replaces_a_claim_that_names_no_process(monkeypatch, tmp_path):
    import time

    from graph_scale_dynamics.operations import dex_writer
    from graph_scale_dynamics.services.api import focus_route
    repo = _Repo(seeds=0)
    repo.db_target = "folder"
    repo.flags[dex.WRITING] = _claim_naming_no_process(time.time() - 60)
    children: list = []
    monkeypatch.setattr(dex_writer, "start", _writer_like(children))
    try:
        again = focus_route.write_dex(repo, tmp_path, open_repo=object, again=True)
        assert again["by"]["pid"] == children[0].pid, "never 'a process this page cannot stop (pid None on None)'"
    finally:
        for child in children:
            child.kill()


def test_the_page_s_record_of_a_write_names_each_law_held_back_without_its_spec():
    held = {"laws": 2, "held": [{"law": "a" * 64, "code": "S1", "spec": {"terms": []}, "from": "dex_1", "why": "w"}] * 50}
    said = dex.held_said(held)
    assert len(said["held"]) == dex.HELD_SHOWN and "spec" not in said["held"][0] and said["held"][0]["code"] == "S1"
    assert held["held"][0]["spec"] == {"terms": []}, "the dex itself keeps the spec"
    assert dex.held_said(None) == {}


def test_a_process_that_has_only_just_started_is_asked_its_name_again(monkeypatch):
    from pathlib import Path

    from graph_scale_dynamics.operations import dex_writer
    lines = iter((b"", b"", f"python\0-m\0{dex_writer.MODULE}\0".encode()))
    monkeypatch.setattr(Path, "read_bytes", lambda _path: next(lines))
    assert dex_writer.MODULE in helper_program._command(1), "its command line reads empty for a moment while it starts"
    monkeypatch.setattr(Path, "read_bytes", lambda _path: b"")
    assert helper_program._command(1, looks=2) == ""
