from __future__ import annotations

from graph_scale_dynamics.research.structure_reading import curvature_values


def _measurement(law, n, seed, kappa, *, measured=True, seconds=0.5, created="2026-09-30T00:00:00Z"):
    reading = {"measured": measured, "mean": kappa, "positive_share": 0.1, "negative_share": 0.8,
               "degree_weighted_mean": kappa} if measured else {"measured": False, "reason": "x"}
    return {"candidate_id": law, "n": n, "start": "empty", "seed": seed, "created_utc": created,
            "metrics": {"curvature": {"empty": reading, "given": None}, "probe_seconds": {"kappa": seconds}}}


def _row(kappa, degree, finite):
    return {"kappa": {"4096": kappa}, "mean_degree": {"4096": degree}, "finite_at_65536": finite}


RULE = {"auc_at_least": 0.7, "beyond_degree_by": 0.05, "min_finite": 2, "min_not_finite": 2}


def test_the_structure_reading_carries_it_per_chain():
    metrics = _measurement("a", 64, 0, -0.5)["metrics"]
    assert curvature_values(metrics)["kappa_mean"] == -0.5
    assert curvature_values(metrics, "given") == dict.fromkeys(curvature_values(metrics), None)


def test_the_longer_chains_name_what_each_law_did_next():
    from graph_scale_dynamics.reporting.study_reading import _longer_chains
    rows = []
    for i, (action, rule) in enumerate((("run_next", "salted"), ("stop", "failed"), ("stop", "disconnected"))):
        rows += [{"candidate_id": f"l{i}", "rule": "longer_chain", "created_utc": "1", "decision_id": "a"},
                 {"candidate_id": f"l{i}", "rule": rule, "action": action, "created_utc": "2", "decision_id": "b"}]
    rows.append({"candidate_id": "l9", "rule": "longer_chain", "created_utc": "1", "decision_id": "a"})
    assert _longer_chains(rows) == {"bought": 4, "next": {"read, then run_next: salted": 1, "read, then stop: failed": 1,
                                                          "read, then stop: disconnected": 1, "not decided yet": 1}}
