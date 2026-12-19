from __future__ import annotations

import json
from dataclasses import asdict, replace
from pathlib import Path

import pytest

from graph_scale_dynamics.decisions import one_length as O
from graph_scale_dynamics.decisions.decider import decision_inputs
from graph_scale_dynamics.decisions.engine import DONE, RUN_NEXT, STOP, Decision, Policy, Rung, Seed, policy_fingerprint
from graph_scale_dynamics.decisions.every_chain import decide_every_chain
from graph_scale_dynamics.decisions.replay import replay_matches
from graph_scale_dynamics.operations import study_design

LAW = "a" * 64
OFF = replace(Policy(), every_chain=True, blind_draw=True, work_budgets=((64, 10 ** 12), (1024, 10 ** 12), (4096, 10 ** 12)))
ON = replace(OFF, one_length_from=1024)


def _rung(n: int, *lengths: int, ended: str = "completed", rate: int = 1_000_000, **more) -> Rung:
    seeds = tuple(Seed(termination=ended, final_multiplier=ran, work_units=rate * ran, first_chunk_units=rate, first_chunk_moves=1000,
                       first_multiplier=1) for ran in lengths)
    return Rung(n=n, mean_degree=2.05, connected_fraction=1.0, probes={"d_s": (1.5, 0.05)}, seeds_measured=len(seeds), seeds=seeds, **more)


def _chains(*rungs: Rung) -> dict:
    return {"empty": list(rungs), "random": list(rungs), "square": list(rungs)}


LATE = _chains(_rung(64, 64, 64, 64), _rung(256, 64, 128, 256), _rung(1024, 64, 64, 64), _rung(4096, 64, 64, 64), _rung(16384, 256, 256, 256))


def test_the_smaller_sizes_run_on_to_the_length_a_larger_one_needed_the_smallest_first():
    before = decide_every_chain(LAW, LATE, OFF)
    now = decide_every_chain(LAW, LATE, ON)
    assert (now.action, now.rule, now.at_n, now.next_n, now.priority) == (RUN_NEXT, O.ONE_LENGTH, 1024, 1024, 2)
    assert now.facts["one_length"] == {"n": 1024, "length": 256, "needed_at": 16384, "ran": [64, 64, 64], "needs": 256_000_000, "budget": 10 ** 12}
    assert now.facts["then"] == {"action": before.action, "rule": before.rule, "next_n": before.next_n}, "what waits for it"
    assert "N=16,384 came to rest only at x256 and N=1,024 was called at rest at x64: the seeds short of it go on" in now.reason
    one = _chains(_rung(64, 64), _rung(1024, 256, 256, 256), _rung(4096, 64, 64, 64), _rung(16384, 256, 256, 256))
    assert decide_every_chain(LAW, one, ON).next_n == 4096
    whole = _chains(_rung(64, 64), _rung(1024, 256, 256, 256), _rung(4096, 256, 256, 256), _rung(16384, 256, 256, 256))
    assert decide_every_chain(LAW, whole, ON) == decide_every_chain(LAW, whole, OFF), "one length: the law goes on as before"


def test_one_seed_called_at_rest_sooner_than_another_of_its_size_runs_on_too_and_a_small_size_below_the_one_named_does_not():
    chains = _chains(_rung(64, 8, 8, 8), _rung(256, 16, 16, 16), _rung(1024, 32, 64, 64))
    assert O.owed(chains, ON)["n"] == 1024
    assert O.owed(_chains(_rung(64, 8), _rung(256, 16), _rung(1024, 64, 64, 64)), ON) is None, "one size alone, its seeds alike"
    close = _chains(_rung(1024, 48, 64, 64), _rung(4096, 64, 64, 64))
    assert O.owed(close, ON) is None, "three quarters of the length is the length"


def test_a_size_refused_or_ended_by_its_budget_says_nothing_of_the_length_and_is_not_run_on():
    refused = replace(_rung(4096, 256, 256, 256), refused={"certified": 0})
    assert O.owed(_chains(_rung(1024, 64, 64, 64), refused), ON) is None
    ended = _chains(_rung(1024, 64, 64, 64, ended="budget"), _rung(4096, 64, 64, 64), _rung(16384, 256, 256, 256))
    assert O.owed(ended, ON)["n"] == 4096


