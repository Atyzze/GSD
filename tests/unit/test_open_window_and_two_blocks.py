from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.scaleflow.probes import PROBES  # noqa: E402


PINNED = [8.03, 8.01, 8.00, 8.00, 8.00]


def test_the_cap_trajectory_still_looks_settled_to_a_naive_drift_test():
    steps = [abs(b - a) / a for a, b in zip(PINNED, PINNED[1:], strict=False)]
    assert max(steps[-2:]) <= 0.01, steps


def test_the_shipped_spec_opens_the_window_and_arms_the_cap_above_the_cheap_rungs():
    spec = json.loads((ROOT / "tests" / "fixtures" / "campaign_5rung_sparse_survey.json").read_text(encoding="utf-8"))
    assert spec["limits"]["mean_degree_window"] == {"min": 0.0, "max": 16.0}
    assert spec["limits"]["mean_degree_cap_armed_from_n"] == 256, (
        "build 425: armed from 256, not 1024. Measured on the 424 bundle: at N=256 the mean degree quantiles are 1.5 / 8.0 / 41.0 / 255.0 and the MAX IS 255.0, the complete graph. 18.2% of laws exceed 16 there and 6.6% reach 128+, and N=256 was 46.9% of all simulation wall. At N=64 the same laws top out at 63.0, also complete, for 3.7%. One unclamped rung shows the divergence; the second shows it again at sixteen times the edges")
    armed = spec["limits"]["mean_degree_cap_armed_from_n"]
    free = [n for n in spec["base_block"]["sizes"] if n < armed]
    assert free == [64], (
        "build 425: a ONE-rung unclamped prefix. Two rungs measured the same "
        "runaway twice and the second cost half the campaign.")
    assert spec["auto_continuation"]["min_tier"] == 1, (
        "declared, not inherited from the environment: the tier counts scored "
        "probes and this campaign scores one, so a min_tier of 2 would be an "
        "unreachable gate wearing the costume of a strict one")
