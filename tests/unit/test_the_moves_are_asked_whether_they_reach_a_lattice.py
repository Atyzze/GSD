from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.research import reach_geometry as G

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def _load(name: str) -> dict:
    return json.loads((READINGS / name).read_text(encoding="utf-8"))


def test_a_cooled_arm_is_the_language_s_own_cooling_from_hot_to_the_law_s_beta():
    from graph_scale_dynamics.dsl import dsl
    spec = G.law({"name": "cooled", "beta": 8.0, "from_beta": 0.5, "sweeps": 300})
    assert dsl.cooling_schedule(spec) == {"from_beta": 0.5, "over_sweeps": 300}
    assert spec["dynamics"]["beta"] == 8.0 and spec["dynamics"]["sweeps"] == 300
    plain = G.law({"name": "as run", "beta": 2.0, "sweeps": 250})
    assert dsl.cooling_schedule(plain) is None
    assert [term["op"] for term in plain["terms"]] == ["degree_anchor", "induced_square_count", "square_edge_overlap"]


def test_one_run_holds_the_chain_from_empty_and_the_torus_given_beside_it():
    from graph_scale_dynamics.scaleflow import engine_door
    record = G.run_one(36, 3, {"name": "short", "beta": 2.0, "sweeps": 4}, simulate=engine_door.run_simulation,
                       engine="python")
    assert set(record["chains"]) == {G.EMPTY, G.WHOLE}
    assert record["torus_energy"] == -4.0 * 36, "the torus is the law's lowest energy, -4 a node"
    whole = record["chains"][G.WHOLE]
    assert whole["energy_at_start"] == record["torus_energy"] and whole["squares"] >= 0


def test_every_run_the_criterion_names_is_judged_and_the_judgement_is_what_the_runs_give():
    criterion = _load(G.CRITERION)
    runs = _load("reach_geometry_1_runs.json")["records"]
    assert {G.key_of(r) for r in runs} == {job[:3] for job in G.jobs(criterion)}
    assert len(runs) == 31
    assert G.judged(runs, criterion) == _load("reach_geometry_1_judged.json")


def test_the_jobs_are_the_arms_on_their_seeds_largest_first():
    criterion = _load(G.CRITERION)
    jobs = G.jobs(criterion)
    assert jobs[0][0] == 16384 and sum(1 for job in jobs if job[0] == 16384) == 1
    assert sum(1 for job in jobs if job[3]) == 11, "the first seed of every arm and size is probed"
