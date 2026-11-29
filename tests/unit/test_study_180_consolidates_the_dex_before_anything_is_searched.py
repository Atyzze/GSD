from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import study_design as SD

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_study_180_is_179_s_draw_on_new_seeds_with_a_sync_that_is_the_check_alone():
    design, before = SD.design_for(ROOT, "180"), SD.design_for(ROOT, "179")
    assert len(set(design["search_seeds"])) == 4
    for other in SD.designed_studies(ROOT):
        if other != "180":
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    for same in ("ladder", "campaigns", "engine", "starts", "groups", "law_budget", "dex", "axes", "limits"):
        assert design[same] == before[same], same
    assert "that is the whole sync" in design["name"] and "no score is read again" in design["name"]
    assert "gathered into candidate zones and classes" in design["decided"]["dex"]
    assert SD.verify_level(design) == 4096, "a dex is read again to the base block's top"


def test_study_180_s_criterion_was_written_on_its_design_before_its_first_start():
    criterion = json.loads((READINGS / "study_180_criterion.json").read_text(encoding="utf-8"))
    raw = (READINGS / "study_180_design.json").read_bytes()
    assert criterion["design_sha256"] == hashlib.sha256(raw).hexdigest()
    assert set(criterion["predictions"]) == {"P1", "P2", "P3", "P4", "P5", "P6"}
    assert "consolidate them into far fewer candidate zones than laws" in criterion["question"]
    studies = {s["id"]: s for s in json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]}
    assert studies["180"]["criterion"].endswith("study_180_criterion.json")
