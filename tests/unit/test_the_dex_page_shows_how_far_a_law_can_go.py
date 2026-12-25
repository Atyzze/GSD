from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from tests.unit.test_study_203_maps_a_law_by_itself import BABE, _entry

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "tests" / "ui" / "law_edges_check.js"
UI_DIR = ROOT / "graph_scale_dynamics" / "resources" / "ui"

node = shutil.which("node")


@pytest.mark.skipif(node is None, reason="node is not installed")
def test_the_box_tells_both_edges_of_each_parameter_and_the_fastest_law(tmp_path, monkeypatch):
    from graph_scale_dynamics.operations import law_edges as E
    walked = dict(_entry(), n=64, runs=5000, done=4900, round=2, began_utc="", late_seconds=60.0, left_out=["square"])
    begun = {"law": BABE, "n": 64, "phase": E.AS_DRAWN, "asked": {BABE: {"values": {}}}, "given_up": {}, "edges": {}, "best": None, "word": None, "runs": 64, "done": 3}
    monkeypatch.setattr(E, "asked", lambda _repo: True)

    def given(*entries) -> dict:
        monkeypatch.setattr(E, "document", lambda _repo: {"contract": E.CONTRACT, "laws": {str(at): entry for at, entry in enumerate(entries)}})
        return json.loads(json.dumps(E.shown(None)))
    answers = {"walked": {"given": given(walked), "says": ["at N=64: a flat closed sheet, 99% of its seeds", "Done; 2 laws tried, 4,900 of 5,000 runs in", "induced squares between -7.6 and -7.8 then ends as a web -6 between -5.3 and -5.1 then not there in time",
                                                           "square overlap between 0.8 and 0.77 then ends as a web 1 between 1.2 and 1.24", "degree anchor between 1.2 and 1.1 then ends as a web 5 held as far as tried, 20", "locality it begins there 0", "Fastest so far:", "swaps 0.5: 6,000,000 sweeps",
                                                           "30,000,000 sweeps as drawn, 5 times sooner"]},
               "begun": {"given": given(begun), "says": ["its own seeds run first", "Now: as drawn; 1 laws tried, 3 of 64 runs in"]}, "empty": {"given": given(), "says": ["put a law's file into the import folder"]},
               "not_asked": {"given": {"asked": False, "laws": []}, "says": [], "hidden": True}}
    (tmp_path / "answers.json").write_text(json.dumps(answers))
    result = subprocess.run([node, str(CHECK), str(UI_DIR), str(tmp_path / "answers.json"), str(tmp_path / "box")], capture_output=True, text=True, timeout=180)
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    assert result.returncode == 0 and result.stdout.strip().endswith("OK"), result.stdout[-4000:] + result.stderr[-2000:]
