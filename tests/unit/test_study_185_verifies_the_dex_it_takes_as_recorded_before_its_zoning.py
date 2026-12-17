from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import focus
from graph_scale_dynamics.operations import study_design as SD

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_study_185_is_184_s_design_on_new_seeds_with_its_dex_verified_first():
    design, before = SD.design_for(ROOT, "185"), SD.design_for(ROOT, "184")
    assert len(set(design["search_seeds"])) == 4
    for other in SD.designed_studies(ROOT):
        if other not in ("185", "186"):
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    assert SD.design_for(ROOT, "186")["search_seeds"] == design["search_seeds"], "186, the proof run, draws 185's laws again"
    for same in ("ladder", "campaigns", "engine", "starts", "groups", "law_budget", "dex", "axes", "limits", "focus_plan",
                 "terms_left_out", "question"):
        assert design[same] == before[same], same
    assert "verified before it begins" in design["name"] and "one reading a zone" in design["name"]
    assert "taken as recorded" in design["decided"]["dex"] and "never an error" in design["decided"]["dex"]
    assert focus.plan_for(ROOT, "185")["search"] == focus.plan_for(ROOT, "184")["search"]
    criterion = json.loads((READINGS / "study_185_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((READINGS / "study_185_design.json").read_bytes()).hexdigest()
    assert tuple(criterion["predictions"]) == ("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9") and "tools/study_185_reading.py" in criterion["read_on"]
    said = criterion["predictions"]
    assert "every zone of the dex this folder can run" in said["P1"] and "at least 95%" in said["P1"]
    assert said["P3"].startswith("18 to 30 zones are offered") and "23 in study 184" in said["P3"]
    kept = json.loads((READINGS / "study_184_criterion.json").read_text(encoding="utf-8"))["predictions"]
    assert all(said[name] == kept[name] for name in ("P2", "P4", "P5", "P6", "P7", "P8", "P9"))
    studies = json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]
    entry = next(study for study in studies if study["id"] == "185")
    assert entry["criterion"].endswith("study_185_criterion.json") and "on build 931" in entry["notes"]
