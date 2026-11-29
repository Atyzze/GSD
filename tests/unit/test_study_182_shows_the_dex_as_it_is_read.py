from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import focus
from graph_scale_dynamics.operations import study_design as SD

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_study_182_is_181_s_draw_on_new_seeds_read_best_first_with_its_pace_kept():
    design, before = SD.design_for(ROOT, "182"), SD.design_for(ROOT, "181")
    assert len(set(design["search_seeds"])) == 4
    for other in SD.designed_studies(ROOT):
        if other != "182":
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    for same in ("ladder", "campaigns", "engine", "starts", "groups", "law_budget", "dex", "axes", "limits"):
        assert design[same] == before[same], same
    assert "best recorded score first" in design["name"] and "the best recorded score first" in design["decided"]["dex"]
    assert "when it was bought and when it was read" in design["decided"]["zone"]
    criterion = json.loads((READINGS / "study_182_criterion.json").read_text(encoding="utf-8"))
    raw = (READINGS / "study_182_design.json").read_bytes()
    assert criterion["design_sha256"] == hashlib.sha256(raw).hexdigest()
    assert set(criterion["predictions"]) == {"P1", "P2", "P3", "P4", "P5", "P6"}
    assert "a bundle's own files only" in criterion["read_on"], "every prediction is one a bundle can be read for"
    studies = json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]
    assert studies[-1]["id"] == "182" and studies[-1]["criterion"].endswith("study_182_criterion.json")


def test_the_law_in_focus_runs_on_the_design_s_three_seeds():
    plan = focus.plan(ROOT)
    assert plan["seeds"]["times"] == 1, "the usual three (911): the second three bought nothing a search uses"
