from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SPEC = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
CANDIDATE = json.loads((ROOT / "graph_scale_dynamics/resources/configs/candidate_sparse_anchor.json").read_text())


class Log:
    def write(self, *args, **kwargs):
        pass


def _artifact(repo, digest: str) -> None:
    repo.conn.execute("INSERT INTO artifacts(artifact_hash,size_bytes,media_type,created_utc) VALUES(?,?,?,?)",
                      (digest, 1, "application/json", "2026-12-06T00:00:00Z"))


def _read(repo, campaign_id: str, law: str, seed: int, start: str, *, reason: str, ran_to: int, raw: str) -> None:
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    metrics = {"health": {"rung_terminal": {"reason": reason, "final_multiplier": ran_to},
                          "equilibration": {"sweeps_multiplier": ran_to}}}
    _artifact(repo, raw)
    repo.conn.execute(
        "INSERT INTO measurements(campaign_id,analysis_id,candidate_id,n,seed,start,analysis_version,input_artifact,"
        "metrics_json,created_utc) VALUES(?,?,?,?,?,?,?,?,?,?)",
        (campaign_id, f"a-{raw}", law, 4096, seed, start, ANALYSIS_VERSION, raw, json.dumps(metrics), "t"))


def test_the_longer_chain_is_every_refused_run_again_under_its_own_stage_and_a_raised_cap(isolated_postgres_schema):
    from graph_scale_dynamics.db.decision_store import LONGER_CHAIN_CAP_FACTOR, DecisionStore
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.decisions.decider import QUEUE_ORDER
    from graph_scale_dynamics.decisions.engine import Policy
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    law = dsl.fingerprint(CANDIDATE)
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        campaign_id = str(repo.create_campaign(SPEC, search_seed=1)["campaign_id"])
        repo.insert_candidate(law, campaign_id, CANDIDATE, "equilibrium", 1, "BASE_BLOCK_RUNNING")
        store = DecisionStore(repo, Log(), {"campaign_id": campaign_id, "spec": SPEC})
        policy = Policy.from_spec(SPEC)
        store.enqueue_seeds(campaign_id, law, 4096, seeds=3,
                            queue_order=QUEUE_ORDER["base"])
        repo.conn.execute("UPDATE jobs SET status='done' WHERE campaign_id=?", (campaign_id,))
        for seed in range(3):
            _read(repo, campaign_id, law, seed, "empty", reason="ceiling", ran_to=16, raw=f"raw-empty-{seed}")
            _read(repo, campaign_id, law, seed, "given", reason="completed", ran_to=16, raw=f"raw-given-{seed}")
        store = DecisionStore(repo, Log(), {"campaign_id": campaign_id, "spec": SPEC})
        assert store.longer_chains(campaign_id, law) == []
        created = store.enqueue_seeds(campaign_id, law, 4096, seeds=3,
                                      queue_order=QUEUE_ORDER[2], longer=True)
        assert created == 3, "every run from empty again, though all three ran, and none of the random start's, which passed"
        rows = repo.conn.execute("SELECT stage, start, seed, status, priority, spec_json FROM jobs WHERE campaign_id=? "
                                 "AND stage LIKE 'longer%' ORDER BY seed", (campaign_id,)).fetchall()
        assert [r["stage"] for r in rows] == ["longer_n4096_x32"] * 3 and [r["status"] for r in rows] == ["queued"] * 3
        assert [(r["start"], int(r["seed"])) for r in rows] == [("empty", seed) for seed in range(3)]
        assert all(int(r["priority"]) == QUEUE_ORDER[2] * 10_000_000 + 4096 for r in rows)
        execution = json.loads(rows[0]["spec_json"])["execution"]
        cap = int(one_shot_policy(SPEC, 4096)["max_sweeps_multiplier"])
        assert execution["sweeps_multiplier"] == 32
        assert execution["one_shot"]["max_sweeps_multiplier"] == LONGER_CHAIN_CAP_FACTOR * cap
        assert execution["one_shot"]["work_budget"] == policy.work_budget(4096), "the rung's own budget"
        assert store.longer_chains(campaign_id, law) == [4096]
        again = store.enqueue_seeds(campaign_id, law, 4096, seeds=3,
                                    queue_order=QUEUE_ORDER[2], longer=True)
        assert again == 0, "the same longer chain is not written twice"


