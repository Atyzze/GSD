from __future__ import annotations

import dataclasses
import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.decisions.decider import decision_inputs
from graph_scale_dynamics.decisions.engine import RUN_NEXT, STOP, Policy, Rung, decide, policy_fingerprint
from graph_scale_dynamics.decisions.replay import replay_matches
from graph_scale_dynamics.operations import study_design as SD
from graph_scale_dynamics.operations.campaign_control import shipped_spec

READINGS = Path(__file__).resolve().parents[2] / "graph_scale_dynamics" / "resources" / "readings"
LAWS = [f"{i:064x}" for i in range(300)]


def _specs(design: dict) -> dict[str, dict]:
    base = SD.without_terms(design, shipped_spec(), log=lambda *_: None)
    entry = SD.entry_of(design, 0)
    return {"blind": SD.campaign_spec(design, base, entry, 0),
            "focus": SD.campaign_spec(design, base, SD.around_the_draw(entry), 0),
            "dex": SD.campaign_spec(design, base, SD.dex_entry(design), len(design["campaigns"]))}


def _policies() -> dict[str, Policy]:
    return {name: Policy.from_spec(spec) for name, spec in _specs(SD.design_for(None, "193")).items()}


def _second_commitment() -> dict[str, Policy]:
    raw = (READINGS / "study_193_design_2.json").read_bytes()
    design = dict(json.loads(raw), sha256=hashlib.sha256(raw).hexdigest(), path="study_193_design_2.json")
    return {name: Policy.from_spec(spec) for name, spec in _specs(design).items()}


def rung(n, md=2.5, cf=1.0):
    return Rung(n=n, mean_degree=md, connected_fraction=cf, probes={}, seeds_measured=3)


def replays(law, rungs, decision, policy):
    row = json.loads(json.dumps(decision.as_dict() | {"inputs": decision_inputs(law, rungs, policy)}, default=str))
    verdict = replay_matches(dict(row, facts_json=json.dumps(decision.facts, default=str)))
    assert verdict["matches"] and verdict["same_rules"], verdict
    return True


BASE = [rung(64), rung(256), rung(1024), rung(4096)]
EMPTY = [rung(64, md=0.0), rung(256, md=0.0), rung(1024, md=0.0)]


def test_a_blind_law_that_read_nothing_through_4096_stops_there_and_no_law_is_let_through():
    blind = _policies()["blind"]
    found = [decide(law, BASE, blind) for law in LAWS]
    assert {(d.action, d.rule) for d in found} == {(STOP, "nothing_read")}
    assert all("parked at the top of the base block" in d.reason for d in found)
    before = _second_commitment()["blind"]
    assert {d.action for d in (decide(law, BASE, before) for law in LAWS)} == {RUN_NEXT}, (
        "192's gates, which the second commitment kept, recorded it below 16,384 and let every such law on")
    assert replays(LAWS[0], BASE, found[0], blind)


def test_a_law_let_past_a_gate_is_stopped_where_the_same_gate_holds_it_again():
    blind, before = _policies()["blind"], _second_commitment()["blind"]
    drawn = [law for law in (f"{i:064x}" for i in range(20000))
             if blind.let_through(law, "empty", 1024) and blind.let_through(law, "empty", 4096)]
    assert drawn, "a law drawn by the empty gate's tenth at both sizes"
    law = drawn[0]
    first = decide(law, EMPTY, blind)
    assert first.action == RUN_NEXT and first.facts["salted"] == ["empty"] and "salt_spent" not in first.facts
    still = EMPTY + [rung(4096, md=0.0)]
    spent = decide(law, still, blind)
    assert (spent.action, spent.rule) == (STOP, "empty")
    assert spent.facts["salt_spent"] == {"gate": "empty", "salted_at": 1024, "held_at": 4096}
    assert replays(law, still, spent, blind)
    again = decide(law, still, before)
    assert again.action == RUN_NEXT and "salt_spent" not in again.facts, "drawn again at the next size, as 192 was"
    grew = decide(law, EMPTY + [rung(4096, md=2.5)], blind)
    assert grew.rule != "empty", "a reading that changed one size up is no second verdict of the gate"


def test_a_gate_that_records_and_holds_nothing_back_is_never_spent():
    blind = _policies()["blind"]
    shares = tuple((gate, 1.0 if gate == "empty" else share) for gate, share in blind.gate_shares)
    recording = dataclasses.replace(blind, gate_shares=shares)
    for law in LAWS[:40]:
        found = decide(law, EMPTY + [rung(4096, md=0.0)], recording)
        assert found.rule != "empty" and "salt_spent" not in found.facts


def test_the_focus_and_the_dex_read_in_keep_the_gates_the_second_commitment_gave():
    now, before = _policies(), _second_commitment()
    assert now["blind"].let_through_once and now["blind"].acts_from("nothing_read") == 4096
    assert now["blind"].own_share("nothing_read") == 0.0
    assert not now["focus"].let_through_once and now["focus"].acts_from("nothing_read") == 16384
    assert policy_fingerprint(now["focus"]) == policy_fingerprint(before["blind"]), (
        "the focus's campaigns are built on the blind entry and take none of the blind draw's own gates")
    assert policy_fingerprint(now["dex"]) == policy_fingerprint(before["dex"]), "the dex read in as committed"


def test_a_policy_without_the_switch_keeps_its_fingerprint():
    assert policy_fingerprint(Policy(let_through_once=False)) == policy_fingerprint(Policy())
    assert policy_fingerprint(Policy(let_through_once=True)) != policy_fingerprint(Policy())
    old = _second_commitment()["blind"]
    assert not old.spends("empty", 4096), "under the let-through rule and without the switch, no let-through is spent"
    assert Policy().spends("empty", 4096), "before the let-through rule, every salt was spent after one rung"
