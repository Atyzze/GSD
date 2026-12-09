from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import study_design as SD
from tools import study_188_reading as R188
from tools import study_189_reading as R

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
LIVE, PARKED = "EXTENDING", "PARKED"
STUCK = "e201d210cc3c55503fb2511616cc7ab0460da809c251ea07daf88c40068f0ece"


def test_study_189_is_188_s_design_on_four_new_search_seeds_with_no_dex_at_its_start():
    design, base = SD.design_for(ROOT, "189"), SD.design_for(ROOT, "188")
    for other in SD.designed_studies(ROOT):
        if other != "189":
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    assert len(set(design["search_seeds"])) == 4 and all(0 < seed < 2 ** 63 for seed in design["search_seeds"])
    for same in ("campaigns", "engine", "starts", "groups", "law_budget", "axes", "limits", "focus_plan",
                 "terms_left_out", "ladder", "focus", "finds", "starts_reading", "question"):
        assert design[same] == base[same], same
    assert {key: value for key, value in design["dex"].items() if key != "label"} == (
        {key: value for key, value in base["dex"].items() if key != "label"}), "the dex's campaign waits for an import"
    assert [entry["kind"] for entry in design["campaigns"]] == ["blind"] * 4
    assert "the blind mapping confirmed first" in design["name"], "the old dex comes after the blind mapping"


def test_study_189_s_criterion_was_committed_on_its_design_and_names_its_reader():
    criterion = json.loads((READINGS / "study_189_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((READINGS / "study_189_design.json").read_bytes()).hexdigest()
    assert tuple(criterion["predictions"]) == R.PREDICTED and "tools/study_189_reading.py" in criterion["read_on"]
    kept = json.loads((READINGS / "study_188_criterion.json").read_text(encoding="utf-8"))["predictions"]
    for name in ("P2", "P3", "P6"):
        assert criterion["predictions"][name] == kept[name], name
    assert R.FROM_188 == ("P1", "P2", "P3", "P4", "P6") and set(R188.PREDICTED) - set(R.FROM_188) == {"P5"}
    studies = json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]
    ids = [entry["id"] for entry in studies]
    assert ids[ids.index("188") + 1] == "189" and studies[ids.index("189")]["criterion"].endswith(
        "study_189_criterion.json")


def _decision(law: str, decision_id: str, created: str, *, action: str = "run_next", jobs: int = 0, rule: str = "x",
              campaign: str = "5") -> dict:
    return {"campaign_id": campaign, "candidate_id": law, "decision_id": decision_id, "created_utc": created,
            "action": action, "jobs_created": jobs, "rule": rule, "at_n": 4096, "next_n": 16384}


def test_a_law_left_live_by_a_buy_that_made_no_work_fails_p5_as_188_s_six_did():
    laws = [{"campaign_id": "5", "candidate_id": STUCK, "state": LIVE},
            {"campaign_id": "5", "candidate_id": "b" * 64, "state": PARKED},
            {"campaign_id": "1", "candidate_id": "c" * 64, "state": LIVE}]
    decisions = [_decision(STUCK, "1", "2026-12-07T10:14:19Z", jobs=3, rule="dimension_shows"),
                 _decision(STUCK, "2", "2026-12-07T10:15:27Z", rule="dimension_shows"),
                 _decision("b" * 64, "1", "2026-12-07T10:00:00Z"),
                 _decision("c" * 64, "1", "2026-12-07T10:01:00Z", campaign="1"),
                 _decision("c" * 64, "2", "2026-12-07T10:02:00Z", jobs=3, campaign="1")]
    left = R.left_live(laws, decisions, "2026-12-07T10:26:05Z")
    assert left == [{"campaign_id": "5", "law": STUCK[:12], "rule": "dimension_shows", "at_n": 4096, "next_n": 16384,
                     "since": "2026-12-07T10:15:27Z"}], (
        "the neighbour 188's focus waited on; not the parked law, nor a live law whose last buy made work")
    assert R.p5(left)["holds"] is False and "e201d210cc3c (campaign 5" in R.p5(left)["read"]
    assert R.left_live(laws, decisions, "2026-12-07T10:20:00Z") == [], "a buy less than 10 minutes old is not judged"
    assert R.p5([])["holds"] is True


def test_queued_runs_with_none_running_fail_p7_unless_every_campaign_is_paused():
    study = {"campaigns": [{"campaign_id": "1", "status": "active", "bundle": "campaign_1_reports_x"}]}
    assert R.fleet_member(study) == "campaign_1_reports_x/25-fleet-and-host.json"
    idle = {"generated_utc": "2026-12-07T10:25:47Z", "body": {"live_compute_by_campaign": [
        {"campaign_id": "1", "queued": 74, "leased": 0}, {"campaign_id": "2", "queued": 263, "leased": 0}]}}
    found = R.fleet_now(idle, study)
    assert found == {"queued": 337, "leased": 0, "paused": False, "at": "2026-12-07T10:25:47Z"}
    assert R.p7(found)["holds"] is False and R.p7(found)["read"].startswith("337 runs queued and 0 running")
    busy = {"generated_utc": "t", "body": {"live_compute_by_campaign": [{"campaign_id": "1", "queued": 74, "leased": 8}]}}
    assert R.p7(R.fleet_now(busy, study))["holds"] is True
    assert R.p7(R.fleet_now(idle, {"campaigns": [{"campaign_id": "1", "status": "paused"}]}))["holds"] is None
    assert R.p7(None)["holds"] is None
