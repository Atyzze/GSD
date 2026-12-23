from __future__ import annotations



import pytest

from graph_scale_dynamics.research.stability_score import (BLOCK_POINTS, TOLERANCE_MULTIPLIER, score_block)


def test_tolerance_is_a_constant_of_two():
    assert TOLERANCE_MULTIPLIER == 2.0


def test_a_difference_inside_two_floors_scores_full_marks():
    floors_by_n = {64: 0.10, 256: 0.10, 1024: 0.10, 4096: 0.10}
    sizes = [64, 256, 1024, 4096]
    inside = score_block([1.0, 1.4, 1.5, 1.68], [None] * 4, floor=0.10, sizes=sizes, floors_by_n=floors_by_n)
    assert inside["score"] == BLOCK_POINTS and inside["scored_by_noise_floor"]
    outside = score_block([1.0, 1.4, 1.5, 1.75], [None] * 4, floor=0.10, sizes=sizes, floors_by_n=floors_by_n)
    assert outside["score"] < BLOCK_POINTS
    assert inside["tolerances"][-1] == pytest.approx(0.2)


def test_per_n_floor_uses_the_noisier_of_the_two_rungs():
    floors_by_n = {64: 1.0, 256: 0.05, 1024: 0.05, 4096: 0.05}
    block = score_block([1.0, 1.9, 1.95, 2.0], [None] * 4, floor=0.05, sizes=[64, 256, 1024, 4096],
                        floors_by_n=floors_by_n)
    assert block["tolerances"][0] == pytest.approx(2.0)
    assert block["tolerances"][-1] == pytest.approx(0.1)


def test_a_probe_refused_at_the_top_rung_cannot_be_converged():
    values = [None, 2.085, 1.977, 1.935, None]
    buckets = [None, None, None, None, "REFUSED_NO_SCALING_WINDOW"]
    block = score_block(values, buckets, floor=0.08, sizes=[64, 256, 1024, 4096, 16384])
    assert block["score"] == 0.0 and block["bucket"] == "DEGRADED_WITH_N"
    assert block["top_rung_bucket"] == "REFUSED_NO_SCALING_WINDOW"
    assert block["top_rung_refused"] is True


def test_top_rung_uncertainty_above_the_tolerance_is_unresolved():
    values = [1.0, 1.01, 1.02, 1.01]
    block = score_block(values, [None] * 4, floor=0.05, sizes=[64, 256, 1024, 4096],
                        ses=[3.0, 1.2, 0.4, 0.9])
    assert block["score"] == 0.0 and block["bucket"] == "UNRESOLVED_AT_TOP_RUNG"
    fine = score_block(values, [None] * 4, floor=0.05, sizes=[64, 256, 1024, 4096],
                       ses=[3.0, 1.2, 0.4, 0.05])
    assert fine["score"] == BLOCK_POINTS
