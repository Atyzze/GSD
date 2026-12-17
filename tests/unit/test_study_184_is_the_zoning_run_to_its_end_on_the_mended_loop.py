from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import dex_check, focus
from graph_scale_dynamics.operations import study_design as SD

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_study_184_is_183_s_design_on_new_seeds_and_takes_zones_only():
    design, before = SD.design_for(ROOT, "184"), SD.design_for(ROOT, "183")
    assert len(set(design["search_seeds"])) == 4
    for other in SD.designed_studies(ROOT):
        if other != "184":
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    for same in ("ladder", "campaigns", "engine", "starts", "groups", "law_budget", "dex", "axes", "limits", "focus_plan",
                 "terms_left_out", "question"):
        assert design[same] == before[same], same
    assert "the zoning to its end by itself" in design["name"] and "cannot run" in design["name"]
    assert "every law is run again here" in design["decided"]["dex"], "what the older dex does not allow is said"
    assert "it takes nothing" in design["decided"]["focus"]
    plan = focus.plan_for(ROOT, "184")
    assert plan["search"] == focus.plan_for(ROOT, "183")["search"] and "after_zones" not in plan["search"]
    reading_in = {"study": "184", "dex_first": True, "plan": plan,
                  "seeded": [{"bundle": "dex_183", "selected": True, "laws": {"a": {}}}]}
    assert dex_check.zones_only(reading_in), "with its dex read in, this study's focus takes zones and nothing else"
    criterion = json.loads((READINGS / "study_184_criterion.json").read_text(encoding="utf-8"))
    raw = (READINGS / "study_184_design.json").read_bytes()
    assert criterion["design_sha256"] == hashlib.sha256(raw).hexdigest()
    assert tuple(criterion["predictions"]) == ("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9")
    assert "a bundle's own files only" in criterion["read_on"] and "tools/study_184_reading.py" in criterion["read_on"]
    studies = json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]
    listed = next(entry for entry in studies if entry["id"] == "184")
    assert listed["criterion"].endswith("study_184_criterion.json") and "on build 927" in listed["notes"]
