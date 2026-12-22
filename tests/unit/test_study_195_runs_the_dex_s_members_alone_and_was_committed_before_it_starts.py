from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import focus
from graph_scale_dynamics.operations import study_design as SD

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def _specs(design):
    from graph_scale_dynamics.operations import campaign_control as control
    blind = SD.campaign_spec(design, control.shipped_spec(), design["campaigns"][0], 0)
    dex = SD.ladder_to(SD.campaign_spec(design, control.shipped_spec(), SD.dex_entry(design), 1), design, SD.verify_level(design))
    return blind, dex


def test_195_draws_no_law_blind_and_runs_the_dex_s_members_on_the_three_rules_built_for_it():
    from graph_scale_dynamics.decisions.engine import Policy
    from graph_scale_dynamics.scheduling import run_length_floor as F
    from graph_scale_dynamics.scheduling.campaign import validate_campaign
    design = SD.design_for(ROOT, "195")
    assert design["law_budget"] == 0 and [entry["kind"] for entry in design["campaigns"]] == [SD.BLIND]
    SD.lengths_agree(design)
    for spec in _specs(design):
        policy = Policy.from_spec(spec)
        assert validate_campaign(spec) == [] and spec["ladder"][-1] == 65536 and F.armed_from(spec) == 256
        assert policy.blind_draw and policy.any_start_climbs and policy.one_length_from == 1024 and policy.no_longer_past_budget
        assert {share for _gate, share in policy.gate_shares} == {1.0} and not policy.gate_from, "no gate holds a law, in the dex or out"
    blind, dex = _specs(design)
    assert not dex["study_design"].get("first_seed"), "the dex's laws run on the seeds of their record"
    assert SD.dex_entry(design)["verified_first"] is True and SD.verify_level(design) == 65536
    assert SD.dex_seeds_at_least("195") == 3 and SD.dex_floor_from("195") == 256
    assert focus.by_hand({"plan": focus.plan_for(ROOT, "195")})


def test_its_list_is_the_dex_s_754_members_beside_its_306_archived_laws():
    from graph_scale_dynamics.dsl.dsl import fingerprint
    listed = json.loads((READINGS / "study_195_laws.json").read_text(encoding="utf-8"))
    members = [law["candidate_id"] for law in listed["laws"]]
    archive = [law["candidate_id"] for law in listed["archive"]["laws"]]
    assert len(set(members)) == len(members) == 754 and len(set(archive)) == len(archive) == 306
    assert not set(members) & set(archive) and listed["from"]["laws"] == len(members) + len(archive)
    assert all(fingerprint(law["spec"]) == law["candidate_id"] for law in listed["laws"])
    assert listed["archive"]["reasons"] == {"nothing left": 185, "unread": 121}
    assert sorted({law["reason"] for law in listed["archive"]["laws"]}) == ["nothing left", "unread"]


def test_its_criterion_was_committed_on_its_design_and_list_and_names_its_reader():
    from graph_scale_dynamics.domain.science_identity import READER_FILES
    criterion = json.loads((READINGS / "study_195_criterion.json").read_text(encoding="utf-8"))
    for key in ("design", "laws"):
        assert criterion[f"{key}_sha256"] == hashlib.sha256((ROOT / criterion[key]).read_bytes()).hexdigest()
    assert set(criterion["predictions"]) == {"T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"} and set(criterion["bars"]) == {"T5", "T6"}
    from tools import study_195_reading as T
    assert set(criterion["predictions"]) == set(T.BARS)
    assert "decided.collect" in criterion["committed_before"] and "collect" in SD.design_for(ROOT, "195")["decided"]
    assert "tools/study_195_reading.py" in criterion["read_on"] and "tools/study_195_reading.py" in READER_FILES
    studies = {entry["id"]: entry for entry in json.loads((READINGS / "studies.json").read_text())["studies"]}
    assert studies["195"]["laws"] == 754 and studies["195"]["criterion"].endswith("study_195_criterion.json")


def test_an_archived_law_that_runs_fails_t2_and_a_member_that_differs_fails_t1():
    from tools import study_195_reading as T
    members, archive = {"a": {}, "b": {}}, {"z": {}}
    assert T.t2([{"candidate_id": "a"}], archive)["holds"] is True
    found = T.t2([{"candidate_id": "z"}, {"candidate_id": "z"}], archive)
    assert found["holds"] is False and found["laws"] == ["z"] and found["chains"] == 2
    check = {"laws": {"a": {"verdict": "confirmed", "sizes": [64]}, "z": {"verdict": "denied", "sizes": [64]}}}
    assert T.t1(check, members)["holds"] is True, "only a member is judged"
    check["laws"]["b"] = {"verdict": "denied", "sizes": [256]}
    assert T.t1(check, members)["holds"] is False and T.t1(check, members)["differ"] == ["b"]


