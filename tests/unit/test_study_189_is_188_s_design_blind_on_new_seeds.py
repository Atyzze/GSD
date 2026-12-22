from __future__ import annotations

from pathlib import Path

from graph_scale_dynamics.operations import study_design as SD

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


def _decision(law: str, decision_id: str, created: str, *, action: str = "run_next", jobs: int = 0, rule: str = "x",
              campaign: str = "5") -> dict:
    return {"campaign_id": campaign, "candidate_id": law, "decision_id": decision_id, "created_utc": created,
            "action": action, "jobs_created": jobs, "rule": rule, "at_n": 4096, "next_n": 16384}
