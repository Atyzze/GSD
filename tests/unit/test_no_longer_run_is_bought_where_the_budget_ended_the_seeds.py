from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest

from graph_scale_dynamics.decisions.decider import decision_inputs
from graph_scale_dynamics.decisions.engine import RUN_NEXT, STOP, Policy, Rung, Seed, decide, policy_fingerprint
from graph_scale_dynamics.decisions.every_chain import decide_every_chain
from graph_scale_dynamics.decisions.replay import replay_matches
from graph_scale_dynamics.operations import campaign_control as control
from graph_scale_dynamics.operations import study_design
from graph_scale_dynamics.scaleflow import certified

ROOT = Path(__file__).resolve().parents[2]
LAW = "c1" * 32
OFF = Policy(blind_draw=True, every_chain=True)
ON = replace(OFF, no_longer_past_budget=True)


def _seed(reason: str) -> Seed:
    return Seed(termination=reason, work_units=6_000_000, final_multiplier=16, first_chunk_units=400_000, first_chunk_moves=1000,
                first_multiplier=4, work_budget=400_000_000_000)


def _read(n: int) -> Rung:
    return Rung(n=n, mean_degree=2.5, connected_fraction=1.0, probes={"d_s": (1.5, 0.05)}, seeds_measured=3, seeds=(_seed("completed"),) * 3)


def _refused(n: int, *seeds: tuple[str, str | None]) -> Rung:
    codes = [code for _reason, code in seeds if code]
    return Rung(n=n, mean_degree=None, seeds_measured=3, seeds=tuple(_seed(reason) for reason, _code in seeds),
                refused=certified.refused_block([{"refused": code} for code in codes], 3 - len(codes), 3))


ITS_ROOM, STILL_MOVING, WHOLE_LENGTH = ("budget", "BUDGET"), ("budget", "NOT_AT_REST"), ("ceiling", "AT_CEILING")
AT_REST, ANOTHER_START_CUT = ("completed", None), ("budget", None)


@pytest.mark.parametrize("seeds, cut", [((ITS_ROOM,) * 3, 3), ((STILL_MOVING,) * 3, 3), ((ITS_ROOM, WHOLE_LENGTH, AT_REST), 1),
                                        ((ITS_ROOM, ANOTHER_START_CUT, ANOTHER_START_CUT), 1)])
def test_a_size_whose_seeds_ended_at_their_budget_is_parked_and_not_run_longer(seeds, cut):
    rungs = [_read(64), _refused(256, *seeds)]
    assert (decide(LAW, rungs, OFF).action, decide(LAW, rungs, OFF).rule) == (RUN_NEXT, "longer_chain")
    held = decide(LAW, rungs, ON)
    assert (held.action, held.rule, held.next_n) == (STOP, "refused", None) and held.facts["cut"] == {"seeds": cut, "of": 3}
    assert "ended by the size's budget in work and not by" in held.reason


@pytest.mark.parametrize("seeds", [(WHOLE_LENGTH,) * 3, (WHOLE_LENGTH, ANOTHER_START_CUT, AT_REST)])
def test_a_size_that_ran_its_whole_length_is_still_run_longer(seeds):
    rungs = [_read(64), _refused(256, *seeds)]
    assert decide(LAW, rungs, ON) == decide(LAW, rungs, OFF) and decide(LAW, rungs, ON).rule == "longer_chain"


def test_a_study_that_gives_its_longer_runs_a_larger_budget_is_not_touched():
    rungs, off = [_read(64), _refused(256, *(ITS_ROOM,) * 3)], replace(OFF, blind_draw=False)
    assert decide(LAW, rungs, replace(off, no_longer_past_budget=True)) == decide(LAW, rungs, off)


def test_the_law_goes_on_from_another_start_where_its_design_says_so():
    both = [_read(64), _read(256)]
    chains = {"empty": [_read(64), _refused(256, *(ITS_ROOM,) * 3)], "random": both, "fcc": both}
    found = decide_every_chain(LAW, chains, replace(ON, any_start_climbs=True))
    assert (found.action, found.next_n, found.facts["empty_out_at"], found.facts["starts"]) == (RUN_NEXT, 1024, 256, ["random", "fcc"])
    assert decide_every_chain(LAW, chains, ON).rule == "refused"


def test_a_recorded_decision_replays_and_only_a_design_that_asks_runs_on_it():
    rungs = [_read(64), _refused(256, *(ITS_ROOM,) * 3)]
    decision = decide(LAW, rungs, ON)
    row = json.loads(json.dumps(decision.as_dict() | {"inputs": decision_inputs(LAW, rungs, ON)}, default=str))
    verdict = replay_matches(dict(row, facts_json=json.dumps(decision.facts, default=str)))
    assert verdict["matches"] and verdict["same_rules"], verdict
    design = study_design.design_for(ROOT, "194")
    asked = dict(design, engine=dict(design["engine"], no_longer_past_budget=True))
    for entry in design["campaigns"]:
        was, now = (Policy.from_spec(study_design.campaign_spec(d, control.shipped_spec(), entry, 0)) for d in (design, asked))
        assert (was.no_longer_past_budget, now.no_longer_past_budget) == (False, True)
        assert policy_fingerprint(was) == policy_fingerprint(replace(now, no_longer_past_budget=False)) != policy_fingerprint(now)
