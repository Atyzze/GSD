from __future__ import annotations

import json

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

LAW = "b" * 64
CHAINS = [{"start": "empty", "init": "empty", "skipped": False, "ended": False, "termination": None,
           "accepted_moves": 120, "seconds": 0.5,
           "final": {"edge_count": 70, "peak_edge_count": 75, "max_degree": 5, "mean_degree": 2.1875},
           "parts": {"moves": 6400, "evaluations": 12}},
          {"start": "square", "init": "given", "skipped": False, "ended": False, "termination": None,
           "accepted_moves": 10, "seconds": 2.0,
           "final": {"edge_count": 0, "peak_edge_count": 128, "max_degree": 0, "mean_degree": 0.0},
           "parts": {"moves": 6400, "evaluations": 12}},
          {"start": "cubic", "init": "given", "skipped": True, "ended": False, "termination": "skipped",
           "accepted_moves": None, "seconds": None, "final": {}, "parts": None}]


def _campaign(repo, tmp_path) -> str:
    from tests.integration.slice_driver import every_chain_spec
    spec = json.loads(every_chain_spec(tmp_path / "spec.json").read_text())
    campaign_id = str(repo.create_campaign(spec, search_seed=1)["campaign_id"])
    repo.insert_candidate(LAW, campaign_id, {"terms": [{"op": "edge_count", "params": {}, "coeff": {
        "c0": 0.5, "scale": "one"}}], "dynamics": {"kind": "metropolis", "beta": 1.0}}, "metropolis", 1,
        "BASE_BLOCK_RUNNING")
    return campaign_id


def _finished(repo, campaign_id: str, job_id: str, seed: int) -> None:
    repo.insert_job(job_id=job_id, campaign_id=campaign_id, candidate_id=LAW, kind="simulate", stage="base", n=64,
                    seed=seed, spec={"execution": {"sweeps_multiplier": 1}})
    repo.conn.execute("UPDATE jobs SET status='leased',lease_owner='w',lease_generation=1 WHERE job_id=?", (job_id,))
    assert repo.commit_job_result(job_id=job_id, owner="w", lease_generation=1, digest=f"{job_id:0<64}"[:64],
                                  size=10, media_type="application/json", meta={"sweeps_multiplier": 1},
                                  analysis_version=repo.campaign_analysis_contract(campaign_id),
                                  chains={"chains": CHAINS, "execution_key": "x1"})


def _attempt(repo, job_id: str, number: int, started: str, finished: str, peak: int, error: str | None = None):
    repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,worker,started_utc,finished_utc,exit_code,"
                      "wall_seconds,peak_pss_bytes,error_class) VALUES(?,?,?,?,?,?,?,?,?,?)",
                      (f"{job_id}-{number}", job_id, number, "w", started, finished, 0 if error is None else 1,
                       600.0, peak, error))


def test_each_start_s_cells_are_grouped_in_the_folder_and_a_seed_s_memory_is_its_last_whole_attempt_s(
        isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.observability import start_table as T
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        campaign = _campaign(repo, tmp_path)
        for job, seed in (("job-a", 0), ("job-b", 0), ("job-c", 1)):
            _finished(repo, campaign, job, seed)
        _attempt(repo, "job-a", 1, "2026-12-08T07:00:00Z", "2026-12-08T07:10:00Z", 900_000_000,
                 error="preempted_fleet_paused")
        _attempt(repo, "job-a", 2, "2026-12-08T07:20:00Z", "2026-12-08T07:30:00Z", 50_000_000)
        _attempt(repo, "job-c", 1, "2026-12-08T08:55:00Z", "2026-12-08T09:05:00Z", 70_000_000)
        found = T.reading(repo, [campaign])
        assert found["campaigns"] == [campaign] and found["starts"] == ["empty", "square"], (
            "a start skipped is not a start that ran")
        assert found["sizes"] == [64]
        assert found["cells"]["empty"]["64"] == {"chains": 3, "empty_share": 0.0, "seconds_median": 0.5,
                                                 "seconds_p90": 0.5, "seconds_total": 1.5, "moves_median": 6400,
                                                 "mean_degree_median": round(2 * 70 / 64, 3)}
        assert found["cells"]["square"]["64"]["empty_share"] == 1.0, "a chain ended with no edge is an empty end"
        assert found["memory"] == {"64": {"seeds": 2, "median_bytes": 50_000_000, "most_bytes": 70_000_000}}, (
            "the interrupted attempt's 900 MB is not the seed's: its last whole attempt's 50 MB is")
        assert T.reading(repo)["campaigns"] == [], "the every-chain slice is not a blind campaign"
        from graph_scale_dynamics.operations import rows
        assert T.table_of(T.cells_of(rows.chain_runs(repo, campaign=campaign)), [])["cells"] == found["cells"], (
            "a bundle's chains rows give the cells the folder's grouped query gives")


def test_the_runs_of_an_hour_are_the_runs_that_touch_it(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import rows
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        campaign = _campaign(repo, tmp_path)
        for job, seed in (("job-a", 0), ("job-b", 0), ("job-c", 1)):
            _finished(repo, campaign, job, seed)
        repo.insert_job(job_id="job-q", campaign_id=campaign, candidate_id=LAW, kind="simulate", stage="base", n=64,
                        seed=2, spec={"execution": {"sweeps_multiplier": 1}})
        for job, created in (("job-a", "2026-12-08T07:00:00Z"), ("job-b", "2026-12-08T06:00:00Z"),
                             ("job-c", "2026-12-08T08:50:00Z"), ("job-q", "2026-12-08T05:00:00Z")):
            repo.conn.execute("UPDATE jobs SET created_utc=? WHERE job_id=?", (created, job))
        _attempt(repo, "job-a", 1, "2026-12-08T07:00:00Z", "2026-12-08T07:10:00Z", 1)
        _attempt(repo, "job-c", 1, "2026-12-08T08:55:00Z", "2026-12-08T09:05:00Z", 1)
        every = rows.runs(repo)
        near = rows.runs(repo, since="2026-12-08T09:00:00Z")
        assert {r["job_id"] for r in every} == {"job-a", "job-b", "job-c", "job-q"}
        assert sorted(r["job_id"] for r in near) == ["job-c", "job-q"], (
            "a run ended before the hour is left out; one that ended in it, and one still queued, are read")
