from __future__ import annotations

import pytest

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.operations import start_registry as R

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


def test_every_registered_start_is_built_at_its_degree_on_the_ladder_s_sizes():
    for name, entry in R.STARTS.items():
        if name == "random_3_regular":
            continue
        for n in (64, 256, 1024, 4096):
            edges = R.edges(R.family_of(name), n)
            if name == "honeycomb" and edges is None:
                continue
            assert edges is not None, (name, n)
            degrees = [0] * n
            for u, v in edges:
                degrees[u] += 1
                degrees[v] += 1
            assert set(degrees) == {entry["degree"]}, (name, n, sorted(set(degrees)))
    assert R.edges(R.family_of("diamond"), 100) is None and R.reaches(R.family_of("diamond"), 512)
    assert R.by_default() == ["ring", "ladder", "honeycomb", "diamond"]
    assert R.by_default(makes_a_line=True) == ["ring", "four_cycles", "ladder", "honeycomb", "diamond"]
    assert len({R.hash_of(name) for name in R.STARTS}) == len(R.STARTS)


def test_a_campaign_names_registered_starts_and_the_one_shot_loop_builds_them():
    from graph_scale_dynamics.measurements import random_starts
    from graph_scale_dynamics.operations.campaign_control import shipped_spec
    from graph_scale_dynamics.scaleflow import one_shot
    from graph_scale_dynamics.scheduling import job_creation as J
    spec = shipped_spec()
    spec["sampling_contract"] = dict(spec.get("sampling_contract") or {}, seed_policy="islands", given_starts=[
        {"name": "random", "family": random_starts.DRAWN}, *R.declared(["ladder", "diamond"])])
    starts = J.given_starts(spec, 4096, "a" * 64)
    assert [s["name"] for s in starts] == ["random", "ladder", "diamond"]
    policy = J.one_shot_policy(spec, 4096, "a" * 64)
    assert policy["seed_policy"] == "islands" and [s["name"] for s in policy["more_given"]] == ["ladder", "diamond"]
    built = one_shot.starts_of_the_chunk(policy["more_given"], None, 4096, 0)
    assert [len(start["edges"]) for start in built] == [4096 * 3 // 2, 4096 * 4 // 2]
    spec["sampling_contract"]["seed_policy"] = "tied"
    assert "seed_policy" not in J.one_shot_policy(spec, 4096, "a" * 64), "tied is the policy as it was, unnamed"
