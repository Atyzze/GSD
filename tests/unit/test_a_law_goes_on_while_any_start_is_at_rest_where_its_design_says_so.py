from __future__ import annotations

import json
from dataclasses import asdict, replace
from pathlib import Path

from graph_scale_dynamics.decisions.decider import decision_inputs
from graph_scale_dynamics.decisions.engine import RUN_NEXT, STOP, Policy, policy_fingerprint
from graph_scale_dynamics.decisions.every_chain import decide_every_chain
from graph_scale_dynamics.decisions.replay import replay_matches
from graph_scale_dynamics.operations import study_design
from tests.unit.test_a_refused_rung_runs_longer_and_holds_the_ladder import LAW, _read, _refused

ROOT = Path(__file__).resolve().parents[2]
OFF = replace(Policy(), every_chain=True, blind_draw=True)
ON = replace(OFF, any_start_climbs=True)
NO = {"NOT_AT_REST": 2}


def _law(empty, **starts):
    return {"empty": empty, **starts}


def _out(n: int):
    return _refused(n, NO, longer=True)


def test_with_empty_not_at_rest_the_starts_at_rest_run_the_next_size_and_the_others_do_not():
    both = [_read(64), _read(256)]
    chains = _law([_read(64), _out(256)], random=both, square=[_read(64)], fcc=both)
    before = decide_every_chain(LAW, chains, OFF)
    assert (before.action, before.rule, before.at_n) == (STOP, "refused", 256), "every study so far: the law stops"
    now = decide_every_chain(LAW, chains, ON)
    assert (now.action, now.at_n, now.next_n) == (RUN_NEXT, 256, 1024)
    assert now.facts["starts"] == ["random", "fcc"], "square stopped below, empty here"
    assert now.facts["empty_out_at"] == 256 and now.facts["chains"]["empty"]["action"] == STOP
    assert now.reason.startswith("the chain from random: ") and now.reason.endswith("the start from empty is out since N=256, not at rest there")


def test_random_not_at_rest_either_another_start_leads():
    chains = _law([_out(64)], random=[], square=[], fcc=[_read(64)])
    now = decide_every_chain(LAW, chains, ON)
    assert (now.action, now.next_n, now.facts["starts"], now.facts["earned_by"]) == (RUN_NEXT, 256, ["fcc"], "fcc")


def test_the_law_stops_once_no_start_is_at_rest():
    at_once = decide_every_chain(LAW, _law([_read(64), _out(256)], random=[_read(64)], fcc=[_read(64)]), ON)
    assert at_once == decide_every_chain(LAW, _law([_read(64), _out(256)], random=[_read(64)], fcc=[_read(64)]), OFF)
    later = decide_every_chain(LAW, _law([_read(64), _out(256), _out(1024)], random=[_read(64), _read(256)], fcc=[_read(64)]), ON)
    assert (later.action, later.rule, later.at_n, later.next_n) == (STOP, "refused", 1024, None)
    assert "N=1,024: no start is at rest short of the degree cap, the start from empty since N=256" in later.reason


def test_a_start_filled_up_to_the_degree_cap_goes_on_beside_another_and_never_keeps_a_law_going_alone():
    dense = [_read(64), replace(_read(256), mean_degree=ON.dense_cap)]
    alone = _law([_read(64), _out(256)], random=dense, fcc=[_read(64)])
    assert decide_every_chain(LAW, alone, ON) == decide_every_chain(LAW, alone, OFF)
    beside = decide_every_chain(LAW, _law([_read(64), _out(256)], random=dense, fcc=[_read(64), _read(256)]), ON)
    assert (beside.next_n, beside.facts["earned_by"], beside.facts["starts"]) == (1024, "fcc", ["random", "fcc"])


def test_empty_stays_out_above_the_size_it_was_not_at_rest_at_as_every_start_does():
    up = [_read(64), _read(256), _read(1024)]
    back = decide_every_chain(LAW, _law([_read(64), _out(256), _read(1024)], random=up, fcc=up), ON)
    assert (back.action, back.next_n, back.facts["empty_out_at"], back.facts["starts"]) == (RUN_NEXT, 4096, 256, ["random", "fcc"])


def test_empty_still_gets_its_second_longer_run_first_and_a_law_with_empty_at_rest_is_decided_as_before():
    rungs = [_read(64), _read(256)]
    longer = decide_every_chain(LAW, _law([_read(64), _refused(256, NO)], random=rungs, fcc=rungs), ON)
    assert (longer.rule, longer.next_n) == ("longer_chain", 256)
    for chains in (_law(rungs, random=rungs, fcc=rungs), _law(rungs, random=[_read(64)], fcc=rungs)):
        assert decide_every_chain(LAW, chains, ON) == decide_every_chain(LAW, chains, OFF)


def test_classing_is_not_touched_and_a_recorded_decision_replays():
    both = [_read(64), _read(256)]
    chains = _law([_read(64), _out(256)], random=both, fcc=both)
    assert decide_every_chain(LAW, chains, replace(ON, blind_draw=False)).rule == "refused", "a law being classed asks for every start"
    decision = decide_every_chain(LAW, chains, ON)
    inputs = decision_inputs(LAW, chains["empty"], ON, chains={name: rungs for name, rungs in chains.items() if name != "empty"})
    row = json.loads(json.dumps(decision.as_dict() | {"inputs": inputs}, default=str))
    verdict = replay_matches(dict(row, facts_json=json.dumps(decision.facts, default=str)))
    assert verdict["matches"] and verdict["same_rules"], verdict


def test_194_does_not_run_on_it_and_a_design_turns_it_on_for_its_own_study():
    from graph_scale_dynamics.operations import campaign_control as control
    design = study_design.design_for(ROOT, "194")
    assert "any_start_climbs" not in json.dumps(design)
    on = dict(design, engine=dict(design["engine"], any_start_climbs=True))
    for entry in design["campaigns"]:
        as_it_runs, asked = (Policy.from_spec(study_design.campaign_spec(d, control.shipped_spec(), entry, 0)) for d in (design, on))
        assert as_it_runs.any_start_climbs is False and asked.any_start_climbs is True
        assert policy_fingerprint(as_it_runs) == policy_fingerprint(replace(asked, any_start_climbs=False))
        assert policy_fingerprint(as_it_runs) != policy_fingerprint(asked)