def test_the_longer_chain_names_each_seed_s_saved_state_while_it_is_kept(isolated_postgres_schema):
    from graph_scale_dynamics.db.decision_store import DecisionStore
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.decisions.decider import QUEUE_ORDER
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.services.worker.branch import RESUME_FROM
    law = dsl.fingerprint(CANDIDATE)
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        campaign_id = str(repo.create_campaign(SPEC, search_seed=1)["campaign_id"])
        repo.insert_candidate(law, campaign_id, CANDIDATE, "equilibrium", 1, "BASE_BLOCK_RUNNING")
        kept = {0: "transient", 1: "present", 2: "evicted"}
        for seed, state in kept.items():
            raw, saved = f"raw{seed}", f"saved{seed}"
            _read(repo, campaign_id, law, seed, "empty", reason="ceiling", ran_to=64, raw=raw)
            _artifact(repo, saved)
            repo.conn.execute(
                "INSERT INTO artifact_retention(artifact_hash,storage_class,body_state,created_utc,updated_utc) "
                "VALUES(?,'resume_checkpoint',?,'t','t')", (saved, state))
            repo.conn.execute(
                "INSERT INTO artifact_retention(artifact_hash,storage_class,body_state,checkpoint_artifact,created_utc,"
                "updated_utc) VALUES(?,'raw_simulation','present',?,'t','t')", (raw, saved))
        store = DecisionStore(repo, Log(), {"campaign_id": campaign_id, "spec": SPEC})
        created = store.enqueue_seeds(campaign_id, law, 4096, seeds=3,
                                      queue_order=QUEUE_ORDER[2], longer=True)
        assert created == 3
        rows = repo.conn.execute("SELECT seed, spec_json FROM jobs WHERE campaign_id=? AND stage LIKE 'longer%' "
                                 "ORDER BY seed", (campaign_id,)).fetchall()
        asked = [json.loads(row["spec_json"])["execution"] for row in rows]
        assert [execution["sweeps_multiplier"] for execution in asked] == [128] * 3, "twice the longest run the start made"
        assert [execution.get(RESUME_FROM) for execution in asked] == [
            {"artifact": "saved0", "input": "raw0"}, {"artifact": "saved1", "input": "raw1"}, None], (
            "a run whose saved state was let go starts over; the others go on from their own")


def test_a_size_whose_longer_chain_ran_says_so_while_the_base_block_is_not_whole(isolated_postgres_schema):
    from graph_scale_dynamics.db.decision_store import DecisionStore
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    law = dsl.fingerprint(CANDIDATE)
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        campaign_id = str(repo.create_campaign(SPEC, search_seed=1)["campaign_id"])
        repo.insert_candidate(law, campaign_id, CANDIDATE, "equilibrium", 1, "BASE_BLOCK_RUNNING")
        repo.conn.execute("INSERT INTO rung_summaries(campaign_id,candidate_id,n,analysis_version,summary_json,"
                          "created_utc) VALUES(?,?,?,?,?,?)", (campaign_id, law, 64, ANALYSIS_VERSION, "{}", "t"))
        repo.insert_job(job_id="longer-0", campaign_id=campaign_id, candidate_id=law, kind="simulate",
                        stage="longer_n64_x128", n=64, seed=0, replicate=0, spec={}, priority=1, requested_by="test")
        repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id='longer-0'")
        evidence = DecisionStore(repo, Log(), {"campaign_id": campaign_id, "spec": SPEC}).law_evidence(campaign_id, law)
        assert evidence["phenotype"] is None and list(evidence["entries"]) == [64], "the base block is not whole"
        assert evidence["longer_chains"] == [64], (
            "a rung whose longer chain ran is read as such, or the engine buys it again and again, each twice as long")
