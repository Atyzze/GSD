from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_every_campaign_193_makes_arms_the_floor_from_1024_and_192_s_arm_none():
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling import run_length_floor as F
    from graph_scale_dynamics.scheduling.campaign import validate_campaign
    for study, armed in (("193", 1024), ("192", None)):
        design = SD.design_for(ROOT, study)
        for index, entry in enumerate(design["campaigns"]):
            spec = SD.campaign_spec(design, control.shipped_spec(), entry, index)
            assert validate_campaign(spec) == [] and F.armed_from(spec) == armed, (study, index)


def _chain(law, n, start, seed, moves, **more):
    return dict({"candidate_id": law, "n": n, "chain": start, "seed": seed, "moves": moves * n, "ran": True,
                 "ended_at_cap": False, "seed_ended": "completed", "final_edges": n, "final_mean_degree": 2.0,
                 "certified": True, "held_back": False}, **more)


def test_r1_counts_a_size_run_shorter_than_a_smaller_one_and_leaves_out_what_the_floor_allows():
    from tools import study_193_reading as R
    law = "a" * 64
    held = [_chain(law, 1024, "empty", 1, 1920), _chain(law, 4096, "empty", 1, 1920)]
    assert R.r1(held)["holds"] is True
    short = held + [_chain(law, 16384, "empty", 1, 960)]
    found = R.r1(short)
    assert found["holds"] is False and found["under"][0]["n"] == 16384 and found["under"][0]["floor"] == 1920
    allowed = held + [_chain(law, 16384, "empty", 1, 960, seed_ended="budget")]
    assert R.r1(allowed)["holds"] is True, "a seed its budget ended is under its floor by the floor's own rule"
    assert R.r1([_chain(law, 256, "empty", 1, 4000)])["holds"] is None


def test_r6_counts_a_pushed_run_still_queued_at_the_bundle_while_later_work_began():
    from tools import study_193_reading as R
    study = {"campaigns": [{"campaign_id": "8", "study_design": {"kind": "focus", "group": "D"}},
                           {"campaign_id": "1", "study_design": {"kind": "blind", "group": "A"}}]}
    blind = {"job_id": "b", "campaign_id": "1", "status": "done", "created_utc": "2026-12-12T00:10:00Z",
             "started_utc": "2026-12-12T00:10:01Z", "finished_utc": "2026-12-12T00:11:00Z", "wall_seconds": 59.0}
    stuck = {"job_id": "p", "campaign_id": "8", "status": "queued", "created_utc": "2026-12-11T23:53:45Z",
             "started_utc": None, "finished_utc": None, "wall_seconds": None}
    found = R.r6([stuck, blind], study)
    assert found["holds"] is False, "a pushed seed queued for 17 minutes while the blind draw began is a wait"
    assert "1 pushed runs waited over ten minutes while a later tier began (1 of them not begun" in found["read"]
    begun = dict(stuck, status="done", started_utc="2026-12-11T23:53:50Z", finished_utc="2026-12-11T23:54:30Z",
                 wall_seconds=40.0)
    assert R.r6([begun, blind], study)["holds"] is True, "the same seed begun at once is no wait"
    alone = R.r6([stuck], study)
    assert alone["holds"] is True, "nothing of a later tier began while it waited: the fleet had nothing else to run"
