from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.domain import chain_list as CL
from graph_scale_dynamics.research import frozen_paper
from graph_scale_dynamics.scaleflow import certified
from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
from graph_scale_dynamics.scheduling import proved_starts
from graph_scale_dynamics.scheduling.job_creation import of_one_start, one_shot_policy

ROOT = Path(__file__).resolve().parents[2]
RARE = {"dsl_version": 1, "init": "empty", "terms": [{"op": "edge_count", "params": {}, "coeff": {"c0": -1.0, "scale": "one"}}],
        "dynamics": {"kind": "equilibrium", "beta": 1.0, "locality": 0.0, "sweeps": 1, "zero_temperature": True,
                     "move_mix": {"add": 0.0002, "delete": 0.9998, "swap": 0.0}}}
RISES = json.loads(json.dumps(RARE).replace("-1.0", "1.0").replace("edge_count", "degree_anchor").replace('"params": {}', '"params": {"k": 6}'))


def _spec(**limits) -> dict:
    spec = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text(encoding="utf-8"))
    return dict(spec, limits=dict(spec.get("limits") or {}, **limits), sampling_contract={
        key: value for key, value in (spec.get("sampling_contract") or {}).items() if key not in ("given_starts", "given_start")})


def _policy(spec: dict, law: dict) -> dict:
    alone = dict(one_shot_policy(_spec()), given_start=None, more_given=[{"name": "cubic", "family": "periodic_cubic_quotient", "n": 64}],
                 mean_degree_cap=16.0, max_sweeps_multiplier=8)
    return dict(of_one_start(alone, "cubic"), **proved_starts.unmoved_runs_to(spec, law, "cubic", 64))


def _moves(envelope: dict) -> int:
    return int(CL.record(envelope, "cubic")["accepted_moves"])


def test_a_run_that_has_taken_no_move_goes_on_where_the_paper_says_it_can_move():
    assert frozen_paper.untouched(RARE, "cubic", 64) is False
    before = run_one_shot(RARE, 64, 3, one_shot=_policy(_spec(), RARE))
    assert before["rung_terminal"]["reason"] == "completed" and _moves(before) == 0, "called at rest, though the law fills it"
    assert certified.refusal_of(before["rung_terminal"]) is None
    after = run_one_shot(RARE, 64, 3, one_shot=_policy(_spec(unmoved_starts_run_to=4096), RARE))
    assert _moves(after) > 0 and after["rung_terminal"]["final_multiplier"] > before["rung_terminal"]["final_multiplier"]


def test_a_start_that_cannot_move_and_a_campaign_that_does_not_ask_run_as_before():
    assert frozen_paper.untouched(RISES, "cubic", 64) is True
    assert proved_starts.unmoved_runs_to(_spec(unmoved_starts_run_to=4096), RISES, "cubic", 64) == {}
    assert proved_starts.unmoved_runs_to(_spec(), RARE, "cubic", 64) == {}
    assert proved_starts.unmoved_runs_to(_spec(unmoved_starts_run_to=4096), RARE, frozen_paper.RANDOM, 64) == {}, "the paper says nothing of a random start"
    assert proved_starts.problems({"unmoved_starts_run_to": 0}) and not proved_starts.problems({"unmoved_starts_run_to": 4096})


def test_a_start_that_never_moves_ends_at_the_length_named():
    still = dict(_policy(_spec(), RISES), unmoved_starts_run_to=64)
    ended = run_one_shot(RISES, 64, 3, one_shot=still)
    assert _moves(ended) == 0 and ended["rung_terminal"]["final_multiplier"] == 64 and certified.refusal_of(ended["rung_terminal"]) is None
