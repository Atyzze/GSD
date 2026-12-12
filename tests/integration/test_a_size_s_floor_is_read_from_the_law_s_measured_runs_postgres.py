from __future__ import annotations

import json

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")


def _measured(repo, campaign: str, law: str, n: int, seed: int, final_multiplier) -> None:
    metrics = {"health": {"rung_terminal": {"final_multiplier": final_multiplier}}} if final_multiplier else {}
    job = f"job-{campaign}-{law[:8]}-{n}-{seed}"
    repo.insert_job(job_id=job, campaign_id=campaign, candidate_id=law, kind="simulate", stage=f"rung_n{n}", n=n,
                    seed=seed, spec={}, priority=n)
    repo.conn.execute("INSERT INTO artifacts(artifact_hash,size_bytes,media_type,producer_job,meta_json,created_utc) "
                      "VALUES(?,?,?,?,?,?)", (f"art-{job}", 1, "application/octet-stream", job, "{}",
                                              "2026-12-12T00:00:00Z"))
    repo.conn.execute(
        "INSERT INTO measurements(campaign_id,analysis_id,candidate_id,n,seed,analysis_version,input_artifact,"
        "metrics_json,created_utc) VALUES(?,?,?,?,?,?,?,?,?)",
        (campaign, f"a-{job}", law, n, seed, "analysis-5.3.0", f"art-{job}",
         json.dumps(metrics), "2026-12-12T00:00:00Z"))


def test_the_floor_is_the_most_a_smaller_size_from_its_start_reached_in_any_campaign(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import study_map
    from graph_scale_dynamics.operations import study_design as SD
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
        _measured(repo, one, law, 256, 0, 64)
        _measured(repo, one, law, 1024, 0, 16)
        _measured(repo, two, law, 4096, 1, 32)
        _measured(repo, two, law, 4096, 2, None)
        _measured(repo, one, law, 65536, 0, 2)
        _measured(repo, one, other, 4096, 0, 128)
        armed = {"limits": {F.KEY: 1024}}
        assert F.floor_of(repo, armed, law, 16384) == 32, "the most from 1,024 up, in any campaign; 256 not counted"
        assert F.floor_of(repo, armed, law, 4096) == 16, "a size's own runs never set its floor"
        assert F.floor_of(repo, armed, law, 65536) == 32
        assert F.floor_of(repo, armed, "c" * 64, 65536) is None, "a law with no smaller run measured has none"
        assert F.floor_of(repo, {"limits": {}}, law, 65536) is None