def test_a_run_its_size_s_budget_does_not_hold_is_left_and_said():
    dear = _chains(_rung(1024, 64, 64, 64, rate=10 ** 10), _rung(4096, 256, 256, 256))
    now, before = decide_every_chain(LAW, dear, ON), decide_every_chain(LAW, dear, OFF)
    assert (now.action, now.rule, now.next_n) == (before.action, before.rule, before.next_n)
    assert now.facts["one_length"]["over_budget"] == {"1024": {"needs": 256 * 10 ** 10, "budget": 10 ** 12}}
    both = _chains(_rung(1024, 64, 64, 64, rate=10 ** 10), _rung(4096, 64, 64, 64), _rung(16384, 256, 256, 256))
    assert O.owed(both, ON)["n"] == 4096 and "1024" in O.owed(both, ON)["over_budget"]


def test_it_comes_before_a_larger_size_and_before_an_end_never_before_a_size_still_owed():
    def decision(action, rule, at_n, next_n):
        return Decision(law=LAW, action=action, rule=rule, reason="", at_n=at_n, next_n=next_n)
    assert O.asks(decision(RUN_NEXT, "base_block", 4096, 16384)) and O.asks(decision(DONE, "ladder_complete", 65536, None))
    assert O.asks(decision(STOP, "over_budget", 4096, None))
    assert not O.asks(decision(RUN_NEXT, "complete_rung", 4096, 4096)) and not O.asks(decision(RUN_NEXT, "longer_chain", 4096, 4096))
    assert not O.asks(decision(STOP, "refused", 4096, None))


def test_a_design_that_does_not_ask_keeps_its_rules_and_a_recorded_decision_replays():
    assert policy_fingerprint(OFF) == policy_fingerprint(replace(ON, one_length_from=0)) != policy_fingerprint(ON)
    rungs = LATE["empty"]
    made = decide_every_chain(LAW, LATE, ON)
    inputs = decision_inputs(LAW, rungs, ON, chains=LATE)
    row = json.loads(json.dumps(made.as_dict() | {"inputs": inputs}, default=str))
    verdict = replay_matches(dict(row, facts_json=json.dumps(made.facts, default=str)))
    assert verdict["matches"] and verdict["same_rules"], verdict
    assert asdict(ON)["one_length_from"] == 1024
    spec = {"engine": {"policy": {"one_length_from": 1024}}}
    assert Policy.from_spec(spec).one_length_from == 1024


def test_194_is_not_asked_and_a_design_that_asks_holds_its_larger_sizes_to_the_smaller_ones_too():
    from graph_scale_dynamics.operations import campaign_control as control
    design = study_design.design_for(Path(__file__).resolve().parents[2], "194")
    assert "one_length_from" not in json.dumps(design)
    study_design.lengths_agree(design)
    asked = dict(design, engine=dict(design["engine"], one_length_from=1024))
    for up in (4096, None):
        with pytest.raises(ValueError, match="its larger ones take the length of its smaller ones"):
            study_design.lengths_agree(dict(asked, limits=dict(design["limits"], run_length_floor_from=up)))
    both = dict(asked, limits=dict(design["limits"], run_length_floor_from=256))
    study_design.lengths_agree(both)
    for entry in design["campaigns"]:
        as_it_runs, now = (Policy.from_spec(study_design.campaign_spec(d, control.shipped_spec(), entry, 0)) for d in (design, both))
        assert (as_it_runs.one_length_from, now.one_length_from) == (0, 1024)


def test_a_floor_one_campaign_names_is_the_floor_its_campaign_runs():
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.scheduling import run_length_floor
    design = study_design.design_for(Path(__file__).resolve().parents[2], "194")
    limits = {key: value for key, value in design["limits"].items() if key != "run_length_floor_from"}
    entry = dict(design["campaigns"][0], limits={"run_length_floor_from": 256})
    named = dict(design, limits=limits, engine=dict(design["engine"], one_length_from=1024), campaigns=[entry])
    study_design.lengths_agree(named)
    spec = study_design.campaign_spec(named, control.shipped_spec(), entry, 0)
    assert run_length_floor.armed_from(spec) == 256, (
        "the outside review's check 17: at 1098 a campaign's floor passed lengths_agree and was dropped from its spec")
    plain = study_design.campaign_spec(design, control.shipped_spec(), design["campaigns"][0], 0)
    assert run_length_floor.armed_from(plain) == 1024, "a design's own floor runs as it ran"
