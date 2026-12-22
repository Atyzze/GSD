from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import focus
from graph_scale_dynamics.operations import study_design as SD

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def _draw():
    from graph_scale_dynamics.operations import campaign_control as control
    design = SD.design_for(ROOT, "196")
    return design, SD.campaign_spec(design, control.shipped_spec(), SD.entry_of(design, 0), 0)


def test_196_is_193_s_draw_with_no_limit_of_laws_numbered_0_on_195_s_rules():
    from graph_scale_dynamics.decisions.engine import Policy
    from graph_scale_dynamics.scheduling import run_length_floor as F
    from graph_scale_dynamics.scheduling.campaign import validate_campaign
    design, spec = _draw()
    before = SD.design_for(ROOT, "193")
    assert design["law_budget"] is None and design["first_campaign"] == 0 and len(design["campaigns"]) == 1
    assert design["campaigns"][0]["kind"] == SD.BLIND and not design.get("groups"), "no group keeps a share of the slots"
    assert design["campaigns"][0]["grid"] == before["campaigns"][0]["grid"] and design["axes"] == before["axes"]
    assert design["starts"] == before["starts"] and design["ladder"] == dict(before["ladder"], first_seed=21)
    assert not set(design["search_seeds"]) & {seed for study in SD.designed_studies(ROOT) if study not in ("196", "197")
                                              for seed in SD.design_for(ROOT, study).get("search_seeds") or []}
    assert validate_campaign(spec) == [] and F.armed_from(spec) == 256 and spec["ladder"][-1] == 65536
    policy = Policy.from_spec(spec)
    assert policy.blind_draw and policy.any_start_climbs and policy.one_length_from == 1024 and policy.no_longer_past_budget
    assert focus.by_hand({"plan": focus.plan_for(ROOT, "196")}), "nothing but the draw and what is pressed for"


def test_one_gate_of_193_s_draw_holds_no_law_back_any_more_and_the_rest_stand():
    design, _spec = _draw()
    was = SD.design_for(ROOT, "193")["campaigns"][0]["draw_engine"]
    now = design["campaigns"][0]["draw_engine"]
    changed = {gate: (share, dict(now["gate_shares"])[gate]) for gate, share in was["gate_shares"] if dict(now["gate_shares"])[gate] != share}
    assert changed == {"starts_alike": (0.1, 1.0)}
    assert now["gate_from"] == was["gate_from"] == [["nothing_read", 4096]] and now["let_through_once"] is True
    holding = {gate for gate, share in now["gate_shares"] if share < 1.0}
    criterion = json.loads((READINGS / "study_196_criterion.json").read_text(encoding="utf-8"))
    assert holding == set(criterion["bars"]["Q6"]["gates"]), "the criterion judges every gate that holds"


def test_its_criterion_was_committed_on_its_design_and_names_its_reader():
    from graph_scale_dynamics.domain.science_identity import READER_FILES
    from tools import study_196_reading as T
    criterion = json.loads((READINGS / "study_196_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((ROOT / criterion["design"]).read_bytes()).hexdigest()
    assert set(criterion["predictions"]) == set(T.BARS) and "tools/study_196_reading.py" in READER_FILES
    census = json.loads((READINGS / "study_193_blind_census.json").read_text(encoding="utf-8"))
    assert criterion["bars"]["Q7"] == {"scoring": census["scoring"], "laws": census["laws"]}
    assert criterion["bars"]["Q8"]["before"] == census["twins_most_d"]
    studies = {entry["id"]: entry for entry in json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]}
    assert studies["196"]["criterion"].endswith("study_196_criterion.json")


def _law(number: int, *, score: int = 0, chain: str = "empty", d: float = 1.0, action: str | None = "stop") -> dict:
    return {"campaign_id": "0", "candidate_id": f"law{number}", "candidate_number": number, "regime": "equilibrium", "top_n": 4096,
            "law_score": {"score": score, "chain": chain, "d": d}, "state": "STOPPED" if action else "EXTENDING",
            "state_reason": "decision engine: nothing_read" if action else None, "decision": {"action": action}}


def test_the_draw_is_read_in_the_order_it_was_drawn_as_far_as_every_law_has_ended():
    from tools import study_196_reading as T
    study = {"campaigns": [{"campaign_id": "0", "study_design": {"kind": "blind"}}, {"campaign_id": "3", "study_design": {"kind": "focus"}}]}
    laws = [_law(3), _law(1), _law(2), _law(4, action=None), _law(5), dict(_law(6), campaign_id="3")]
    mine, ended = T.drawn(laws, study)
    assert [law["candidate_number"] for law in mine] == [1, 2, 3, 4, 5] and [law["candidate_number"] for law in ended] == [1, 2, 3]


def test_a_gate_is_wrong_where_a_law_it_stopped_or_let_through_scores():
    from tools import study_196_reading as T
    laws = [_law(1), _law(2, score=3), _law(3)]
    decision = lambda law, action, rule, **facts: {"candidate_id": law, "action": action, "rule": rule, "facts_json": json.dumps(facts)}
    held = [decision("law1", "stop", "empty"), decision("law3", "run_next", "salted", salted_from={"rule": "empty"})]
    found = T.q6(laws, held, {"empty", "too_dense"})
    assert found["holds"] is True and "empty: 1 stopped, 1 let through" in found["read"] and found["wrong"] == {}
    wrong = T.q6(laws, held + [decision("law2", "run_next", "salted", salted_from={"rule": "empty"})], {"empty", "too_dense"})
    assert wrong["holds"] is False and wrong["wrong"] == {"empty": ["law2"]}
    assert T.q6(laws, [decision("law2", "stop", "starts_alike")], {"empty"})["holds"] is None, "a gate the criterion does not hold judges nothing"


def test_a_run_that_holds_two_starts_fails_the_first_bar_and_a_plane_from_nothing_the_last():
    from tools import study_196_reading as T
    rows = [{"job_id": "a", "chain": "empty"}, {"job_id": "b", "chain": "bcc"}]
    assert T.q1(rows)["holds"] is True and T.q1([])["holds"] is None
    assert T.q1(rows + [{"job_id": "b", "chain": "fcc"}])["several"] == {"b": ["bcc", "fcc"]}
    bar = T.criterion()["bars"]["Q8"]
    from graph_scale_dynamics.research import blind_census as C
    census = lambda *laws: C.census(list(laws), ["0"])
    assert T.q8(census(_law(1, score=5, d=1.2)), bar)["holds"] is True
    assert T.q8(census(_law(1, score=5, d=1.2), _law(2, score=9, chain="random", d=2.02)), bar)["holds"] is False
    assert T.q8(census(_law(1, score=9, chain="square", d=2.0)), bar)["holds"] is True, "a lattice start that keeps its plane made none"
