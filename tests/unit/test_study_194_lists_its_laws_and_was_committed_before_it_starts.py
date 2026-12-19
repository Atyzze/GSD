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
    assert design["law_budget"] == len(laws) == design["listed"]["laws"] == 350
    assert SD.laws_sha256(laws) == design["listed"]["laws_sha256"]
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


def test_every_law_of_the_dex_runs_again_to_65536_each_start_on_its_own_certified_seeds():
    from graph_scale_dynamics.decisions.engine import Policy
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import register
    from graph_scale_dynamics.scheduling import run_length_floor as F
    from graph_scale_dynamics.scheduling.campaign import validate_campaign
    design = SD.design_for(ROOT, "194")
    entry, state = SD.dex_entry(design), {"plan": focus.plan_for(ROOT, "194")}
    assert entry["verified_first"] is True and SD.verify_level(design) == 65536
    asked = zone_search.planned(state, "check", None)
    taken = register.mode_for(same_science=True, hosts=["here"], here="here", recorded=700, asked=asked)
    assert taken["mode"] == register.EVERY_LAW, "a dex of the same science on the same host is not taken as recorded"
    spec = SD.ladder_to(SD.campaign_spec(design, control.shipped_spec(), entry, 1), design, 65536)
    policy = Policy.from_spec(spec)
    assert validate_campaign(spec) == [] and F.armed_from(spec) == 1024 and spec["ladder"][-1] == 65536
    assert policy.blind_draw, "one start not at rest no longer refuses the size for the seven others"
    assert {share for _gate, share in policy.gate_shares} == {1.0} and not policy.gate_from
    assert not spec["study_design"].get("first_seed"), "its laws run on the seeds of their record"
    assert SD.dex_seeds_at_least("194") == 3 and SD.dex_floor_from("194") == 1024 and SD.dex_floor_from("193") == 0


def test_its_laws_were_read_at_65536_by_no_study_the_rule_was_found_or_checked_on():
    listed = json.loads((READINGS / "study_194_laws.json").read_text(encoding="utf-8"))
    ids = [law["candidate_id"] for law in listed["laws"]]
    assert len(set(ids)) == len(ids) and listed["left_out"] == 309
    assert {law["part"] for law in listed["laws"]} == {"draw", "classes"}
    dex = listed["dex"]
    assert dex["laws"] == 710 and len(dex["not_read_at_65536"]) == dex["laws"] - dex["read_at_65536"] == 488
    assert not set(ids) & set(dex["not_read_at_65536"]), "no law runs twice, in the list and as a law of the dex"
    before = {law["candidate_id"] for law in json.loads((READINGS / "study_194_laws_2.json").read_text(encoding="utf-8"))["laws"]
              if law["part"] != "dex"}
    assert set(ids) == before, "1092's list without the laws it had taken from the dex"
    by_class = {}
    for law in listed["laws"]:
        if law["part"] != "draw":
            by_class.setdefault((law["part"], law["was"]["class"]), []).append(law)
    assert max(len(v) for v in by_class.values()) <= 3 and len(by_class) > 90


def test_its_criterion_was_committed_on_its_design_and_keeps_the_one_it_replaces():
    criterion = json.loads((READINGS / "study_194_criterion.json").read_text(encoding="utf-8"))
    for key in ("design", "laws"):
        assert criterion[f"{key}_sha256"] == hashlib.sha256((ROOT / criterion[key]).read_bytes()).hexdigest()
    before = criterion["replaces"]
    assert before["design_sha256"] == hashlib.sha256((ROOT / before["design"]).read_bytes()).hexdigest()
    earlier = json.loads((ROOT / before["criterion"]).read_text())
    assert earlier["design_sha256"] == before["design_sha256"] and earlier["laws_sha256"] == before["laws_sha256"]
    for key in ("S2", "S3", "S4", "S5"):
        assert criterion["predictions"][key] == earlier["predictions"][key]
    assert "a start with one word at 1,024 and 4,096, other than another, has it at 65,536" in criterion["predictions"]["S1"]
    assert set(criterion["predictions"]) == {"S1", "S2", "S3", "S4", "S5", "S6", "S7"}
    assert "tools/study_194_reading.py" in criterion["read_on"]
    studies = {entry["id"]: entry for entry in json.loads((READINGS / "studies.json").read_text())["studies"]}
    assert studies["194"]["laws"] == 1060 and studies["193"]["status"].startswith("closed at 1092")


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


