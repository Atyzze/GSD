from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from graph_scale_dynamics.operations import dex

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
const esc = v => String(v ?? ''), say = esc, num = n => String(n), dexChangesOpen = false;
const SYS = {clockLocal: v => String(v), duration: s => `${Math.round(s)} s`};
function draw(d) {
""" + body.replace("  function", "function", 0) + """
console.log(JSON.stringify(draw({dex: {path: '/x/export/dex_188.tar.zst', utc: 'now', counts: {laws: 3}, kept: {},
  held_back: {laws: 5, differ_count: 1, why: 'a suggestion until verified here'},
  steps: {own: 61.5, archive: 3.0, kept: 0.4},
  writing: {step: 'archive', index: 2, of: 3, words: 'the archive written and compressed', started: Date.now() / 1000 - 70}}})));
"""
    out = subprocess.run([NODE, "-e", script], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr[-2000:]
    html = json.loads(out.stdout)
    assert 'id=mapDexWriting data-step="archive"' in html and "step 2 of 3: the archive written and compressed" in html
    assert "70 s so far" in html and "writing the dex…" in html and "disabled" in html
    assert "it took own 62 s, archive 3 s, kept 0 s" in html
    assert "every hour when a seed was read since the last" in html
    assert "5 laws read in held back until verified here" in html and "1 read here apart from the record" in html
    failed = json.loads(subprocess.run([NODE, "-e", script.replace("writing: {step:", "failed: {at: 9e9, why: 'OSError: no room'}, w: {step:")],
                                       capture_output=True, text=True, timeout=60).stdout)
    assert "the last write of the dex failed: OSError: no room" in failed and "write the dex now" in failed


def test_a_write_asked_on_the_page_runs_apart_and_a_second_waits_for_it(monkeypatch, tmp_path):
    from graph_scale_dynamics.services.api import focus_route
    repo = _Repo(seeds=0)
    began: list[str] = []
    gate = __import__("threading").Event()

    def write_folder(own, root, **kw):
        began.append(kw.get("why"))
        gate.wait(10)
        return root

    monkeypatch.setattr(dex, "write_folder", write_folder)

    class Own:
        def __enter__(self):
            return repo

        def __exit__(self, *_a):
            return False

    first = focus_route.write_dex(repo, tmp_path, open_repo=Own)
    assert first["writing"]["step"] == "own" and not first.get("already"), "the answer comes at once, the write runs on"
    second = focus_route.write_dex(repo, tmp_path, open_repo=Own)
    assert second["already"] is True, "one write at a time"
    gate.set()
    stale = dict(dex.writing(repo), started=0.0)
    repo.flags[dex.WRITING] = json.dumps(stale)
    assert dex.writing_now(repo) is None, "a write that died long ago does not hold the button"
