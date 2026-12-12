from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def _design(study: str = "193") -> dict:
    return json.loads((READINGS / f"study_{study}_design.json").read_text(encoding="utf-8"))


def test_193_is_192_s_blind_draw_on_new_laws_with_one_thing_changed_the_run_length():
    from graph_scale_dynamics.operations import study_design as SD
    design, before = _design(), _design("192")
    for same in ("axes", "starts", "engine", "starts_reading", "terms_left_out", "groups", "focus", "finds"):
        assert design[same] == before[same], same
    blind = [entry for entry in design["campaigns"] if entry["kind"] == "blind"]
    assert len(blind) == 1 and design["law_budget"] == 10000 == before["law_budget"] * 4, (
        "1071, the operator 12:27: the blind draw one campaign of 10,000 laws in place of four of 2,500")
    assert {k: v for k, v in blind[0].items() if k not in ("label", "draw_engine")} == {
        k: v for k, v in before["campaigns"][0].items() if k != "label"}, "the same grid"
    draw = blind[0]["draw_engine"]
    assert draw["gate_from"] == [["nothing_read", 4096]] and draw["let_through_once"] is True, (
        "1072, the operator 17:56: in the blind draw nothing_read acts from 4,096 and a let-through lasts one size")
    assert [[gate, 0.0 if gate == "nothing_read" else share] for gate, share in design["engine"]["gate_shares"]] == (
        draw["gate_shares"]), "no law let past nothing_read; every other gate's share as 192's"
    assert design["dex_readings"] == {"seeds_at_least": 3}, "1072: 193's dex holds no reading on fewer than three"
    search, was = design["focus_plan"]["search"], before["focus_plan"]["search"]
    assert search["second_seeds"] == 3 and was["second_seeds"] == 1, "1071: no reading on fewer than three seeds"
    assert search["six"] == {"seeds": 6, "central_from": 1024, "pushed_from": 4096}
    assert search["push_first"] == [{"law": "23b6e2e423c7", "to": 65536}], "R2's law pushed by the design"
    assert {k: v for k, v in search.items() if k not in ("second_seeds", "six", "push_first")} == {
        k: v for k, v in was.items() if k != "second_seeds"}
    assert design["ladder"]["budgets"] == before["ladder"]["budgets"] and design["ladder"]["first_seed"] == 15
    assert {k: v for k, v in design["limits"].items() if k != "run_length_floor_from"} == before["limits"]
    assert design["limits"]["run_length_floor_from"] == 1024
    earlier = {seed for path in READINGS.glob("study_*_design*.json") if not path.name.startswith("study_193_design")
               for seed in json.loads(path.read_text(encoding="utf-8")).get("search_seeds") or []}
    assert len(set(design["search_seeds"])) == 1 and not set(design["search_seeds"]) & earlier, "new laws, drawn"
    second = json.loads((READINGS / "study_193_design_2.json").read_text(encoding="utf-8"))
    assert design["search_seeds"] == second["search_seeds"], "the third commitment draws the laws the second drew"
    assert SD.verify_level(design) == 16384 and SD.dex_entry(design)["verified_first"]
    assert "dex_192_2026-12-11T23-53-06Z" in design["decided"]["dex"]
    assert "acts nowhere in 193" in design["decided"]["rest"], "decision 3: recorded only until R3 is read"
    assert "decision 4 as advised" in design["decided"]["seeds_per_law"], "1071: the operator's word of 10:24"
    first = json.loads((READINGS / "study_193_design_1.json").read_text(encoding="utf-8"))
    assert "three seeds everywhere" in first["decided"]["seeds_per_law"] and len(first["search_seeds"]) == 4, (
        "the first commitment kept as it was")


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


def test_its_criterion_was_committed_on_its_design_and_names_how_each_bar_is_read():
    criterion = json.loads((READINGS / "study_193_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((READINGS / "study_193_design.json").read_bytes()).hexdigest()
    first = json.loads((READINGS / "study_193_criterion_1.json").read_text(encoding="utf-8"))
    second = json.loads((READINGS / "study_193_criterion_2.json").read_text(encoding="utf-8"))
    assert first["design_sha256"] == hashlib.sha256((READINGS / "study_193_design_1.json").read_bytes()).hexdigest()
    assert second["design_sha256"] == hashlib.sha256((READINGS / "study_193_design_2.json").read_bytes()).hexdigest()
    assert criterion["replaces"]["design_sha256"] == second["design_sha256"] and second["committed_utc"] < criterion[
        "committed_utc"], "committed a third time, the second kept"
    assert criterion["replaces"]["before"]["design_sha256"] == first["design_sha256"] == second["replaces"][
        "design_sha256"] and first["committed_utc"] < second["committed_utc"], "and the first under it"
    assert criterion["predictions"] == dict(second["predictions"], R3=criterion["predictions"]["R3"]), (
        "every bar the second's, R3's missing doubling one build on")
    assert "scheduled at 1077" in criterion["predictions"]["R3"] and "1076" in second["predictions"]["R3"]
    assert "scored and shown, in observation" in criterion["predictions"]["R7"]
    assert set(criterion["predictions"]) == {"R1", "R2", "R3", "R4", "R5", "R6", "R7"}
    assert "tools/study_193_reading.py" in criterion["read_on"]
    studies = {entry["id"]: entry for entry in json.loads((READINGS / "studies.json").read_text())["studies"]}
    assert studies["193"]["design"].endswith("study_193_design.json")
    assert studies["193"]["criterion"].endswith("study_193_criterion.json")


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


def test_r2_reads_the_rings_as_the_budget_the_size_or_neither():
    from tools import study_193_reading as R
    law = R.RINGS + "0" * 56
    rings = lambda extra, degree: [_chain(law, R.RINGS_N, "empty", s, 1920, final_edges=R.RINGS_N + extra,
                                          final_mean_degree=degree) for s in (12, 13, 14)]
    assert R.r2(rings(10, 2.0003))["holds"] is True
    assert R.r2(rings(56, 2.0017))["holds"] is False, "192's 56.1 at 240 moves a node is the size"
    assert R.r2(rings(25, 2.0008))["holds"] is None and R.r2([])["holds"] is None


def test_r5_is_judged_only_where_the_lead_was_pressed_to_a_million():
    from tools import study_193_reading as R
    law = R.LEAD + "0" * 56
    read = lambda n, d_b: {"candidate_id": law, "n": n, "start": R.LEAD_START, "d_b": d_b}
    assert R.r5([read(262144, 2.0)])["holds"] is None
    assert R.r5([read(262144, 2.0), read(R.LEAD_N, 2.03)])["holds"] is True
    assert R.r5([read(262144, 2.0), read(R.LEAD_N, 2.2)])["holds"] is False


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
