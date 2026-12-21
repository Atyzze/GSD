from __future__ import annotations

from graph_scale_dynamics.scaleflow.flow import rung_summary, transition_record


def _seed(flag, *, withheld=None, census_diameter=10, gap=0.1):
    metrics = {"log_diameter_flag": flag,
               "d_s": ({"valid": False, "refusal": "NO_DIFFUSIVE_WINDOW", "would_have_reported": withheld}
                       if withheld is not None else {"valid": True, "d_s": 2.0, "se": 0.1}),
               "health": {},
               "census": {"empty": {"largest_component": {"size": 100, "cycle_rank": 3,
                                                            "diameter": {"lower_bound": census_diameter,
                                                                         "upper_bound": 2 * census_diameter},
                                                            "spectral_gap": {"value": gap}},
                                      "components": {"count": 2}, "cliques": {"triangles": 4, "largest_clique": 3},
                                      "squares": 1, "assortativity": -0.1, "k_core": {"degeneracy": 2}}},
               "couplings": {"n": 1024, "terms": []}}
    return metrics


def test_the_flags_third_state_is_counted_apart():
    summary = rung_summary([_seed(True), _seed(False), _seed(None), _seed(None)])
    assert (summary["log_diameter_flags"], summary["log_diameter_false"], summary["log_diameter_unknown"]) == (1, 1, 2)


def test_withheld_values_are_kept_with_their_reason():
    summary = rung_summary([_seed(True, withheld=5.5), _seed(True, withheld=6.5), _seed(True)])
    assert summary["withheld"]["d_s"] == {"values": [5.5, 6.5], "mean": 6.0, "seeds": 2,
                                          "reasons": {"NO_DIFFUSIVE_WINDOW": 2}}


def test_the_census_is_summarised_and_the_couplings_carried():
    summary = rung_summary([_seed(True, census_diameter=10), _seed(True, census_diameter=12)])
    assert summary["census"]["largest_component_diameter"]["mean"] == 11.0
    assert summary["census"]["spectral_gap"]["mean"] == 0.1
    assert summary["couplings"]["n"] == 1024


def test_a_transition_reads_d_eff_off_the_uncapped_diameter_and_says_why_a_value_is_missing():
    small = rung_summary([_seed(True, census_diameter=10)] * 3)
    large = rung_summary([_seed(True, census_diameter=20)] * 3)
    small["distance_window_truncated_fraction"] = 1.0
    record = transition_record(1024, small, 4096, large)
    assert record["d_eff"]["diameter"] is None
    assert record["d_eff_reasons"]["diameter"] == "a sampled BFS stopped at its radius cap"
    assert abs(record["d_eff"]["census_diameter"] - 2.0) < 1e-9, "x4 nodes over x2 diameter"
