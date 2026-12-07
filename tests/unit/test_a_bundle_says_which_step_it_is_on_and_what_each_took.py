from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from graph_scale_dynamics.reporting import study_bundle as B
from tests.unit.test_one_bundle_for_the_whole_study import Repo, _recorded, _report_root

ROOT = Path(__file__).resolve().parents[2]
NODE = shutil.which("node")
needs_zstd = pytest.mark.skipif(shutil.which("zstd") is None, reason="the bundle codec is zstd")


def test_the_clock_names_each_step_as_it_begins_and_keeps_what_each_took():
    now = [0.0]
    said: list[dict] = []
    clock = B.StepClock(said.append, clock=lambda: now[0])
    clock.step("parts")
    now[0] = 2.0
    clock.step("tables")
    now[0] = 92.5
    clock.step("archive")
    now[0] = 95.0
    clock.step(None)
    assert clock.seconds == {"parts": 2.0, "tables": 90.5, "archive": 2.5}
    assert [s["step"] for s in said] == ["parts", "tables", "archive", None]
    assert said[1]["index"] == 8 and said[1]["of"] == len(B.STEPS) and said[1]["words"].startswith("the tables")
    assert said[2]["done"] == [{"step": "parts", "seconds": 2.0}, {"step": "tables", "seconds": 90.5}]
    assert said[3]["index"] == said[3]["of"] and said[3]["words"] == "done"


def test_a_page_that_cannot_be_told_never_stops_the_bundle():
    def broken(_step):
        raise OSError("the database went away")

    clock = B.StepClock(broken)
    clock.step("parts")
    clock.step(None)
    assert set(clock.seconds) == {"parts"}


@needs_zstd
def test_a_bundle_reports_every_step_and_its_entry_keeps_what_each_took(tmp_path):
    base = _recorded(tmp_path / "F" / "var" / "reports")
    _report_root(base, "1")
    said: list[dict] = []
    entry = B.build(base, Repo(), ["1"], finished=["1"], on_step=said.append)
    assert [s["step"] for s in said] == [key for key, _ in B.STEPS] + [None], "every step said, in order, then done"
    assert [s["step"] for s in entry["steps"]] == [key for key, _ in B.STEPS]
    assert all(isinstance(s["seconds"], float) and s["seconds"] >= 0 for s in entry["steps"])
    index = json.loads((B.bundles_dir(base) / B.INDEX_NAME).read_text())
    assert index["bundles"][0]["steps"] == entry["steps"], "the Reports page reads each bundle's steps from its index"


@pytest.mark.skipif(NODE is None, reason="node is not installed")
def test_the_reports_page_draws_the_step_under_way_and_the_time_each_bundle_took():
    app = (ROOT / "graph_scale_dynamics" / "resources" / "ui" / "app.js").read_text(encoding="utf-8")
    live = app[app.index("function studyLiveRow(s){"):app.index("function fmtBytes(b)")]
    script = """
const esc = v => String(v ?? ''), localTimeHtml = v => String(v), liveClock = () => '12s';
const durationText = s => `${(+s).toFixed(1)} s`, QUIET_STAGES = ['bundling'];
""" + live + """
const row = studyLiveRow({quiet_report: {stage: 'bundling', stage_utc: '2026-12-06T18:40:28Z',
  study_progress: {'1': {state: 'complete', seconds: 30}}, study_layout: {},
  bundle_step: {step: 'tables', index: 8, of: 10, words: 'the tables: every law, chain, reading and decision as rows',
                utc: '2026-12-06T18:41:00Z', done: [{step: 'parts', seconds: 2.0}, {step: 'explorer', seconds: 41.0}]}}});
console.log(JSON.stringify(row));
"""
    out = subprocess.run([NODE, "-e", script], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    row = json.loads(out.stdout)
    assert 'data-step="tables"' in row and "width:70%" in row, "seven steps of ten done"
    assert "step 8 of 10: the tables: every law, chain, reading and decision as rows" in row
    assert "slowest so far explorer 41.0 s" in row
