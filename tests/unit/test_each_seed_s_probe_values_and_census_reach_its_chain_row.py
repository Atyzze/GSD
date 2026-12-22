from __future__ import annotations

from graph_scale_dynamics.observability import course as C
from graph_scale_dynamics.reporting import study_tables as T

READ = {"valid": True, "value": 2.01, "se": 0.03, "refusal": None}
REFUSED = {"valid": False, "value": None, "se": None, "refusal": "NO_SCALING_WINDOW"}


def _measured() -> dict:
    empty = {"d_s": {"valid": True, "d_s": 1.98, "se": 0.05, "reason": "a long text kept in the folder"},
             "d_V": {"valid": True, "d_V_window": 2.04, "se": 0.02}, "d_B": REFUSED, "d_w": {"valid": False, "refusal": "BAND"},
             "half_volume_radius": 9.5, "small_world": {"flag": False, "configurations": 1, "flagged": 0}}
    square = {"d_s": READ, "d_V": READ, "d_B": READ, "d_w": REFUSED, "half_volume_radius": 12.0, "small_world": True}
    census = {"contract": "structure-census-3", "n": 4096, "edges": 8192, "seconds": 0.2, "limits": {"clique_max_n": 262144},
              "degree_histogram": {"4": 4096}, "components": {"count": 1, "size_histogram": {"4096": 1}},
              "largest_component": {"size": 4096, "cycle_rank": 4097,
                                    "spectral_gap": {"value": 0.01, "seconds": 0.4, "on": "2-core"}},
              "cliques": {"triangles": 0, "k4": 0, "work": {"intersections": 9}}, "squares": 4096}
    return {"version": "analysis-5.3.0", "empty": empty, "chains": {"square": square}, "census": {"square": census}}


def test_a_read_probe_gives_its_value_and_error_and_a_refused_one_its_reason_s_code():
    found = T.seed_probes_of(_measured(), "square")
    assert found == {"d_s": {"value": 2.01, "se": 0.03}, "d_V": {"value": 2.01, "se": 0.03}, "d_B": {"value": 2.01, "se": 0.03},
                     "d_w": {"refusal": "NO_SCALING_WINDOW"}, "reach": 12.0, "small_world": True,
                     "analysis_version": "analysis-5.3.0"}


def test_the_empty_start_reads_its_values_where_the_readings_view_reads_them():
    found = T.seed_probes_of(_measured(), "empty")
    assert found["d_s"] == {"value": 1.98, "se": 0.05}, "the value under the probe's own name where no value key is"
    assert found["d_V"] == {"value": 2.04, "se": 0.02} and found["d_B"] == {"refusal": "NO_SCALING_WINDOW"}
    assert found["d_w"] == {"refusal": "BAND"} and found["small_world"] is False and found["reach"] == 9.5
    assert "reason" not in str(found), "the refusal's code is carried, its long text stays in the folder"


def test_a_start_the_analysis_did_not_read_and_a_seed_not_yet_measured_carry_nothing():
    assert T.seed_probes_of(_measured(), "cubic") is None and T.seed_probes_of(None, "square") is None
    assert T.census_of_chain(_measured(), "cubic") is None and T.census_of_chain(None, "square") is None


def test_the_census_reaches_the_row_without_its_settings_and_timings():
    found = T.census_of_chain(_measured(), "square")
    assert set(found) == {"contract", "edges", "degree_histogram", "components", "largest_component", "cliques", "squares"}
    assert found["cliques"] == {"triangles": 0, "k4": 0} and found["largest_component"]["spectral_gap"] == {"value": 0.01, "on": "2-core"}
    assert found["components"] == {"count": 1, "size_histogram": {"4096": 1}} and found["degree_histogram"] == {"4": 4096}


def test_the_late_window_s_totals_reach_the_start_counts():
    starts = {"square": C.keys_of([(0, 1), (1, 2), (2, 3)], 16)}
    point = {"sweeps": 60, "units": None, "chains": {"square": {"edges": 3, "kept": 2, "lost_nodes": 2, "lost_most": 1,
                                                                 "new_nodes": 2, "new_most": 1}}}
    late = {"square": {"from_move": 900, "added": 4, "removed": 5, "start_lost": 1, "start_back": 0}}
    compact = {"n": 16, "course": C.course_of([point], None, starts=starts, late=late)}
    found = C.start_of_chain(compact, "square")
    assert (found["late_from_move"], found["late_added"], found["late_removed"], found["late_lost"], found["late_back"]) == (900, 4, 5, 1, 0)


def test_the_dex_keeps_each_seed_s_values_under_the_measurement_they_came_from(tmp_path):
    from graph_scale_dynamics.operations import dex_kept as K
    kept = K.opened(tmp_path, build=1109, science="s")
    kept.keep_measured(K.VALUES, "job-a", "analysis-1@t1", _measured())
    kept.keep_measured(K.VALUES, "job-b", "analysis-1@t1", {"bad": float("nan")})
    assert kept.has_measured(K.VALUES, "job-a", "analysis-1@t1") and not kept.has_measured(K.VALUES, "job-a", "analysis-2@t2")
    assert not kept.has_measured(K.VALUES, "job-b", "analysis-1@t1"), "what cannot be written as JSON is not kept"
    assert kept.save()
    again = K.opened(tmp_path, build=1109, science="s")
    assert again.measured_of(K.VALUES, "job-a", "analysis-1@t1") == _measured() and again.used[K.VALUES] == 1
    assert K.opened(tmp_path, build=1110, science="s").measured_of(K.VALUES, "job-a", "analysis-1@t1") is None, (
        "a file of another build is written anew")
