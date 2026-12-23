from __future__ import annotations

from graph_scale_dynamics.research.structure_reading import curvature_values


def _measurement(law, n, seed, kappa, *, measured=True, seconds=0.5, created="2026-09-30T00:00:00Z"):
    reading = {"measured": measured, "mean": kappa, "positive_share": 0.1, "negative_share": 0.8,
               "degree_weighted_mean": kappa} if measured else {"measured": False, "reason": "x"}
    return {"candidate_id": law, "n": n, "start": "empty", "seed": seed, "created_utc": created,
            "metrics": {"curvature": {"empty": reading, "given": None}, "probe_seconds": {"kappa": seconds}}}


def test_the_structure_reading_carries_it_per_chain():
    metrics = _measurement("a", 64, 0, -0.5)["metrics"]
    assert curvature_values(metrics)["kappa_mean"] == -0.5
    assert curvature_values(metrics, "given") == dict.fromkeys(curvature_values(metrics), None)
