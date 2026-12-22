from graph_scale_dynamics.scheduling.rung_eta import candidate_scale, extrapolated_estimate, population_median_by_rung


def test_a_start_s_rough_time_is_its_own_time_a_seed_below():
    rough = extrapolated_estimate({262144: 5861.0, 65536: 825.0}, 1048576)
    assert rough["seconds"] == 23444.0 and rough["basis"] == 262144


def test_a_law_as_fast_as_the_rest_is_read_at_their_time_whatever_its_seeds():
    own = {64: 2.0, 256: 8.0}
    medians = population_median_by_rung({("a", "empty"): own, ("b", "empty"): dict(own), ("c", "given"): {64: 2.0, 256: 9.0}})
    assert medians == {64: 2.0, 256: 8.0}
    assert candidate_scale(own, medians)["factor"] == 1.0, "a seed's time against a seed's time, not against a law's whole"
