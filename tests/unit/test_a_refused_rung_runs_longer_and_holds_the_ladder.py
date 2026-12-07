from __future__ import annotations

import json
from dataclasses import asdict, replace

from graph_scale_dynamics.decisions import depth
from graph_scale_dynamics.decisions import gates as G
from graph_scale_dynamics.decisions.decider import decision_inputs
from graph_scale_dynamics.decisions.engine import (
    LONGER_CHAIN_CAP_FACTOR, RUN_NEXT, STOP, Policy, Rung, Seed, decide, held_at_a_refused_rung, one_shot_cap_of)
from graph_scale_dynamics.decisions.every_chain import decide_every_chain
from graph_scale_dynamics.decisions.replay import replay_matches
from graph_scale_dynamics.decisions.rungs import rung_from_entry
from graph_scale_dynamics.scaleflow import certified

POLICY = Policy()
LAW = G.unsalted_law("law-", POLICY.audit_fraction)


def _block(ends: dict, of: int = 3) -> dict:
    found = [{"refused": code} for code, k in ends.items() for _ in range(k)]
    return certified.refused_block(found, of - len(found), of)


def _seed(reason: str, units: int = 6_000_000, multiplier: int = 64) -> Seed:
    return Seed(termination=reason, work_units=units, final_multiplier=multiplier, first_chunk_units=units // 16,
                first_chunk_moves=1000, first_multiplier=4, work_budget=400_000_000_000)


def _read(n: int) -> Rung:
    return Rung(n=n, mean_degree=2.5, connected_fraction=1.0, probes={"d_s": (1.5, 0.05)}, seeds_measured=3,
                seeds=tuple(_seed("completed", multiplier=8) for _ in range(3)))


def _refused(n: int, ends: dict, *, longer: bool = False, reason: str = "ceiling") -> Rung:
    refused = sum(ends.values())
    seeds = tuple([_seed(reason) for _ in range(refused)] + [_seed("completed", multiplier=8)] * (3 - refused))
    return Rung(n=n, mean_degree=None, seeds_measured=3, seeds=seeds, longer_chain=longer, refused=_block(ends))


def _replays(rungs, decision) -> bool:
    row = json.loads(json.dumps(decision.as_dict() | {"inputs": decision_inputs(LAW, rungs, POLICY)}, default=str))
    verdict = replay_matches(dict(row, facts_json=json.dumps(decision.facts, default=str)))
    assert verdict["matches"] and verdict["same_rules"], verdict
    return True


def test_a_refused_rung_is_run_again_as_a_longer_chain_of_the_same_size_and_never_climbed_past():
    rungs = [_read(64), _refused(256, {"NOT_AT_REST": 3})]
    decision = decide(LAW, rungs, POLICY)
    assert (decision.action, decision.rule, decision.next_n, decision.priority) == (RUN_NEXT, "longer_chain", 256, 2)
    assert held_at_a_refused_rung(decision) and decision.facts["refused_rung"]["refused"] == "NOT_AT_REST"
    longer = decision.facts["longer"]
    assert longer["to_multiplier"] == LONGER_CHAIN_CAP_FACTOR * POLICY.one_shot_cap == 256
    assert longer["needs"] == 6_000_000 // 64 * 256 and longer["multiplier"] == 128
    assert "no size above it is bought until it reads" in decision.reason
    assert _replays(rungs, decision)


def test_the_longer_chain_s_budget_is_what_its_own_seeds_say_it_needs():
    rungs = [_read(64), _refused(256, {"BUDGET": 3}, reason="budget")]
    rungs[-1] = replace(rungs[-1], seeds=tuple(_seed("budget", units=900_000_000_000, multiplier=16)
                                               for _ in range(3)))
    decision = decide(LAW, rungs, POLICY)
    needs = decision.facts["longer"]
    assert needs["needs"] == 900_000_000_000 // 16 * 256 and needs["budget"] == POLICY.work_budget(256)
    assert depth.budget_scale(decision, POLICY) == needs["needs"] / needs["budget"] > 1.0
    assert depth.budget_scale(replace(decision, facts={}), POLICY) == POLICY.longer_chain_budget_scale


def test_a_rung_its_longer_chain_did_not_bring_to_rest_stops_refused_and_says_why():
    rungs = [_read(64), _refused(256, {"AT_CEILING": 3}, longer=True)]
    decision = decide(LAW, rungs, POLICY)
    assert (decision.action, decision.rule, decision.next_n) == (STOP, "refused", None)
    assert "its longer chain did not come to rest either" in decision.reason
    assert "refused" in {gate.name for gate in G.GATES} and _replays(rungs, decision)


def test_the_lowest_refused_rung_is_the_one_run_again():
    rungs = [_read(64), _refused(256, {"NOT_AT_REST": 1}), _read(1024), _refused(4096, {"BUDGET": 3})]
    decision = decide(LAW, rungs, POLICY)
    assert (decision.rule, decision.next_n) == ("longer_chain", 256)


def test_a_rung_whose_every_seed_reached_the_cap_reads_as_too_dense_and_nothing_else_changes():
    at_64 = decide(LAW, [_refused(64, {"DEGREE_CAP": 3}, reason="mean_degree_cap")], POLICY)
    assert (at_64.action, at_64.rule, at_64.next_n) == (RUN_NEXT, "base_block", 256), "below 256 the base block runs on"
    at_256 = decide(LAW, [_read(64), _refused(256, {"DEGREE_CAP": 3}, reason="mean_degree_cap")], POLICY)
    assert at_256.rule == "too_dense" or at_256.facts.get("salted") == ["too_dense"], at_256


def test_some_seeds_at_the_cap_and_others_not_read_as_no_one_graph():
    decision = decide(LAW, [_read(64), _refused(256, {"DEGREE_CAP": 1})], POLICY)
    assert (decision.action, decision.rule) == (STOP, "refused") and "reached the mean-degree cap" in decision.reason


def test_a_law_decided_chain_by_chain_is_held_at_its_refused_rung_by_the_chain_from_empty():
    chains = {"empty": [_read(64), _refused(256, {"NOT_AT_REST": 3})],
              "random": [_read(64), _read(256)]}
    decision = decide_every_chain(LAW, chains, replace(POLICY, every_chain=True))
    assert (decision.rule, decision.next_n) == ("longer_chain", 256)
    assert decision.facts["chains"] == {"empty": {"action": RUN_NEXT, "rule": "longer_chain", "next_n": 256}}


def test_an_entry_carrying_a_refusal_makes_a_refused_rung_that_replays():
    block = _block({"NOT_AT_REST": 2})
    rung = rung_from_entry(256, {"mean_degree": None, "measurement_seed_count": 3, "refused_rung": block},
                           seeds=[_seed("ceiling")] * 3)
    assert rung is not None and rung.refused == block and rung.mean_degree is None
    assert asdict(rung)["refused"] == block
    assert rung_from_entry(256, {"mean_degree": None}) is None, "an entry with no reading and no refusal is not a rung"


def test_the_cap_of_a_longer_chain_is_the_design_s_own():
    assert one_shot_cap_of({"sampling_contract": {"max_sweeps_multiplier": 32}}) == 32
    assert one_shot_cap_of({"policy": {"max_sweeps_multiplier": 16}}) == 16
    assert one_shot_cap_of({}) == 64 and Policy.from_spec({}).one_shot_cap == 64
