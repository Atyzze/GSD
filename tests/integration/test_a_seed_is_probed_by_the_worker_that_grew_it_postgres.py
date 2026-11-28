from __future__ import annotations

import pytest

from graph_scale_dynamics.db.repo import Repo, init_db
from graph_scale_dynamics.domain.model import content_hash

pytestmark = [pytest.mark.integration, pytest.mark.postgres]

VERSION = "grown-v1"
CAMPAIGN, LAW = "camp-grown", "law-grown"


def _grown(repo, n: int, priority: int) -> tuple[str, str]:
    spec = {"terms": [{"kind": "edge_count", "coefficient": 0.3}],
            "dynamics": {"kind": "metropolis", "beta": 1.0, "sweeps": 2}}
    if not repo.conn.execute("SELECT 1 FROM campaigns WHERE campaign_id=?", (CAMPAIGN,)).fetchone():
        campaign_spec = {"mode": "bounded", "ladder": [64, 256, 1024], "analysis_version": VERSION}
        repo.insert_campaign(CAMPAIGN, campaign_spec, content_hash(campaign_spec))
        repo.insert_candidate(LAW, CAMPAIGN, spec, "metropolis", 1, "DISCOVERY_ACTIVE")
    job, digest = f"job-{n}", f"{n:064d}"
    repo.insert_job(job_id=job, campaign_id=CAMPAIGN, candidate_id=LAW, kind="simulate", stage=f"rung_n{n}", n=n,
                    seed=1, replicate=0, spec={"candidate_spec": spec}, priority=priority, sealed=False,
                    requested_by="906-test")
    claimed = repo.claim_job("executor-grown", ("simulate",), job_id=job)
    assert claimed and repo.commit_job_result(
        job_id=job, owner="executor-grown", lease_generation=claimed["lease_generation"], digest=digest, size=64,
        media_type="application/json", meta={"schema": "raw-simulation-envelope-v1"}, analysis_version=VERSION)
    return job, digest


def test_the_worker_that_grew_a_seed_claims_that_seed_s_probes_before_any_older_one(isolated_postgres_schema):
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    try:
        _older, older_digest = _grown(repo, 64, priority=1)
        grown, digest = _grown(repo, 1024, priority=9)
        mine = repo.claim_analysis_job("executor-grown", VERSION, producer_job=grown)
        assert mine is not None and mine["result_artifact"] == digest, (
            "the seed just grown is probed at once by its own worker, ahead of the queue's order")
        assert repo.claim_analysis_job("executor-other", VERSION, producer_job=grown) is None, "claimed once"
        rest = repo.claim_analysis_job("executor-other", VERSION)
        assert rest is not None and rest["result_artifact"] == older_digest, "the queue is kept for the rest"
    finally:
        repo.close()
