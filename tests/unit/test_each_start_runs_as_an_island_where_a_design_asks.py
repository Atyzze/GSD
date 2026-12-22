from __future__ import annotations

import pytest

from graph_scale_dynamics.engine import engine as E

GROWS = {"dsl_version": 1, "init": "empty",
         "dynamics": {"kind": "equilibrium", "zero_temperature": True, "beta": 1.0, "sweeps": 6,
                      "move_mix": {"add": 0.8, "delete": 0.1, "swap": 0.1}},
         "terms": [{"op": "edge_count", "params": {}, "coeff": {"c0": -1.0, "scale": "one"}}]}


def _run(policy: str | None, n: int = 64) -> dict:
    from graph_scale_dynamics.measurements import random_starts
    from graph_scale_dynamics.measurements.calibration import control_family_edges
    square = {"name": "square", "family": "periodic_square_lattice",
              "edges": control_family_edges("periodic_square_lattice", n)}
    given = {"family": random_starts.family(1.0), "edges": [(i, i + 1) for i in range(0, n - 1, 2)]}
    envelope = E.run_simulation(GROWS, n, 3, given_start=given, more_given=[square], mean_degree_cap=3.0,
                                **({"seed_policy": policy} if policy else {}))
    return {record["start"]: record for record in envelope["chains"]}


def test_tied_a_seed_whose_twins_reach_the_cap_runs_no_lattice_and_as_islands_every_start_runs():
    tied, islands, default = _run("tied"), _run("islands"), _run(None)
    assert tied["empty"]["ended"] and tied["given"]["ended"], "the law fills both twins to the cap"
    assert tied["square"]["skipped"] and not islands["square"]["skipped"], "tied, the cap of the twins ends the seed"
    for name in ("empty", "given"):
        for field in ("final", "accepted_moves", "accounting", "ended"):
            assert tied[name][field] == islands[name][field], (name, field)
    assert {name: record["final"] for name, record in default.items()} == {
        name: record["final"] for name, record in tied.items()}, "no policy named is tied, as before"


def test_a_seed_policy_the_engine_does_not_have_is_refused():
    with pytest.raises(ValueError, match="islands"):
        _run("archipelago")
