from __future__ import annotations

import json
from pathlib import Path

import pytest

from graph_scale_dynamics.artifact_store.blobstore import BlobStore
from graph_scale_dynamics.artifact_store.resume_state import load_resume_state, resume_path
from graph_scale_dynamics.scaleflow import engine_door
from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
from graph_scale_dynamics.scheduling.job_creation import of_one_start, one_shot_policy
from graph_scale_dynamics.services.worker import branch

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = json.loads((ROOT / "tests/fixtures/campaign_5rung_sparse_survey.json").read_text(encoding="utf-8"))
LAW = {"dsl_version": 1, "init": "empty",
       "dynamics": {"kind": "equilibrium", "beta": 2.0, "sweeps": 12, "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}},
       "terms": [{"op": "edge_count", "params": {}, "coeff": {"c0": 0.3, "scale": "one"}},
                 {"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 0.4, "scale": "one"}}]}
COOLED = dict(LAW, dynamics=dict(LAW["dynamics"], cooling={"from_beta": 0.5, "over_sweeps": 300}))
LATTICES = (("square", "periodic_square_lattice"), ("cubic", "periodic_cubic_quotient"))


def _policy(cap: int, budget: int = 10 ** 15, samples: int = 10 ** 6) -> dict:
    return dict(one_shot_policy(CAMPAIGN), work_budget=int(budget), max_sweeps_multiplier=int(cap), mean_degree_cap=16.0,
                required_consecutive_passes=99, min_effective_samples=samples,
                given_start={"name": "random", "family": "random_mean_degree_4.0"},
                more_given=[{"name": name, "family": family} for name, family in LATTICES])


def _ends(envelope: dict) -> dict:
    return {str(block.get("start")): (sorted(map(tuple, block.get("edge_list") or [])), block.get("energy"),
                                      json.dumps(block.get("rng_state"), sort_keys=True))
            for block in envelope["sampling_checkpoint"]["chains"]}


def _branch_of(first: dict, multiplier: int) -> dict:
    prior = {"health": {"rung_terminal": first["rung_terminal"], "sampling_checkpoints": first["sampling_checkpoints"]}}
    return branch.branch_state({"sampling_checkpoint": first["sampling_checkpoint"]}, prior, multiplier,
                               {"from_artifact": "a", "from_run": "b"})


@pytest.mark.parametrize("engine", ["python", "rust"])
@pytest.mark.parametrize("law", [LAW, COOLED], ids=["plain", "cooling"])
def test_a_refused_seed_continued_from_its_saved_state_ends_where_one_straight_run_ends(engine, law):
    simulate = engine_door.simulate_of(engine)
    first = run_one_shot(law, 64, 2, one_shot=_policy(8), initial_multiplier=4, record_points=24, simulate=simulate)
    assert first["rung_terminal"]["reason"] == "ceiling" and first["rung_terminal"]["final_multiplier"] == 8
    continued = run_one_shot(law, 64, 2, one_shot=_policy(16), initial_multiplier=16, record_points=24,
                             simulate=simulate, resume=_branch_of(first, 16))
    straight = run_one_shot(law, 64, 2, one_shot=_policy(16), initial_multiplier=16, record_points=24,
                            simulate=simulate)
    assert _ends(continued) == _ends(straight), "one branch of the same origin: only the time differs"
    terminal = continued["rung_terminal"]
    assert terminal["resumed"]["chunks_before"] == 2 and terminal["branch"]["from_multiplier"] == 8
    assert [row["multiplier"] for row in continued["sampling_checkpoints"]] == [4, 8, 16]


def test_a_seed_stopped_by_its_budget_continues_on_the_same_branch():
    simulate = engine_door.simulate_of("rust")
    wide = run_one_shot(LAW, 64, 5, one_shot=_policy(64, samples=8), initial_multiplier=4, record_points=24,
                        simulate=simulate)
    units = [int(row["work_units"]) for row in wide["sampling_checkpoints"]]
    first = run_one_shot(LAW, 64, 5, one_shot=_policy(64, budget=units[1] + 1, samples=8), initial_multiplier=4,
                         record_points=24, simulate=simulate)
    assert first["rung_terminal"]["reason"] == "budget" and first["rung_terminal"]["final_multiplier"] == 8
    continued = run_one_shot(LAW, 64, 5, one_shot=_policy(16), initial_multiplier=16, record_points=24,
                             simulate=simulate, resume=_branch_of(first, 16))
    straight = run_one_shot(LAW, 64, 5, one_shot=_policy(16), initial_multiplier=16, record_points=24,
                            simulate=simulate)
    assert _ends(continued) == _ends(straight)


class _Rows:
    def __init__(self, rows: dict):
        self.rows = rows

    def execute(self, sql: str, params=()):
        found = self.rows.get("retention") if "artifact_retention" in sql else None
        return type("Cursor", (), {"fetchone": staticmethod(lambda: found)})()


def _job(tmp_path, execution: dict, seed: int = 2) -> dict:
    return {"job_id": "j" * 24, "candidate_id": "c", "candidate_spec": LAW, "n": 64, "seed": seed, "start": "square", "record_points": 24,
            "execution": execution}


def test_a_saved_state_is_known_as_its_own_run_s_seed_zero_too():
    payload = {"candidate_id": "c", "n": 64, "seed": 0, "sampling_checkpoint": {"chains": [{"start": "square"}]}}
    job = {"candidate_id": "c", "n": 64, "seed": 0, "start": "square"}
    assert branch.same_run(payload, job)
    assert not branch.same_run(payload, dict(job, seed=1)) and not branch.same_run(payload, dict(job, n=256))
    assert not branch.same_run(payload, dict(job, start="empty")), "another start's saved state is never gone on from"
    assert not branch.same_run(dict(payload, seed=None), job)
    assert not branch.same_run(dict(payload, seed=True), dict(job, seed=1))


@pytest.mark.parametrize("seed", [0, 2])
def test_the_worker_seeds_the_longer_chain_with_the_last_saved_state_or_says_why_it_cannot(tmp_path, seed):
    simulate = engine_door.simulate_of("rust")
    first = run_one_shot(LAW, 64, seed, one_shot=of_one_start(_policy(8), "square"), initial_multiplier=4, record_points=24, simulate=simulate)
    ended = first["rung_terminal"]["final_multiplier"]
    blobs = BlobStore(tmp_path / "blobs")
    payload = {"candidate_id": "c", "n": 64, "seed": seed, "sampling_checkpoint": first["sampling_checkpoint"]}
    digest, _ = blobs.put_json_stream_transient(payload)
    prior = {"health": {"rung_terminal": first["rung_terminal"], "sampling_checkpoints": first["sampling_checkpoints"]}}
    repo = type("Repo", (), {})()
    repo.conn = _Rows({"retention": {"body_state": "transient"}})
    repo.metrics_of_run = lambda source: prior if source == "raw" else None
    execution = {"sweeps_multiplier": 16, "one_shot": of_one_start(_policy(16), "square"),
                 branch.RESUME_FROM: {"artifact": digest, "input": "raw"}}
    job = _job(tmp_path, execution, seed)
    assert branch.seed_the_branch(repo, blobs, job) == f"continued from its last saved state at x{ended}"
    state, note = load_resume_state(resume_path(blobs.volatile_root, job["job_id"]),
                                    execution_spec_hash=branch.execution_spec_hash_of(job))
    assert state is not None and note and state["multiplier"] == 16
    assert len(state["history"]) == len(first["sampling_checkpoints"]) and state["branch"]["from_multiplier"] == ended
    from graph_scale_dynamics.artifact_store.resume_state import read_resume_note
    from graph_scale_dynamics.observability import live_panel
    assert read_resume_note(blobs.volatile_root, job["job_id"])["branch"] is True, (
        "a longer chain's note says it goes on from its own run, so Now researching does not mark it resumed")
    from graph_scale_dynamics.artifact_store.resume_state import save_resume_state
    save_resume_state(resume_path(blobs.volatile_root, job["job_id"]), dict(state, seconds_spent=30.0),
                      execution_spec_hash=branch.execution_spec_hash_of(job))
    live_panel.RESUME_ROOT, kept = blobs.volatile_root, live_panel.RESUME_ROOT
    try:
        row = live_panel.lane_and_budget(dict(job, n=64, started_utc="2099-01-01T00:00:00Z"), {64})
    finally:
        live_panel.RESUME_ROOT = kept
    assert row["branched"] is True and row["resumed_seconds"] == 30.0
    assert branch.seed_the_branch(repo, blobs, job) == "it resumes its own saved state"
    other = _job(tmp_path, dict(execution), seed)
    other["job_id"] = "k" * 24
    repo.conn = _Rows({"retention": {"body_state": "evicted"}})
    assert "no longer kept" in branch.seed_the_branch(repo, blobs, other)
    assert branch.seed_the_branch(repo, blobs, _job(tmp_path, {"sweeps_multiplier": 16}, seed)) is None
