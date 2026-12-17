from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import class_pushes, focus, push, zone_search, zoning
from graph_scale_dynamics.operations import study_design as SD

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_194_lists_its_laws_lets_every_one_climb_and_leaves_the_focus_to_the_operator():
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.decisions.engine import Policy
    from graph_scale_dynamics.scheduling import run_length_floor as F
    from graph_scale_dynamics.scheduling.campaign import validate_campaign
    design = SD.design_for(ROOT, "194")
    laws = SD.listed_laws(design, ROOT)
    assert design["law_budget"] == len(laws) == design["listed"]["laws"] == 429
    assert SD.laws_sha256(laws) == design["listed"]["laws_sha256"]
    assert SD.dex_entry(design) is None, "no dex is read in: nothing to verify before the list runs"
    assert focus.by_hand({"plan": focus.plan_for(ROOT, "194")}) and not focus.by_hand({"plan": focus.plan_for(ROOT, "193")})
    entry = design["campaigns"][0]
    spec = SD.campaign_spec(design, control.shipped_spec(), entry, 0)
    policy = Policy.from_spec(spec)
    assert validate_campaign(spec) == [] and F.armed_from(spec) == 1024 and spec["ladder"][-1] == 65536
    assert policy.blind_draw, "each start climbs on its own certified seeds, as where the rule was found"
    assert {share for _gate, share in policy.gate_shares} == {1.0} and not policy.gate_from
    assert all(policy.let_through(law["candidate_id"], gate, n) for law in laws[:40] for gate, _share in policy.gate_shares
               for n in (256, 4096, 16384)), "every gate records and none holds a law"
    assert spec["study_design"]["first_seed"] == 18, "seeds no study has used"


def test_its_laws_were_read_at_65536_by_no_study_the_rule_was_found_or_checked_on():
    listed = json.loads((READINGS / "study_194_laws.json").read_text(encoding="utf-8"))
    ids = [law["candidate_id"] for law in listed["laws"]]
    assert len(set(ids)) == len(ids) and listed["left_out"] == 309
    assert {law["part"] for law in listed["laws"]} == {"draw", "classes", "dex"}
    by_class = {}
    for law in listed["laws"]:
        if law["part"] != "draw":
            by_class.setdefault((law["part"], law["was"]["class"]), []).append(law)
    assert max(len(v) for v in by_class.values()) <= 3 and len(by_class) > 120


def test_its_criterion_was_committed_on_its_design_and_keeps_the_one_it_replaces():
    criterion = json.loads((READINGS / "study_194_criterion.json").read_text(encoding="utf-8"))
    for key in ("design", "laws"):
        assert criterion[f"{key}_sha256"] == hashlib.sha256((ROOT / criterion[key]).read_bytes()).hexdigest()
    before = criterion["replaces"]
    assert before["design_sha256"] == hashlib.sha256((ROOT / before["design"]).read_bytes()).hexdigest()
    assert json.loads((ROOT / before["criterion"]).read_text())["design_sha256"] == before["design_sha256"]
    assert set(criterion["predictions"]) == {"S1", "S2", "S3", "S4", "S5"} and "tools/study_194_reading.py" in criterion["read_on"]
    studies = {entry["id"]: entry for entry in json.loads((READINGS / "studies.json").read_text())["studies"]}
    assert studies["194"]["laws"] == 429 and studies["193"]["status"].startswith("closed at 1092")


def test_a_zone_steps_no_coupling_when_the_design_maps_no_edge():
    assert zone_search.edges_read({"plan": {"search": {}}}) is True, "a design that says nothing maps its edges"
    assert zone_search.edges_read({"plan": {"search": {"edges": False}}}) is False


def test_a_class_s_central_law_is_pushed_to_the_size_the_design_names(monkeypatch):
    monkeypatch.setattr(class_pushes, "chosen", lambda state: [
        {"class": "C1", "law": "a" * 64, "of": "5", "label": "S194-Z1-G0", "zone": 1, "reached": 0},
        {"class": "C2", "law": "b" * 64, "of": "5", "label": "S194-Z2-G0", "zone": 2, "reached": 0}])
    state = {zoning.KEY: {"done": True}, "events": [], "plan": {"search": {"class_push_to": 65536}}}
    push.add(state, "b" * 64, "5", "S194-Z2-G0", by="the operator")
    assert class_pushes.keep(state) == 2
    assert {e["law"][:1]: e.get("until") for e in push.entries(state)} == {"a": 65536, "b": 65536}
    assert class_pushes.to_of({"plan": {"search": {}}}) is None, "and to the N limit where the design names none"


def test_the_reader_names_its_five_bars_and_says_when_a_reading_is_not_yet_judged():
    from tools import study_194_reading as T
    assert T.BARS == ("S1", "S2", "S3", "S4", "S5")
    assert [T.word({"holds": h}) for h in (True, False, None)] == ["holds", "fails", "scored"]
    assert T.word({"holds": True}, False) == "holds so far"
    law, start = "a" * 64, {"reach": [30.0, 0.1], "mean_degree": [2.0, 0.0]}
    by_law = {law: {1024: {"empty": start}, 4096: {"empty": dict(start, reach=[100.0, 1.0])}, 65536: {"empty": start}}}
    held = {"by_law": by_law, "held": {law: {n: {"empty": "a line"} for n in (1024, 4096, 65536)}},
            "seconds": {(law, 65536, "empty"): 60.0}}
    found = T.s1(held, {law: {"part": "draw"}})
    assert found["holds"] is True and found["rule"]["starts"] == 1 and found["rule"]["share_spared"] == 1.0
    held["held"][law][65536]["empty"] = "dark"
    assert T.s1(held, {law: {"part": "draw"}})["holds"] is False, "one wrong of one is past 1 in 100"
    assert T.s3(held, {law: {}})["holds"] is True


def test_the_floor_is_judged_on_the_chains_run_after_the_longer_one_of_a_smaller_size_was_recorded():
    from tools import study_194_reading as T
    row = lambda n, moves, at: {"candidate_id": "a" * 64, "chain": "empty", "campaign_id": "1", "n": n, "moves": moves * n,
                                "ran": True, "recorded_utc": at, "certified": True}
    under = T.s5([row(1024, 100, "2026-12-17T10:00:00Z"), row(4096, 50, "2026-12-17T11:00:00Z")])
    assert under["holds"] is False and under["later_or_missed"] == 1
    kept = T.s5([row(1024, 100, "2026-12-17T10:00:00Z"), row(4096, 120, "2026-12-17T11:00:00Z")])
    assert kept["holds"] is True
    assert T.s5([])["holds"] is None


def test_a_bundle_is_a_progress_reading_while_a_law_is_still_going_and_is_judged_once_every_law_ended(monkeypatch):
    from tools import study_194_reading as T
    rows = [{"candidate_id": "a", "decision": {"action": "done"}, "state_reason": "ladder_complete"},
            {"candidate_id": "b", "decision": {"action": "stop"}, "state_reason": "decision engine: refused"},
            {"candidate_id": "c", "decision": {"action": "run_next"}}]
    monkeypatch.setattr(T, "table", lambda _bundle, _name: iter(rows))
    laws, held = dict.fromkeys("abc", {}), {"held": {"a": {65536: {}}, "b": {4096: {}}, "c": {4096: {}}}}
    found = T.ended(Path("x"), laws, held)
    assert (found["read"], found["ended_below"], found["open"], found["whole"]) == (1, {"decision engine: refused": 1}, 1, False)
    rows[2]["decision"]["action"] = "stop"
    assert T.ended(Path("x"), laws, held)["whole"] is True
