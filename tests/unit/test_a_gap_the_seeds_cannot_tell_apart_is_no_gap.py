from __future__ import annotations

import math

import pytest

from graph_scale_dynamics.observability import likeness as L
from graph_scale_dynamics.observability import phenotype as P
from graph_scale_dynamics.reporting import study_tables as T

SIZES = (64, 256, 1024, 4096)


def _rows(reach, se):
    return [{"n": n, "seeds": 3, "half_volume_radius": r, "half_volume_radius_se": se, "mean_degree": 4.0,
             "mean_degree_se": 0.002, "connected_fraction": 1.0, "connected_fraction_se": 0.0}
            for n, r in zip(SIZES, reach, strict=True)]


def _read(reach, se, kind="still"):
    return {"kind": kind, "curves": L.curves(_rows(reach, se), 4096)}


P1_ZONE = (3.943, 5.492, 7.005, 8.138)
P1_SEEDS = (3.891, 5.568, 7.012, 8.474)
BETA_UP_TEN = (3.823, 5.612, 7.031, 8.654)


def test_a_rung_row_carries_the_uncertainty_of_each_mean_its_seeds_leave():
    row = T.rung_row("1", "a", 4096, "v", {"seeds": 3, "half_volume_radius": {"mean": 8.1, "se": 0.08},
                                           "mean_degree": {"mean": 4.0}})
    assert row["half_volume_radius_se"] == 0.08 and row["mean_degree_se"] is None


def test_the_uncertainty_of_a_slope_is_carried_from_its_points_through_the_weighted_fit():
    points = [(256, 5.5, 3, 0.1), (1024, 7.0, 3, 0.1), (4096, 8.1, 3, 0.1)]
    found = P.fit_in(points, "log")
    xs = [math.log(n) for n in (256, 1024, 4096)]
    mx = sum(xs) / 3
    sxx = sum((x - mx) ** 2 for x in xs)
    assert P.uncertainty(points, found) == pytest.approx(0.1 * math.sqrt(sum((x - mx) ** 2 for x in xs)) / sxx)
    assert P.uncertainty([(256, 5.5, 3, None), (1024, 7.0, 3, 0.1), (4096, 8.1, 3, 0.1)], found) is None, (
        "a point without its seeds' spread leaves the fit without one: the rule's band alone judges it")
    assert P.fit_in(points, "power")["form"] == "power" and P.fit_in(points[:2], "log")["form"] is None


def test_the_lattice_control_reads_alike_to_itself_read_twice_once_the_seeds_are_heard():
    centre, again = _read(P1_ZONE, 0.15), _read(P1_SEEDS, 0.15)
    found = L.alike(centre, again)
    assert found["alike"] is True and "within what the seeds tell apart" in found["why"], found["why"]
    deaf = L.same_curve(_read(P1_ZONE, None)["curves"]["reach"], _read(P1_SEEDS, None)["curves"]["reach"])
    assert deaf[0] is True and deaf[1].startswith("slopes in log N 0.9543 and 1.048, but alike at N=4,096"), (
        "study 178's bundle at 11:06: P1 read in two campaigns, its slopes apart by the 5% band alone; since 905 "
        "a curve is judged again at the largest size read, where the two readings are 4% apart")


def test_a_gap_beyond_what_the_seeds_tell_apart_still_parts_two_laws():
    found = L.alike(_read(P1_ZONE, 0.08), _read(BETA_UP_TEN, 0.08))
    assert found["alike"] is False and "times what the seeds tell apart" in found["why"], found["why"]


def test_a_power_and_a_log_are_compared_in_the_centre_s_form():
    centre = _read(P1_ZONE, 0.15)
    other = _read(BETA_UP_TEN, 0.15)
    assert centre["curves"]["reach"]["form"] == "log" and other["curves"]["reach"]["form"] == "power"
    same, why = L.same_curve(centre["curves"]["reach"], other["curves"]["reach"])
    assert why.startswith("log against power, in its form slopes in log N") and same, why
    assert L.same_curve({"form": "constant", "a": 4.0}, {"form": "log", "a": 1.0, "b": 0.5}) == (
        False, "constant against log"), "a constant against a growing curve is apart, as before"


def test_without_the_seeds_spread_the_rule_s_bands_judge_as_before():
    rule = P.rule()
    assert rule["seeds_apart"] == 2.0
    a = {"form": "power", "b": 0.30, "se": None}
    assert not L.same_curve(a, {"form": "power", "b": 0.30 + rule["exponent_within"] * 1.1})[0]
    assert L.same_curve(dict(a, se=0.03), {"form": "power", "b": 0.30 + rule["exponent_within"] * 1.1, "se": 0.03})[0]


def test_a_gap_that_closes_by_the_largest_size_is_no_gap_and_one_that_holds_is():
    zone_one = {"kind": "frozen", "curves": L.curves(_rows((3.0, 3.07, 4.0, 5.0), None)
                                                     + [{"n": 16384, "seeds": 3, "half_volume_radius": 6.0}], 16384)}
    outside = {"kind": "frozen", "curves": L.curves(_rows((3.0, 3.35, 4.0, 5.0), None)
                                                    + [{"n": 16384, "seeds": 3, "half_volume_radius": 6.0}], 16384)}
    found = L.alike(zone_one, outside)
    assert found["alike"] is True and "alike at the largest size" in found["why"], (
        "zone 1's two edges read at 256 alone: 3.07 against 3.35 there, 4.0, 5.0 and 6.0 on both sides above")
    same, why = L.same_curve(_read(P1_ZONE, 0.08)["curves"]["reach"], _read(BETA_UP_TEN, 0.08)["curves"]["reach"])
    assert not same and "at N=4,096 8.138 and 8.654, the gap grows from N=256" in why, why


def test_the_seeds_spread_against_the_centre_s_at_the_largest_size():
    centre, wide = _read(P1_ZONE, 0.05), _read(P1_SEEDS, 0.15)
    assert L.spread(centre, wide) == 3.0, "reach's seeds three times as spread as the centre's at 4,096"
    assert L.spread(centre, _read(P1_ZONE, None)) == 1.0, "without reach's spread, the mean degree's alone"
