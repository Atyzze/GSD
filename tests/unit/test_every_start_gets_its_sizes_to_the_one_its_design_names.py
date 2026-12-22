from __future__ import annotations

import json
from dataclasses import replace

from graph_scale_dynamics.decisions.decider import decision_inputs
from graph_scale_dynamics.decisions.engine import RUN_NEXT, STOP, Policy, policy_fingerprint
from graph_scale_dynamics.decisions.every_chain import decide_every_chain
from graph_scale_dynamics.decisions.replay import replay_matches
from tests.unit.test_a_refused_rung_runs_longer_and_holds_the_ladder import LAW, _read, _refused

BEFORE = replace(Policy(), every_chain=True, blind_draw=True, any_start_climbs=True)
NOW = replace(BEFORE, every_start_to=4096)
MOVING, CAPPED = {"BUDGET": 1}, {"DEGREE_CAP": 3}


def _lost(n: int):
    return _refused(n, MOVING, reason="budget")


def _law(**starts):
    return {name: rungs for name, rungs in starts.items()}


def test_a_start_with_a_seed_not_at_rest_at_64_still_gets_every_size_to_4096():
    chains = _law(empty=[_read(64)], random=[_lost(64)], square=[_lost(64)], fcc=[_read(64)])
    old = decide_every_chain(LAW, dict(chains, random=[], square=[]), BEFORE)
    assert old.next_n == 256 and old.facts["starts"] == ["empty", "fcc"], "as 196 does: the two lost starts end there"
    found = decide_every_chain(LAW, chains, NOW)
    assert (found.action, found.at_n, found.next_n) == (RUN_NEXT, 64, 256) and "starts" not in found.facts, "all four go on"
    assert found.facts["starts_lost"] == {"random": 64, "square": 64}


def test_above_the_named_size_only_the_starts_at_rest_go_on():
    four = [_read(n) for n in (64, 256, 1024, 4096)]
    chains = _law(empty=four, random=[_lost(64), *four[1:]], square=[*four[:3], _lost(4096)], fcc=four)
    found = decide_every_chain(LAW, chains, NOW)
    assert (found.action, found.at_n, found.next_n, found.facts["starts"]) == (RUN_NEXT, 4096, 16384, ["empty", "random", "fcc"])


def test_the_empty_start_lost_does_not_hold_the_others_and_gets_its_sizes_too():
    chains = _law(empty=[_lost(64)], random=[_read(64)], square=[_lost(64)])
    found = decide_every_chain(LAW, chains, NOW)
    assert (found.action, found.next_n, found.facts["earned_by"]) == (RUN_NEXT, 256, "random") and "starts" not in found.facts
    none = decide_every_chain(LAW, _law(empty=[_lost(64)], random=[_lost(64)]), NOW)
    assert (none.action, none.rule, none.next_n) == (RUN_NEXT, "every_start", 256), "not one at rest: the next size is run all the same"
    top = [_lost(n) for n in (64, 256, 1024, 4096)]
    assert decide_every_chain(LAW, _law(empty=top, random=top), NOW).action == STOP


def test_a_start_that_hit_the_degree_cap_is_not_run_on():
    chains = _law(empty=[_read(64)], random=[_refused(64, CAPPED, reason="mean_degree_cap")], square=[_lost(64)])
    found = decide_every_chain(LAW, chains, NOW)
    assert found.next_n == 256 and found.facts["starts"] == ["empty", "square"]
    dense = replace(_read(64), mean_degree=NOW.dense_cap)
    assert decide_every_chain(LAW, _law(empty=[_read(64)], random=[dense], square=[_lost(64)]), NOW).facts["starts"] == ["empty", "square"]
    all_full = decide_every_chain(LAW, _law(empty=[_refused(64, CAPPED, reason="mean_degree_cap")], random=[dense]), NOW)
    assert (all_full.action, all_full.next_n) == (STOP, None)


def test_a_campaign_that_does_not_name_it_is_decided_as_before_and_a_decision_replays():
    assert policy_fingerprint(replace(NOW, every_start_to=0)) == policy_fingerprint(BEFORE) != policy_fingerprint(NOW)
    chains = _law(empty=[_read(64)], random=[_lost(64)], fcc=[_read(64)])
    decision = decide_every_chain(LAW, chains, NOW)
    inputs = decision_inputs(LAW, chains["empty"], NOW, chains={name: rungs for name, rungs in chains.items() if name != "empty"})
    row = json.loads(json.dumps(decision.as_dict() | {"inputs": inputs}, default=str))
    verdict = replay_matches(dict(row, facts_json=json.dumps(decision.facts, default=str)))
    assert verdict["matches"] and verdict["same_rules"], verdict
