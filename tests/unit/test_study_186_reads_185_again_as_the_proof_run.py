from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import focus, register
from graph_scale_dynamics.operations import study_design as SD
from graph_scale_dynamics.scheduling.job_creation import first_seed

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


def test_study_186_is_185_s_design_on_185_s_seeds_with_every_law_of_its_dex_run_again():
    design, was = SD.design_for(ROOT, "186"), SD.design_for(ROOT, "185")
    for same in ("search_seeds", "ladder", "campaigns", "engine", "starts", "groups", "law_budget", "dex", "axes",
                 "limits", "terms_left_out", "question", "starts_reading", "finds", "focus"):
        assert design[same] == was[same], same
    assert design["focus_plan"]["search"] == dict(was["focus_plan"]["search"], check=register.EVERY_LAW)
    assert focus.plan_for(ROOT, "186")["search"]["check"] == register.EVERY_LAW
    taken = register.mode_for(same_science=True, hosts=["here"], recorded=315, here="here", asked=register.EVERY_LAW)
    assert taken["mode"] == register.EVERY_LAW, "the same science on the same host model is still read again whole"
    base = SD.without_terms(design, json.loads(json.dumps(SURVEY)), log=lambda *_a: None)
    for index, entry in enumerate(design["campaigns"]):
        assert first_seed(SD.campaign_spec(design, base, entry, index)) == 0, entry["label"]
        assert "seed_policy" not in (SD.campaign_spec(design, base, entry, index).get("sampling_contract") or {}), (
            "tied, as every campaign before 948: no execution key moves")
    assert "settling" in design["decided"] and "187" in design["decided"]["settling"]


def test_its_criterion_was_committed_with_its_design_and_names_what_may_differ():
    criterion = json.loads((READINGS / "study_186_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((READINGS / "study_186_design.json").read_bytes()).hexdigest()
    assert tuple(criterion["predictions"]) == ("P1", "P2", "P3", "P4", "P5")
    assert "tools/study_compare.py" in criterion["read_on"] and "study_185_record.json" in criterion["read_on"]
    assert "the order the zones are taken in" in criterion["may_differ"]
    studies = json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]
    ids = [s["id"] for s in studies]
    assert ids[ids.index("185"):ids.index("187") + 1] == ["185", "186", "187"]


def test_the_criterion_it_is_read_by_is_the_third_each_committed_before_it_starts():
    from graph_scale_dynamics.research import study_compare as SC
    first = json.loads((READINGS / "study_186_criterion.json").read_text(encoding="utf-8"))
    second = json.loads((READINGS / "study_186_criterion_2.json").read_text(encoding="utf-8"))
    third = json.loads((READINGS / SC.CRITERION).read_text(encoding="utf-8"))
    assert SC.CRITERION == "study_186_criterion_3.json" and second["supersedes"].endswith("study_186_criterion.json")
    assert third["supersedes"] == ["graph_scale_dynamics/resources/readings/study_186_criterion_2.json",
                                   "graph_scale_dynamics/resources/readings/study_186_criterion.json"]
    for later in (second, third):
        assert later["design_sha256"] == first["design_sha256"]
        assert tuple(later["predictions"]) == tuple(first["predictions"])
    assert first["committed_utc"] < second["committed_utc"] < third["committed_utc"]
    assert third["predictions"]["P1"] == first["predictions"]["P1"]
    assert "12 significant digits" in third["predictions"]["P2"]
    again = json.loads((READINGS / "proof_rehearsal_2_again_judged.json").read_text(encoding="utf-8"))
    assert again["passes"] and again["jobs_to_the_bit"] == again["jobs"] == 106, (
        "every run 185 made itself comes again on 952 to the bit once each run is paired with its own record")
    control = json.loads((READINGS / "proof_rehearsal_1_control_944.json").read_text(encoding="utf-8"))
    assert control["runs_the_same_as_952"] == control["of_runs"] == 5 and control["rungs_the_same_as_952"] == 8, (
        "every run and rung rehearsal 1 found apart, build 944 reads alike: none is the overhaul's")
    assert control["largest_gap"] < 1e-14 and SC.DIGITS == 12