def test_the_dex_holds_where_no_law_differs_and_is_read_whole_where_three_in_four_reach_65536():
    from tools import study_194_reading as T
    laws = {"a": {"verdict": "confirmed", "sizes": [64, 256]}, "b": {"verdict": "confirmed", "sizes": [64, 65536]},
            "c": {"verdict": "unmatched", "sizes": []}}
    found = T.s6({"laws": laws})
    assert found["holds"] is True and found["matched_to"] == {"256": 1, "65536": 1} and found["unmatched"] == 1
    assert T.s6({"laws": dict(laws, d={"verdict": "denied", "sizes": [64]})})["holds"] is False and T.s6({})["holds"] is None
    words = {law: {65536: {"empty": "dark", "given": "refused"}} for law in "abc"}
    held = {"seeded": set("abcd"), "held": dict(words, d={4096: {"empty": "dark"}})}
    assert T.s7(held)["holds"] is True and T.s7(held)["missing"] == ["d"]
    held["held"]["c"] = {65536: {"empty": "refused"}}
    assert T.s7(held)["holds"] is False and T.s7({"seeded": set(), "held": {}})["holds"] is None
    every = T.with_the_dex({"a": {"part": "dex"}}, {"a", "z"})
    assert every["a"]["part"] == "dex" and every["z"]["part"] == T.READ_BEFORE, "a law read at 65,536 before is not in S1"


def test_the_reader_names_its_bars_and_says_when_a_reading_is_not_yet_judged():
    from tools import study_194_reading as T
    assert T.BARS == ("S1", "S2", "S3", "S4", "S5", "S6", "S7")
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


def test_the_skip_rule_is_reported_by_regime_beside_its_one_verdict():
    from tools import study_194_reading as T
    start = {"reach": [30.0, 0.1], "mean_degree": [2.0, 0.0]}
    laws = {"z" * 64: {"part": "draw"}, "f" * 64: {"part": "draw"}}
    by_law = {law: {n: {"empty": start} for n in (1024, 4096, 65536)} for law in laws}
    held = {"by_law": by_law, "held": {law: {n: {"empty": "dark"} for n in (1024, 4096, 65536)} for law in laws},
            "specs": {"z" * 64: {"dynamics": {"zero_temperature": True}}, "f" * 64: {"dynamics": {"beta": 1.0}}}}
    held["held"]["f" * 64][65536]["empty"] = "a line"
    found = T.s1(held, laws)
    assert found["holds"] is False and found["rule"]["wrong"] == 1
    assert {kind: (one["wrong"], one["starts"]) for kind, one in found["regimes"].items()} == {
        T.ZERO: (0, 1), T.FINITE: (1, 1)}
    assert "zero temperature 0 of 1; finite temperature 1 of 1" in found["read"]
    assert T.regime(None) == T.NO_SPEC


def test_the_degree_predictor_is_scored_on_laws_of_degrees_alone_at_a_finite_temperature():
    from graph_scale_dynamics.research import degree_prediction as DP
    from tools import study_194_reading as T
    spec = {"dynamics": {"beta": 1.0}, "terms": [{"op": "degree_square_sum", "coeff": {"c0": 0.5, "scale": "one"}, "params": {}}]}
    zero = dict(spec, dynamics={"zero_temperature": True})
    other = dict(spec, terms=[{"op": "triangle_count", "coeff": {"c0": 1.0, "scale": "one"}, "params": {}}])
    at = {n: DP.predicted_mean_degree(spec, n, 32.0)["mean_degree"] for n in (1024, 4096)}
    by_law = {law: {n: {"empty": {"mean_degree": [at[n], 0.0]}} for n in at} for law in "abc"}
    by_law["a"][4096]["empty"]["mean_degree"] = [at[4096] + 0.2, 0.0]
    found = T.degree_predictor({"specs": {"a": spec, "b": zero, "c": other}, "by_law": by_law})
    assert (found["within"], found["of"], found["laws"]) == (1, 2, 1) and found["holds"] is None
    assert abs(found["worst"] - 0.2) < 1e-6
    assert T.degree_predictor({"specs": {}, "by_law": {}})["of"] == 0
