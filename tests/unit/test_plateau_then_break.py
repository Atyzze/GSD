from __future__ import annotations

import math

from graph_scale_dynamics.research import plateau_break as PB

LADDER_COMPLETE = {
    "base_sizes": [64, 256, 1024, 4096], "extension_sizes": [16384, 65536, 262144, 1048576, 4194304],
    "mean_degree_vector": None,
    "extension_mean_degree_vector": [3.998535, 3.984446, 3.984711, 3.984835, 3.990086],
    "probe_vectors": {"d_s": [1.76109, 1.932194, 1.94758, 2.030799]},
    "extension_probe_vectors": {"d_s": [2.012829, 1.901311, 1.972745, 1.986048, 2.517496]},
    "probe_se_vectors": {"d_s": [0.641187, 0.559663, 0.186329, 0.082082]},
    "extension_probe_se_vectors": {"d_s": [0.046128, 0.083271, 0.026862, 0.028191, 0.085118]},
}


def test_a_plateau_that_holds_a_wobble_a_gap_and_the_small_rungs_mark_nothing():
    sizes = [64, 256, 1024, 4096, 16384, 65536]
    errors = [0.5, 0.3, 0.05, 0.05, 0.05, 0.05]
    assert PB.breaks(sizes, [1.0, 1.9, 2.0, 2.0, 2.01, 2.0], errors) == [], "held to the top"
    wobble = PB.breaks(sizes, [1.0, 1.9, 2.0, 2.0, 2.0, 2.18], errors)
    assert wobble == [], "2.5 standard errors: unsettled, not a break"
    gap = PB.breaks(sizes, [1.0, 1.9, 2.0, None, 2.0, 3.0], errors)
    assert gap == [], "a refused rung ends a run: one settled step after it is no plateau"
    small = PB.breaks([64, 256, 1024, 4096], [2.0, 2.0, 2.0, 3.0], [0.05] * 4)
    assert small == [], "the rungs below 1,024 do not make a plateau"
    two_steps = PB.breaks(sizes, [1.0, 1.9, 2.0, 2.0, 2.0, 1.2], errors)
    assert [(b["plateau_from"], b["break_at"], b["direction"]) for b in two_steps] == [(1024, 65536, "down")]
    assert PB.reading(sizes, [1.0, 1.9, 2.0, 2.0, 2.0, 1.2], errors)["label"] == PB.LABEL


def _census_row(law, n, seed):
    component = {"size": n, "cycle_rank": n, "spectral_gap": {"value": 2.0 * n ** -0.323},
                 "diameter": {"lower_bound": int(round(3.0 * n ** 0.12))}}
    census = {"degree_histogram": {"4": n}, "largest_component": component}
    return {"candidate_id": law, "n": n, "seed": seed,
            "metrics": {"census": {"empty": census, "given": census}}}


