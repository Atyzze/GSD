from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from graph_scale_dynamics.operations import focus
from graph_scale_dynamics.operations import study_design as SD
from graph_scale_dynamics.scheduling.job_creation import first_seed, seeds_of

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
PREDICTED = tuple(f"P{number}" for number in range(1, 12))
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


def test_study_187_is_185_s_design_on_seeds_from_3_with_its_dex_verified_on_the_record_s_own():
    design, control = SD.design_for(ROOT, "187"), SD.design_for(ROOT, "185")
    for other in SD.designed_studies(ROOT):
        if other not in ("187", "186"):
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    assert len(set(design["search_seeds"])) == 4
    for same in ("campaigns", "engine", "starts", "groups", "law_budget", "dex", "axes", "limits", "focus_plan",
                 "terms_left_out", "question"):
        assert design[same] == control[same], same
    assert design["ladder"] == dict(control["ladder"], first_seed=3)
    assert focus.plan_for(ROOT, "187")["search"] == focus.plan_for(ROOT, "185")["search"]
    base = SD.without_terms(design, json.loads(json.dumps(SURVEY)), log=lambda *_a: None)
    for index, entry in enumerate(design["campaigns"]):
        assert first_seed(SD.campaign_spec(design, base, entry, index)) == 3, entry["label"]
    dex = SD.campaign_spec(design, base, SD.dex_entry(design), len(design["campaigns"]))
    assert first_seed(dex) == 0 and seeds_of(dex, 3) == [0, 1, 2]
    assert first_seed(SD.campaign_spec(control, base, control["campaigns"][0], 0)) == 0
    criterion = json.loads((READINGS / "study_187_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((READINGS / "study_187_design.json").read_bytes()).hexdigest()
    assert tuple(criterion["predictions"]) == PREDICTED and "tools/study_187_reading.py" in criterion["read_on"]
    kept = json.loads((READINGS / "study_185_criterion.json").read_text(encoding="utf-8"))["predictions"]
    assert all(criterion["predictions"][name] == kept[name] for name in PREDICTED[:9])
    assert "at least 50%" in criterion["predictions"]["P11"]
    studies = json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]
    ids = [entry["id"] for entry in studies]
    entry = studies[ids.index("187")]
    assert ids[ids.index("187"):ids.index("187") + 6] == ["187", "188", "189", "190", "191", "192"] and entry["criterion"].endswith("study_187_criterion.json")


def test_a_first_seed_is_a_whole_number_from_0():
    design = SD.design_for(ROOT, "187")
    for wrong in (-1, 1.5, True, "3"):
        with pytest.raises(ValueError, match="first seed"):
            SD.first_seed_of(dict(design, ladder=dict(design["ladder"], first_seed=wrong)), design["campaigns"][0])
        with pytest.raises(ValueError, match="first seed"):
            first_seed({"study_design": {"first_seed": wrong}})
    assert first_seed(None) == 0 and first_seed({}) == 0 and seeds_of({"study_design": {"first_seed": 7}}, 2) == [7, 8]


def _zone(centre: str, edges: dict, *, dex: bool) -> dict:
    rows = [{"param": param, "sign": sign, "lo": lo, "hi": hi} for (param, sign), (lo, hi) in edges.items()]
    if dex:
        return {"zone": 9, "centre": centre, "central": {"law": centre, "label": "S184-Z9-G0"},
                "edges": {"4096": {"edges": rows, "found": len(rows)}, "16384": {"edges": [], "read": 0}}}
    return {"centre": centre, "label": "S187-Z9-G0",
            "edges": {f"{row['param']} {'+' if row['sign'] > 0 else '-'}": row for row in rows}}


def test_187_is_read_against_the_dex_186_writes_by_a_second_criterion_and_the_first_stays_as_committed():
    first = json.loads((READINGS / "study_187_criterion.json").read_text(encoding="utf-8"))
    second = json.loads((READINGS / "study_187_criterion_2.json").read_text(encoding="utf-8"))
    assert second["supersedes"] == ["graph_scale_dynamics/resources/readings/study_187_criterion.json"]
    assert second["design_sha256"] == first["design_sha256"] == hashlib.sha256(
        (READINGS / "study_187_design.json").read_bytes()).hexdigest(), "the design is the one committed"
    assert tuple(second["predictions"]) == PREDICTED
    assert all(second["predictions"][name] == first["predictions"][name] for name in PREDICTED if name != "P11")
    assert "the dex 186 writes" in second["predictions"]["P11"] and "at least 50%" in second["predictions"]["P11"]
    assert "--recorded <186's dex>" in second["read_on"]
    assert second["committed_utc"] > first["committed_utc"]
