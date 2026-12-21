from __future__ import annotations

import json
from contextlib import contextmanager
from dataclasses import replace

from graph_scale_dynamics.decisions import depth
from graph_scale_dynamics.decisions import gates as G
from graph_scale_dynamics.decisions.decider import decision_inputs
from graph_scale_dynamics.decisions.engine import (
    RUN_NEXT, STOP, Decision, Policy, Rung, Seed, blind_draw, decide, longer_chain_scale, policy_fingerprint)
from graph_scale_dynamics.decisions.replay import replay_matches
from graph_scale_dynamics.scaleflow import certified

CLASS = Policy()
BLIND = replace(CLASS, blind_draw=True)
LAW = G.unsalted_law("law-", CLASS.audit_fraction)
N = 256


def _seed(reason: str, units: int, multiplier: int = 64) -> Seed:
    return Seed(termination=reason, work_units=units, final_multiplier=multiplier, first_chunk_units=units // 16,
                first_chunk_moves=1000, first_multiplier=4, work_budget=CLASS.work_budget(N))


def _rungs(units: int) -> list:
    read = Rung(n=64, mean_degree=2.5, connected_fraction=1.0, probes={"d_s": (1.5, 0.05)}, seeds_measured=3,
                seeds=tuple(_seed("completed", 6_000_000, 8) for _ in range(3)))
    found = [{"refused": "NOT_AT_REST"} for _ in range(3)]
    refused = Rung(n=N, mean_degree=None, seeds_measured=3, seeds=tuple(_seed("ceiling", units) for _ in range(3)),
                   refused=certified.refused_block(found, 0, 3))
    return [read, refused]


def _replays(rungs, decision, policy) -> bool:
    row = json.loads(json.dumps(decision.as_dict() | {"inputs": decision_inputs(LAW, rungs, policy)}, default=str))
    verdict = replay_matches(dict(row, facts_json=json.dumps(decision.facts, default=str)))
    assert verdict["matches"] and verdict["same_rules"], verdict
    return True


def test_a_campaign_is_the_blind_draw_by_its_design_alone():
    assert blind_draw({"study_design": {"kind": "blind", "group": "A"}}) and blind_draw({"study_design": {"group": "A"}})
    assert not blind_draw({"study_design": {"kind": "seed", "group": "N"}})
    assert not blind_draw({"study_design": {"kind": "focus", "focus": {"part": "P"}}})
    assert not blind_draw({}) and not blind_draw(None)
    assert Policy.from_spec({"study_design": {"kind": "blind"}}).blind_draw
    assert not Policy.from_spec({"study_design": {"kind": "seed"}}).blind_draw


def test_the_rule_changes_the_fingerprint_of_a_blind_policy_alone():
    assert Policy.from_spec({}) == CLASS
    assert policy_fingerprint(Policy.from_spec({"study_design": {"kind": "seed"}})) == policy_fingerprint(CLASS)
    assert policy_fingerprint(BLIND) != policy_fingerprint(CLASS)


def test_in_the_blind_draw_a_longer_chain_past_the_size_s_budget_is_not_bought():
    spent = CLASS.work_budget(N)
    classing = decide(LAW, _rungs(spent), CLASS)
    assert (classing.action, classing.rule, classing.next_n) == (RUN_NEXT, "longer_chain", N)
    priced = classing.facts["longer"]["budget_scale"]
    assert priced > 1 and depth.budget_scale(classing, CLASS) == priced
    blind = decide(LAW, _rungs(spent), BLIND)
    assert (blind.action, blind.rule, blind.next_n) == (STOP, "over_budget", None)
    assert "a longer chain at the size it is at" in blind.reason and f"{spent:,}" in blind.reason
    assert blind.facts["refused_rung"]["refused"] == "NOT_AT_REST"
    assert _replays(_rungs(spent), blind, BLIND)


def test_in_the_blind_draw_a_longer_chain_that_fits_runs_on_the_size_s_own_budget():
    cheap = CLASS.work_budget(N) // 1000
    blind = decide(LAW, _rungs(cheap), BLIND)
    assert (blind.action, blind.rule, blind.next_n) == (RUN_NEXT, "longer_chain", N)
    assert depth.budget_scale(blind, BLIND) == 1.0
    assert _replays(_rungs(cheap), blind, BLIND)


def test_no_buy_of_the_blind_draw_stretches_the_size_s_budget():
    merit = Decision(law=LAW, action=RUN_NEXT, rule="complete_rung", reason="its own reading", at_n=4096,
                     next_n=16384, priority=1, facts={"budget_scale": CLASS.merit_budget_scale})
    assert depth.budget_scale(merit, CLASS) == CLASS.merit_budget_scale > 1
    assert depth.budget_scale(merit, BLIND) == 1.0


def test_a_longer_chain_is_priced_by_one_rule_wherever_it_is_bought():
    spent = CLASS.work_budget(N)
    rung = _rungs(spent)[1]
    assert longer_chain_scale(rung, CLASS) == decide(LAW, _rungs(spent), CLASS).facts["longer"]["budget_scale"]
    assert longer_chain_scale(rung, BLIND) == 1.0
    assert longer_chain_scale(None, CLASS) == CLASS.longer_chain_budget_scale


def test_the_dex_check_buys_its_longer_chain_at_the_engine_s_price(monkeypatch):
    from graph_scale_dynamics.domain.model import CandidateState
    from graph_scale_dynamics.operations import dex_check, push_ladder

    spent = CLASS.work_budget(N)

    class Store:
        spec = {"study_design": {"kind": "seed", "group": "N"}}
        asked = {}

        def _law_state(self, campaign_id, law):
            return CandidateState.DONE.value

        def rung_of(self, campaign_id, law, n):
            return _rungs(spent)[1] if int(n) == N else None

        @contextmanager
        def one_transaction(self):
            yield

        def set_law_state(self, *args, **kwargs):
            return 1

        def enqueue_seeds(self, campaign_id, law, n, **kwargs):
            Store.asked = dict(kwargs, n=n)
            return len(kwargs.get("named") or ())

    monkeypatch.setattr(push_ladder, "_store", lambda _repo, _campaign, **_kw: Store())
    assert dex_check.buy_longer(None, "9", LAW, N, {"fcc": {"sweeps": 256, "seeds": [0, 1, 2]}}) == 3
    assert Store.asked["budget_scale"] == longer_chain_scale(_rungs(spent)[1], CLASS) > 1
    assert "work_budget" not in Store.asked and Store.asked["longer"] is True and Store.asked["starts"] == ["fcc"]
