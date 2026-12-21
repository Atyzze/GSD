from __future__ import annotations

import json

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

LAW = "a" * 64
CHAINS = [{"start": "empty", "init": "empty", "skipped": False, "ended": False, "termination": None,
           "accepted_moves": 120, "seconds": 0.5,
           "final": {"edge_count": 70, "peak_edge_count": 75, "max_degree": 5, "mean_degree": 2.1875},
           "parts": {"moves": 6400, "evaluations": 12}},
          {"start": "square", "init": "given", "skipped": True, "ended": False, "termination": "skipped",
           "accepted_moves": None, "seconds": None, "final": {}, "parts": None}]


def _campaign(repo, tmp_path) -> str:
    from tests.integration.slice_driver import every_chain_spec
    spec = json.loads(every_chain_spec(tmp_path / "spec.json").read_text())
    campaign_id = str(repo.create_campaign(spec, search_seed=1)["campaign_id"])
    repo.insert_candidate(LAW, campaign_id, {"terms": [{"op": "edge_count", "params": {}, "coeff": {
        "c0": 0.5, "scale": "one"}}], "dynamics": {"kind": "metropolis", "beta": 1.0}}, "metropolis", 1,
        "BASE_BLOCK_RUNNING")
    return campaign_id


def _finished(repo, campaign_id: str, job_id: str, seed: int, key: str) -> None:
    repo.insert_job(job_id=job_id, campaign_id=campaign_id, candidate_id=LAW, kind="simulate", stage="base", n=64,
                    seed=seed, spec={"execution": {"sweeps_multiplier": 2}})
    repo.conn.execute("UPDATE jobs SET status='leased',lease_owner='w',lease_generation=1 WHERE job_id=?", (job_id,))
    assert repo.commit_job_result(job_id=job_id, owner="w", lease_generation=1, digest=f"{job_id:0<64}"[:64],
                                  size=10, media_type="application/json", meta={"sweeps_multiplier": 2},
                                  analysis_version=repo.campaign_analysis_contract(campaign_id),
                                  chains={"chains": CHAINS, "execution_key": key})


def test_every_seed_s_chains_are_rows_and_a_seed_run_twice_is_one_seed(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import rows
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        campaign = _campaign(repo, tmp_path)
        _finished(repo, campaign, "job-a", 0, "x1")
        _finished(repo, campaign, "job-b", 0, "x1")
        _finished(repo, campaign, "job-c", 1, "x1")
        runs = rows.chain_runs(repo, law=LAW)
        assert [(r["job_id"], r["start"]) for r in runs] == [("job-a", "empty"), ("job-a", "square"),
                                                            ("job-b", "empty"), ("job-b", "square"),
                                                            ("job-c", "empty"), ("job-c", "square")]
        first = runs[0]
        assert (first["final_edges"], first["peak_edges"], first["max_degree"], first["moves"],
                first["accepted_moves"], first["ran"], first["sweeps_multiplier"]) == (70, 75, 5, 6400, 120, True, 2)
        assert runs[1]["ran"] is False and runs[1]["final_edges"] is None
        seeds = rows.seeds(repo, law=LAW)
        assert [(s["seed"], s["start"], s["runs"]) for s in seeds] == [
            (0, "empty", 2), (1, "empty", 1)], "a seed run twice is one seed, run twice"
        laws = repo.conn.execute("SELECT law FROM laws").fetchall()
        assert [r["law"] for r in laws] == [LAW]
        batches = repo.conn.execute("SELECT batch_id,role FROM batches").fetchall()
        assert [r["batch_id"] for r in batches] == [campaign]
        held = repo.conn.execute("SELECT batch_id,law,state FROM batch_laws").fetchall()
        assert [(r["batch_id"], r["law"], r["state"]) for r in held] == [(campaign, LAW, "BASE_BLOCK_RUNNING")]


def test_each_start_s_probes_are_a_reading_and_each_start_over_its_seeds_a_rung_reading(isolated_postgres_schema,
                                                                                         tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import rows
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        campaign = _campaign(repo, tmp_path)
        version = repo.campaign_analysis_contract(campaign)
        _finished(repo, campaign, "job-a", 0, "x1")
        artifact = f"{'job-a':0<64}"[:64]
        measured = {"empty": {"d_s": {"valid": True, "d_s": 2.1, "se": 0.01}, "d_V": {"valid": False, "refusal": "X"},
                              "d_B": {"valid": True, "d_B": 2.3, "se": 0.05}, "d_w": {"valid": True, "d_w": 2.6, "se": None},
                              "half_volume_radius": 4.0, "chain_probes": {}},
                    "square": {"chain_probes": {"square": {"d_s": {"valid": True, "value": 1.98, "se": 0.02},
                                                           "half_volume_radius": 3.0}}},
                    "given": {"chain_probes": {"given": {"d_s": {"valid": False, "value": None, "se": None}}}}}
        for start, metrics in measured.items():
            repo.conn.execute(
                "INSERT INTO measurements(campaign_id,analysis_id,candidate_id,n,seed,start,analysis_version,input_artifact,"
                "metrics_json,created_utc) VALUES(?,?,?,?,?,?,?,?,?,?)",
                (campaign, f"an-{start}", LAW, 64, 0, start, version, artifact, json.dumps(metrics), "2026-12-03T00:00:00Z"))
        read = {r["start"]: r for r in rows.readings(repo, law=LAW)}
        assert sorted(read) == ["empty", "given", "square"]
        assert (read["empty"]["d_s"], read["empty"]["d_s_se"], read["empty"]["d_v"]) == (2.1, 0.01, None), (
            "a run's own start is kept under each probe's own key, as the estimators write it")
        assert (read["empty"]["d_b"], read["empty"]["d_b_se"], read["empty"]["d_w"], read["empty"]["d_w_se"]) == (
            2.3, 0.05, 2.6, None)
        assert (read["square"]["d_s"], read["square"]["half_volume_radius"]) == (1.98, 3.0)
        assert read["given"]["d_s"] is None
        summary = {"n": 64, "seeds": 3, "empty": {"d_s": {"mean": 2.05, "se": 0.03}, "mean_degree": {"mean": 4.0}},
                   "given": {"mean_degree": {"mean": 3.5}, "giant_fraction": {"mean": 0.9}},
                   "more_given": {"square": {"d_s": {"mean": 2.0, "se": 0.01}, "mean_degree": {"mean": 4.0}}}}
        repo.conn.execute(
            "INSERT INTO rung_summaries(campaign_id,candidate_id,n,analysis_version,summary_json,created_utc) "
            "VALUES(?,?,?,?,?,?)", (campaign, LAW, 64, version, json.dumps(summary), "2026-12-03T00:00:00Z"))
        rungs = {r["start"]: r for r in rows.rung_readings(repo, law=LAW)}
        assert sorted(rungs) == ["empty", "given", "square"], "every start, the numbers beside them left out"
        assert (rungs["empty"]["d_s"], rungs["empty"]["d_s_se"], rungs["empty"]["mean_degree"]) == (2.05, 0.03, 4.0)
        assert (rungs["given"]["giant_fraction"], rungs["square"]["d_s"]) == (0.9, 2.0)
