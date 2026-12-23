from __future__ import annotations

import json

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")


def _ended(repo, campaign: str, law: str, n: int, seed: int, moves_a_node: float, *, status: str = "done") -> str:
    job = f"job-{campaign}-{law[:8]}-{n}-{seed}"
    repo.insert_job(job_id=job, campaign_id=campaign, candidate_id=law, kind="simulate", stage=f"rung_n{n}", n=n,
                    seed=seed, spec={}, priority=n)
    if status != "done":
        repo.conn.execute("UPDATE jobs SET status=? WHERE job_id=?", (status, job))
        return job
    repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (job,))
    chains = [{"start": "empty", "parts": {"moves": int(moves_a_node * n)}},
              {"start": "square", "parts": {"moves": int(moves_a_node * n / 2)}}]
    repo.conn.execute("INSERT INTO seed_chains(job_id,campaign_id,candidate_id,n,seed,start,replicate,sweeps_multiplier,"
                      "execution_key,result_artifact,chains_json,created_utc) VALUES(?,?,?,?,?,'empty',?,?,?,?,?,?)",
                      (job, campaign, law, n, seed, 0, 1, "k", f"art-{job}", json.dumps(chains),
                       "2026-12-12T00:00:00Z"))
    return job


def test_the_floor_is_the_most_a_smaller_size_from_its_start_ran_and_waits_on_one_still_running(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import study_map
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling import pressed as P
    from graph_scale_dynamics.scheduling import run_length_floor as F
    from tests.integration.test_a_push_keeps_the_seeds_a_law_already_ran_postgres import H12, ROOT, SURVEY
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "178"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        one, two = sorted((str(c["campaign_id"]) for c in repo.all_campaigns()
                           if c["spec"]["study_design"]["kind"] == "blind"), key=int)[:2]
        law = study_map._insert(repo, one, H12)
        assert study_map._insert(repo, two, H12) == law
        other = study_map._insert(repo, one, dict(H12, dynamics=dict(H12["dynamics"], beta=0.5)))
        sweeps = int(H12["dynamics"]["sweeps"])
        _ended(repo, one, law, 256, 0, 64 * sweeps)
        _ended(repo, one, law, 1024, 0, 16 * sweeps)
        _ended(repo, two, law, 4096, 1, 32 * sweeps)
        _ended(repo, one, other, 4096, 0, 128 * sweeps)
        found = F.floor_now(repo, law, 16384, 1024, sweeps, "empty")
        assert found == {"floor": 32, "moves_a_node": 32.0 * sweeps, "waiting": 0}, (
            "the most moves a node from 1,024 up, in any campaign, as the runs' committed chains say; 256 not counted")
        assert F.floor_now(repo, law, 4096, 1024, sweeps, "empty")["floor"] == 16, "a size's own runs never set its floor"
        assert F.floor_now(repo, "c" * 64, 65536, 1024, sweeps, "empty") == {"floor": None, "moves_a_node": None, "waiting": 0}
        running = _ended(repo, two, law, 4096, 2, 0, status="leased")
        assert F.floor_now(repo, law, 16384, 1024, sweeps, "empty")["waiting"] == 1, "a smaller size still running is waited on"
        repo.conn.execute("UPDATE jobs SET status='queued' WHERE job_id=?", (running,))
        assert F.floor_now(repo, law, 16384, 1024, sweeps, "empty")["waiting"] == 1, "and one queued where a worker may take it"
        pressed = lambda: F.floor_now(repo, law, 16384, 1024, sweeps, "empty", pressed_for=True)["waiting"]
        assert pressed() == 0, "a seed pressed for runs before what is only queued: waiting for that would hold it to the end of its budget"
        repo.conn.execute("UPDATE jobs SET requested_by=? WHERE job_id=?", (P.BY, running))
        assert pressed() == 1, "one pressed for too is ahead of it"
        repo.conn.execute("UPDATE jobs SET requested_by=NULL, status='leased' WHERE job_id=?", (running,))
        assert pressed() == 1, "and one that runs already is waited on"
        repo.conn.execute("UPDATE jobs SET status='queued' WHERE job_id=?", (running,))
        repo.conn.execute("UPDATE campaign_candidates SET state='DONE' WHERE campaign_id=? AND candidate_id=?",
                          (two, law))
        assert F.floor_now(repo, law, 16384, 1024, sweeps, "empty")["waiting"] == 0, (
            "a seed queued where its law has ended will not run, and is not waited on")


def test_a_job_of_an_armed_campaign_asks_its_floor_and_the_worker_keeps_it_beside_its_child(isolated_postgres_schema,
                                                                                            tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import study_map
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling import pressed as P
    from graph_scale_dynamics.scheduling import run_length_floor as F
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    from tests.integration.test_a_push_keeps_the_seeds_a_law_already_ran_postgres import H12, ROOT, SURVEY
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "178"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        one = sorted((str(c["campaign_id"]) for c in repo.all_campaigns()
                      if c["spec"]["study_design"]["kind"] == "blind"), key=int)[0]
        law = study_map._insert(repo, one, H12)
        sweeps = int(H12["dynamics"]["sweeps"])
        _ended(repo, one, law, 1024, 0, 64 * sweeps)
        armed = dict(repo.campaign(one)["spec"], limits=dict(repo.campaign(one)["spec"].get("limits") or {},
                                                              **{F.KEY: 1024}))
        policy = one_shot_policy(armed, 4096, law, H12)
        assert policy[F.KEY] == 1024 and "min_sweeps_multiplier" not in policy, "no floor fixed when the job is made"
        assert F.KEY not in one_shot_policy(repo.campaign(one)["spec"], 4096, law, H12)
        job = {"candidate_id": law, "n": 4096, "start": "empty", "spec": {"candidate_spec": H12, "execution": {"one_shot": policy}}}
        job_file = tmp_path / "job.json"
        kept = F.keep(repo, job, job_file)
        (tmp_path / "square").mkdir()
        assert F.keep(repo, dict(job, start="square"), tmp_path / "square" / "job.json")["floor"] is None, "another start's runs set it no floor"
        assert kept["floor"] == 64 and F.asker(F.file_for(job_file))() == {"floor": 64, "waiting": 0}
        _ended(repo, one, law, 1024, 1, 0, status="queued")
        assert F.keep(repo, job, job_file)["waiting"] == 1 and F.keep(repo, dict(job, requested_by=P.BY), job_file)["waiting"] == 0
        assert F.keep(repo, dict(job, spec={"candidate_spec": H12, "execution": {"one_shot": {}}}), job_file) is None
