from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pytest

from graph_scale_dynamics.domain import chain_list as CL
from graph_scale_dynamics.scaleflow import equilibration as eq
from graph_scale_dynamics.scaleflow import one_shot as OS
from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
from graph_scale_dynamics.scheduling.provenance import freeze_campaign_spec
from tests.support import chains as SC

ROOT = Path(__file__).resolve().parents[2]
N = 10_000
ROWS = 240
STRIDE = 20
NOISE = 0.002

FIXTURE = json.loads((ROOT / "tests/fixtures/campaign_5rung_sparse_survey.json").read_text())
POLICY = one_shot_policy(FIXTURE)


def _chain(connected, seed: int) -> list[dict]:
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(ROWS):
        row = {"move": i * 100, "energy": -2.0 * N + float(rng.normal(0.0, 5.0)),
               "mean_degree": 4.0 + float(rng.normal(0.0, 0.01)),
               "accepted_add": 30 * i, "accepted_delete": 30 * i, "accepted_swap": 10 * i}
        if i % STRIDE == 0:
            fraction = connected(i / (ROWS - 1)) + float(rng.normal(0.0, NOISE))
            row.update(largest_component=round(fraction * N), components=50 + i % 2, triangles=0)
        rows.append(row)
    return rows


def _envelope(connected) -> dict:
    rows = _chain(connected, 11)
    return SC.pair(N, rows, empty={"final": {"energy": rows[-1]["energy"], "mean_degree": 4.0},
                                   "acceptance": {"accepted": {"add": 1, "delete": 1, "swap": 1}}})


DRIFTING = _envelope(lambda t: 0.40 + 0.30 * t)
STATIONARY = _envelope(lambda t: 0.60)


def _verdict(envelope, policy):
    health = eq.inline_health(envelope, policy)
    passed, failures = eq.certificate_pass(policy, health)
    return passed, {f["code"] for f in failures}, health


def test_a_chain_whose_graph_still_drifts_fails():
    passed, codes, health = _verdict(DRIFTING, POLICY)
    assert not passed and codes == {eq.CERT_STRUCTURAL_TREND}
    trend = health["structural_trend"]
    row = trend["chains"]["empty"]["connected_fraction"]
    assert row["drifting"] and row["drift"] > 0.025 and row["z"] > trend["z_max"], row
    assert trend["chains"]["empty"]["component_count_per_node"]["drifting"] is False


def test_a_stationary_chain_with_the_same_noise_passes():
    passed, codes, health = _verdict(STATIONARY, POLICY)
    assert passed, codes
    trend = health["structural_trend"]
    assert not any(row["drifting"] for chain in trend["chains"].values() for row in chain.values()), trend


def test_a_policy_naming_no_contract_reads_the_same():
    assert eq.inline_health(DRIFTING, POLICY) == eq.inline_health(
        DRIFTING, {k: v for k, v in POLICY.items() if k != "contract"})


def test_a_health_block_without_its_trend_is_refused():
    health = eq.inline_health(STATIONARY, POLICY)
    del health["structural_trend"]
    passed, failures = eq.certificate_pass(POLICY, health)
    assert not passed and [f["code"] for f in failures] == [eq.CERT_STRUCTURAL_TREND_MISSING]


def test_a_chain_too_short_to_fit_is_read_as_unknown_not_refused():
    short = copy.deepcopy(STATIONARY)
    CL.block(short, CL.FROM_EMPTY)["trajectory"] = CL.block(short, CL.FROM_EMPTY)["trajectory"][:60]
    trend = eq.structural_trend(short, POLICY)
    assert trend["chains"]["empty"]["connected_fraction"] == {
        "points": None, "drift": None, "drift_se": None, "z": None, "drifting": None, "lag_one": None}


def test_a_structural_trend_at_the_ceiling_is_relaxing():
    failures = [{"code": eq.CERT_STRUCTURAL_TREND, "detail": "chain from empty's connected_fraction still drifting"}]
    assert eq.terminal_at_ceiling({"numerics_ok": True}, failures) == eq.RELAXING_AT_CEILING


def _run(policy, envelope):
    law = json.loads((ROOT / "graph_scale_dynamics/resources/configs/candidate_sparse_anchor.json").read_text())

    def simulate(*_args, **_kwargs):
        return dict(copy.deepcopy(envelope), termination={"reason": "completed"}, cumulative_sweeps=30)

    return OS.run_one_shot(law, N, 1, one_shot=dict(policy, max_sweeps_multiplier=1, mean_degree_cap=None),
                           simulate=simulate)


def test_each_chunk_records_what_the_trend_test_read():
    run = _run(POLICY, DRIFTING)
    terminal, row = run["rung_terminal"], run["sampling_checkpoints"][-1]
    assert terminal["contract"] == OS.ONE_SHOT_CONTRACT and terminal["reason"] == "ceiling"
    assert terminal["classification"] == eq.RELAXING_AT_CEILING, terminal
    certificate = row["certificate"]
    assert certificate["structural_trend"]["contract"] == eq.STRUCTURAL_TREND_CONTRACT
    assert certificate["structural_trend"]["chains"]["empty"]["connected_fraction"]["drifting"] is True
    json.dumps(row, allow_nan=False)


def test_a_job_of_another_contract_is_refused():
    with pytest.raises(ValueError, match="unsupported one-shot contract"):
        _run(dict(POLICY, contract="one-shot-sampling-2"), STATIONARY)


def test_every_campaign_samples_under_the_one_contract():
    assert one_shot_policy(FIXTURE)["contract"] == OS.ONE_SHOT_CONTRACT
    assert one_shot_policy({"limits": {}})["contract"] == OS.ONE_SHOT_CONTRACT
    assert one_shot_policy(freeze_campaign_spec(FIXTURE))["contract"] == OS.ONE_SHOT_CONTRACT
