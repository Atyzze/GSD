from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from graph_scale_dynamics.operations import dex, dex3, focus, helper_program, register
from graph_scale_dynamics.operations import landscape_page as P
from graph_scale_dynamics.research import landscape
from tests.unit.test_two_dexes_say_whether_the_landscape_changed import STARTS, _empty, _line, _row, _run, _world

ROOT = Path(__file__).resolve().parents[2]


def _file(folder: Path, name: str, specs: dict, rows: list[dict], runs: list[dict]) -> Path:
    rows = [dict(row, hosts=[], zone=1, chains=24, starts=list(STARTS), analysis_version="analysis-5.3.0") for row in rows]
    document = {"contract": dex.CONTRACT, "made_utc": "2026-12-17T00:00:00Z", "science": {"sha256": "s"}, "counts": {}, "zones": [
        {"zone": 1, "central": None, "laws": {law: {"spec": spec, "codes": [f"S1-C1-G{i}"], "role": "member"} for i, (law, spec) in enumerate(specs.items())}}]}
    found = {dex.NAME: json.dumps(document).encode("utf-8"), dex.READINGS: dex._gz(rows), dex.CHAINS: dex._gz(runs)}
    folder.mkdir(parents=True, exist_ok=True)
    return dex.archives.write(folder / f"{name}.zip", [(f"{name}/{part}", payload) for part, payload in dex3.pack(found, None).items()])


@pytest.fixture
def two(tmp_path):
    specs, rows = _world()
    runs = [_run(law, study="1") for law in specs]
    before = _file(tmp_path / "import", "dex_1_2026-12-17T00-00-00Z", specs, rows, runs)
    more = [_row(law, {start: _line() if i < 12 else _empty() for start in STARTS}, study="3") for i, law in enumerate(specs)]
    after = _file(tmp_path / "export", "dex_3_2026-12-17T01-00-00Z", specs, rows + more,
                  [dict(run, again=[{"source": "study 3's folder", "campaign_id": "1", "folder": "3"}]) for run in runs])
    return tmp_path, before, after


def test_the_command_prints_the_answer_first_and_the_laws_that_moved(two, tmp_path):
    _root, before, after = two
    done = subprocess.run([sys.executable, "-B", str(ROOT / "tools" / "landscape.py"), str(before), str(after), "--json", str(tmp_path / "made.json")],
                          capture_output=True, text=True, cwd=ROOT, check=True)
    lines = done.stdout.splitlines()
    assert lines[0].startswith("The landscape changed: ") and "12 of 40 laws read both ways at N=4,096 end differently" in lines[0]
    assert any(line.split()[:3] == ["4,096", "40", "12"] for line in lines) and any("S1-C1-G0 at N=4,096: " in line for line in lines)
    assert json.loads((tmp_path / "made.json").read_text())["verdict"]["state"] == "changed"


def test_the_comparison_runs_beside_the_page_says_how_far_it_is_and_is_kept(two, monkeypatch):
    root, before, after = two
    assert P.standing(root, before, after) == {"state": "none"}
    found = P.start(root, before, after)
    assert found["state"] in ("running", "ready")
    other = P.start(root, after, before)
    assert other["state"] in ("waiting", "running", "ready")
    ends = time.monotonic() + 60
    while P.standing(root, before, after)["state"] == "running" and time.monotonic() < ends:
        time.sleep(0.1)
    ready = P.standing(root, before, after)
    assert ready["state"] == "ready" and ready["made"]["verdict"]["state"] == "changed" and ready["made"]["took"] >= 0
    os.utime(after)
    assert P.standing(root, before, after) == {"state": "none"}, "a dex written again is compared again"


def test_the_share_and_the_time_left_come_from_the_run_itself_and_a_program_that_died_is_begun_again(two, monkeypatch):
    root, before, after = two
    on = P.folder_of(root) / f"{P.key_of(before, after)}.on.json"
    on.parent.mkdir(parents=True)
    on.write_text(json.dumps({"by": helper_program.mark(), "at": 1000.0, "share": 0.5, "what": "reading how each start ends", "usual": 30}))
    assert P.standing(root, before, after, now=1010.0) == {"state": "running", "share": 0.5, "what": "reading how each start ends", "seconds": 10.0, "left": 10.0}
    on.write_text(json.dumps({"by": helper_program.mark(), "at": 1000.0, "share": 0.0, "usual": 30}))
    early = P.standing(root, before, after, now=1006.0)
    assert (early["share"], early["left"]) == (0.2, 24.0)
    assert P.usual_seconds(root, before, after) == round(2e-6 * (before.stat().st_size + after.stat().st_size), 1)
    (on.parent / "done.json").write_text(json.dumps({"took": 50.0, "bytes": before.stat().st_size + after.stat().st_size}))
    assert P.usual_seconds(root, before, after) == 50.0, "by the bytes of the two files and the slowest one kept"
    assert P.busy(root, "another") and not P.busy(root, P.key_of(before, after))
    on.write_text(json.dumps({"by": {"pid": 2 ** 22 + 5, "host": helper_program.mark()["host"], "ticks": 1}, "at": 1000.0, "share": 0.5}))
    assert P.standing(root, before, after) == {"state": "none"}
    monkeypatch.setattr(landscape, "read", lambda *a, **k: (_ for _ in ()).throw(ValueError("an older layout")))
    with pytest.raises(ValueError):
        P.made_now(root, before, after)
    assert P.standing(root, before, after) == {"state": "failed", "why": "an older layout"} == P.start(root, before, after)


def test_the_page_is_answered_with_the_dex_read_in_and_the_last_written_unless_two_are_named(two, monkeypatch):
    root, before, after = two
    monkeypatch.setattr(focus, "load", lambda repo: {"names": {}})
    monkeypatch.setattr(P, "usual", lambda repo, folder, held: (before, after))
    P.made_now(root, before, after)
    found = P.answer(None, root / "import", root, {})
    assert (found["state"], found["before"], found["after"]) == ("ready", "dex_1_2026-12-17T00-00-00Z", "dex_3_2026-12-17T01-00-00Z")
    assert set(found["dexes"]) == {found["before"], found["after"]}
    moved = found["made"]["moved"][0]["law"]
    assert found["names"][moved] == register.shown_name(moved, None, found["made"]["codes"][moved])
    same = P.answer(None, root / "import", root, {"before": [found["after"]]})
    assert same["state"] == "none" and same["why"] == "choose two different dexes"
    with pytest.raises(ValueError, match="no dex of that name"):
        P.answer(None, root / "import", root, {"before": ["../../etc/passwd"]})
    monkeypatch.setattr(P, "usual", lambda repo, folder, held: (None, None))
    assert P.answer(None, None, None, {})["state"] == "none"
