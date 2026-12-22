from __future__ import annotations


import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.research.coupling import (COUPLING_STRATA, coupling_stratum, coupling_strength, sweeps_for_coupling)

FOUNDER = {
    "dsl_version": 1, "init": "empty",
    "terms": [{"op": "edge_count", "params": {}, "coeff": {"c0": -1.0, "scale": "one"}},
              {"op": "degree_square_sum", "params": {},
               "coeff": {"c0": 0.05, "scale": "one"}}],
    "dynamics": {"kind": "equilibrium", "beta": 100.0,
                 "move_mix": {"add": 0.5, "delete": 0.5}, "sweeps": 90},
}


def _coordination(spec):
    ops = {term["op"]: term["coeff"]["c0"] for term in spec["terms"]}
    return -ops["edge_count"] / (2 * ops["degree_square_sum"]) - 1


def test_founder_law_is_valid_and_classified_strong():
    assert dsl.validate(FOUNDER) == []
    assert coupling_strength(FOUNDER) == pytest.approx(100.0)
    assert coupling_stratum(FOUNDER) == "strong"


def test_strata_partition_the_axis_without_gaps():
    seen = {coupling_stratum({"terms": [{"op": "edge_count", "params": {},
                                         "coeff": {"c0": value, "scale": "one"}}],
                              "dynamics": {"beta": 1.0}})
            for value in (0.05, 0.5, 3.0, 50.0, 500.0, 5000.0)}
    assert seen == set(COUPLING_STRATA)


def test_sweeps_grow_with_coupling_but_stay_bounded():
    assert sweeps_for_coupling(30, 0.5) == 30
    assert sweeps_for_coupling(30, 100.0) > 30
    assert sweeps_for_coupling(30, 1e9) <= 100_000


def _rungs(values, metric="d_s", valid=1.0):
    return {n: {metric: {"mean": v, "se": 0.05}, f"{metric}_valid_fraction": valid}
            for n, v in values.items()}


def _rungs_with_seeds(values, sd, metric="d_s", n_seeds=3):
    return {n: {metric: {"mean": v, "se": 0.05, "n_seeds": n_seeds,
                         "between_seed_sd": sd},
                f"{metric}_valid_fraction": 1.0}
            for n, v in values.items()}
