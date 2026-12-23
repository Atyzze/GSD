from __future__ import annotations

import pytest


def test_the_aicc_comparison_survives_into_the_rung_summary():
    from graph_scale_dynamics.scaleflow.flow import _diffusive_evidence

    def seed(delta, gap, power, comparable=True):
        return {"d_s": {"valid": delta > 2.0, "diffusive_window_evidence": {
            "comparable": comparable, "delta_aicc": delta, "gap_decay_rate": gap,
            "power_law_exponent": power, "is_power_law": delta > 2.0}}}

    out = _diffusive_evidence([seed(3.0, 0.029, -1.0), seed(1.0, 0.031, -1.1)])
    assert out["seeds_comparable"] == 2
    assert out["delta_aicc"] == pytest.approx(2.0)
    assert out["gap_decay_rate"] == pytest.approx(0.030)
    assert out["seeds_calling_it_a_power_law"] == 1


def test_a_seed_with_no_comparison_is_not_counted_as_a_zero():
    from graph_scale_dynamics.scaleflow.flow import _diffusive_evidence

    usable = {"d_s": {"valid": True, "diffusive_window_evidence": {
        "comparable": True, "delta_aicc": 8.0, "gap_decay_rate": 0.02,
        "power_law_exponent": -1.0, "is_power_law": True}}}
    short = {"d_s": {"valid": False, "diffusive_window_evidence": {
        "comparable": False, "reason": "window too short for a model comparison"}}}
    out = _diffusive_evidence([usable, short, short])
    assert out["seeds_comparable"] == 1 and out["seeds"] == 3
    assert out["delta_aicc"] == pytest.approx(8.0)
    assert _diffusive_evidence([short])["seeds_comparable"] == 0
    assert _diffusive_evidence([short]).get("delta_aicc") is None
