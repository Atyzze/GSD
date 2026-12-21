from __future__ import annotations

import json
from pathlib import Path

import pytest

from graph_scale_dynamics.scaleflow import equilibration as eq
from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
from graph_scale_dynamics.scaleflow.probes import bucket_for_rung
from graph_scale_dynamics.scheduling.job_creation import one_shot_policy

ROOT = Path(__file__).resolve().parents[2]


def _term(op, c0, **params):
    return {"op": op, "params": params, "coeff": {"c0": c0, "scale": "one"}}


COLD = {"dsl_version": 1, "init": "empty",
        "terms": [_term("degree_anchor", 1.0, k=3), _term("triangle_count", -0.5)],
        "dynamics": {"kind": "equilibrium", "beta": 1.0, "sweeps": 30, "zero_temperature": True,
                     "move_mix": {"add": 0.45, "delete": 0.45, "swap": 0.10}}}


@pytest.fixture(scope="module")
def policy():
    campaign = json.loads((ROOT / "tests/fixtures/campaign_5rung_sparse_survey.json").read_text())
    return dict(one_shot_policy(campaign), mean_degree_cap=16.0)


def test_a_zero_temperature_law_is_read_at_rest(policy):
    envelope = run_one_shot(COLD, 64, 1, one_shot=policy, initial_multiplier=1)
    terminal = envelope["rung_terminal"]
    assert terminal["classification"] == eq.AT_REST and terminal["failures"] == [], terminal
    rest = terminal["at_rest"]
    assert all(row["at_rest"] for row in rest["chains"].values()), rest
    assert bucket_for_rung({"valid": True, "d_s": 1.0}, terminal_classification=eq.AT_REST) is None


def test_a_chain_still_falling_is_continued_and_at_the_ceiling_is_relaxing():
    health = {"numerics_ok": True, "regime": "zero_temperature",
              "structural_trend": {"chains": {"empty": {"connected_fraction": {"drifting": False}}}},
              "at_rest": {"limit_late_descent_share": 0.01, "chains": {
                  "empty": {"at_rest": False, "late_descent_share": 0.2},
                  "given": {"at_rest": True, "late_descent_share": 0.0}}}}
    passed, failures = eq.certificate_pass({}, health)
    assert not passed and [f["code"] for f in failures] == [eq.CERT_NOT_AT_REST], failures
    assert "the chain from empty still improving" in failures[0]["detail"]
    assert eq.terminal_at_ceiling(health, failures) == eq.RELAXING_AT_CEILING
    assert eq.terminal_at_ceiling(health, []) == eq.AT_REST_UNCONFIRMED, (
        "at rest on the last chunk only, stopped before a second check: not at rest, and not certified")
    assert eq.terminal_at_ceiling(health, [], "frozen") == eq.AT_REST
    health["at_rest"]["chains"]["empty"] = {"at_rest": True, "late_descent_share": 0.001}
    assert eq.certificate_pass({}, health) == (True, [])
    assert eq.activity_label(health) == eq.AT_REST


def test_a_certificate_of_the_chain_from_empty_alone_is_not_read_as_a_pass():
    old = {"numerics_ok": True, "stationarity": {"normalized_drift": 0.0},
           "structural_trend": {"chains": {}}, "equilibration": {"effective_samples": 0.5}}
    passed, failures = eq.certificate_pass({}, old)
    assert not passed and [f["code"] for f in failures] == [eq.CERT_MISSING], (
        "with no chains that decide, nothing would be judged: an old certificate is refused, never passed")