def test_t5_and_t6_count_the_members_read_against_the_bars_194_set():
    from tools import study_195_reading as T
    full = {start: "dark" for start in ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")}
    held = {"held": {"a": {65536: full}, "b": {65536: dict(full, empty="refused")}, "c": {4096: {"empty": "dark"}}},
            "by_law": {"a": {4096: {"empty": {"d_s": [2.0, 0.1]}}}, "b": {65536: {"square": {"d_V": [2.1, 0.1]}}},
                       "c": {1024: {"empty": {"d_s": [2.0, 0.1]}}}}}
    members = dict.fromkeys("abc", {})
    found = T.t5(held, members, {"some_start": 2, "every_start": 1}, {"c": "decision engine: refused"})
    assert (found["holds"], found["some_start"], found["every_start"], found["below"]) == (True, 2, 1, {"c": "decision engine: refused"})
    assert T.t5(held, members, {"some_start": 2, "every_start": 2}, {})["holds"] is False
    again = T.t6(held, members, {"read_again": 2})
    assert again["holds"] is True and again["not_again"] == ["c"], "a space probe read at 1,024 alone does not count"
    assert T.t6(held, members, {"read_again": 3})["holds"] is False


def test_the_floor_bar_counts_only_a_missed_seed():
    from tools import study_195_reading as T
    row = lambda n, moves, at, **more: dict({"candidate_id": "a" * 64, "campaign_id": "1", "seed": 1, "n": n, "moves": moves * n,
                                             "recorded_utc": at, "certified": True}, **more)
    assert T.t3([row(256, 100, "2026-12-19T10:00:00Z"), row(1024, 120, "2026-12-19T11:00:00Z")], 256)["holds"] is True
    assert T.t3([row(256, 100, "2026-12-19T10:00:00Z"), row(1024, 50, "2026-12-19T11:00:00Z")], 256)["holds"] is False
    allowed = T.t3([row(256, 100, "2026-12-19T10:00:00Z"), row(1024, 50, "2026-12-19T11:00:00Z", ended_at_cap=True)], 256)
    assert allowed["holds"] is True and T.t3([], None)["holds"] is None


def test_t1_fails_on_a_member_that_differs_while_it_still_runs_and_t5_waits_for_the_whole_reading(monkeypatch):
    from graph_scale_dynamics.operations import dex_check
    from tools import study_195_reading as T
    members = {"a": {}, "b": {}}
    going = {dex_check.SO_FAR: {"a": {"n": 64, "to": 64, "differ": 0}, "z": {"n": 64, "to": 64, "differ": 2}}}
    assert T.t1(going, members)["holds"] is True and T.t1({}, members)["holds"] is None
    going[dex_check.SO_FAR]["b"] = {"n": 256, "to": 64, "differ": 1}
    found = T.t1(going, members)
    assert found["holds"] is False and found["differ"] == ["b"], "a member that differs at N=256 fails T1 before its law ends"
    assert T.COUNTED == ("T5", "T6")


def test_its_reading_judges_every_bar_of_the_criterion_it_names_and_every_one_holds():
    reading = json.loads((READINGS / "study_195_reading.json").read_text(encoding="utf-8"))
    found = reading["reading"]
    assert reading["criterion_sha256"] == hashlib.sha256((ROOT / reading["criterion"]).read_bytes()).hexdigest()
    assert reading["verdicts"] == dict.fromkeys(("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"), "holds")
    assert reading["verdicts"] == {bar: "holds" if found[bar]["holds"] else "fails" for bar in reading["verdicts"]}
    progress = found["progress"]
    assert (progress["laws"], progress["read"], sum(progress["ended_below"].values()), progress["open"]) == (754, 654, 100, 0)
    assert found["T1"]["differ"] == [] and found["T3"]["under"]["missed"] == 0 and found["T7"]["chains"] == 99403
    assert (found["T5"]["some_start"], found["T5"]["every_start"], found["T6"]["read_again"]) == (654, 404, 634)
