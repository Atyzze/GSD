from __future__ import annotations

import gzip
import json

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

LAW = "law-seconds".ljust(64, "0")
WHEN = "2026-12-12T02:00:00Z"
N = 1024


def _envelope() -> dict:
    from tests.support import chains as C
    moved = {"parts": {"moves": 5000, "evaluations": 5000, "changes": 1200, "lists": 30, "entries": 400, "tests": 900}}
    final = {"edge_count": 2048, "peak_edge_count": 2300, "mean_degree": 4.0, "max_degree": 9}
    return C.envelope(N, C.chain("empty", init="empty", final=final, termination={"reason": "completed"},
                                 accounting=moved, accepted_moves=1200, seconds=0.75),
                      C.chain("square", init="periodic_square_lattice", final=final,
                              ended={"reason": "mean_degree_cap"}, termination={"reason": "mean_degree_cap"},
                              accounting=moved, accepted_moves=900, seconds=0.0),
                      C.chain("cubic", init="periodic_cubic_quotient", skipped=True), seed=1)


def _run(repo, store, campaign, job, summed):
    from graph_scale_dynamics.artifact_store.retention import compact_payload
    raw, compact = "a" * 64, store.put_json(compact_payload(_envelope(), {}))[0]
    repo.insert_job(job_id=job, campaign_id=campaign, candidate_id=LAW, kind="simulate", stage="rung_n1024",
                    n=N, seed=1, replicate=0, spec={}, priority=64, requested_by="test", sealed=False)
    repo.conn.execute("UPDATE jobs SET status='done', result_artifact=? WHERE job_id=?", (raw, job))
    for digest in (raw, compact):
        repo.conn.execute("INSERT INTO artifacts(artifact_hash,size_bytes,media_type,producer_job,meta_json,"
                          "created_utc) VALUES(?,?,?,?,?,?)", (digest, 1, "application/json", job, "{}", WHEN))
    repo.conn.execute("INSERT INTO artifact_retention(artifact_hash,storage_class,body_state,compact_artifact,"
                      "created_utc,updated_utc) VALUES(?,?,?,?,?,?)",
                      (raw, "raw_simulation", "transient", compact, WHEN, WHEN))
    if summed is not None:
        repo.conn.execute("INSERT INTO measurements(campaign_id,analysis_id,candidate_id,n,seed,start,analysis_version,"
                          "input_artifact,metrics_json,created_utc) VALUES(?,?,?,?,?,'empty',?,?,?,?)",
                          (campaign, "analysis-1", LAW, N, 1, "analysis-test", raw,
                           json.dumps({"chain_mixing": {"chain_seconds": summed}}), WHEN))


def _rows(repo, campaign, blobs):
    from graph_scale_dynamics.reporting.study_tables import tables
    found = tables(repo, [campaign], blobs=blobs)
    return {row["chain"]: row for row in
            (json.loads(line) for line in gzip.decompress(found["chains.ndjson.gz"]).splitlines())}


def test_a_chain_that_ended_in_an_earlier_chunk_keeps_the_seconds_it_ran(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.db.repo import Repo, init_db
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    try:
        store = BlobStore(tmp_path / "blobs")
        campaign = str(repo.create_campaign({"name": "seconds"}, search_seed=3)["campaign_id"])
        repo.insert_candidate(LAW, campaign, {"terms": []}, "equilibrium", 1, "BASE_BLOCK_RUNNING")
        _run(repo, store, campaign, "job-a", {"empty": 6.5, "square": 2.25})
        rows = _rows(repo, campaign, tmp_path / "blobs")
        assert rows["square"]["seconds"] == 2.25, (
            "the square chain hit the cap in an earlier chunk and was carried through the last one at 0 s: "
            "its time is every chunk it ran, as the run sums it")
        assert rows["empty"]["seconds"] == 6.5 and rows["cubic"]["seconds"] is None
        assert rows["square"]["ran"] and rows["square"]["moves"] == 5000
    finally:
        repo.close()


def test_a_run_with_no_reading_keeps_its_last_chunk_s_seconds(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.db.repo import Repo, init_db
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    try:
        store = BlobStore(tmp_path / "blobs")
        campaign = str(repo.create_campaign({"name": "seconds"}, search_seed=3)["campaign_id"])
        repo.insert_candidate(LAW, campaign, {"terms": []}, "equilibrium", 1, "BASE_BLOCK_RUNNING")
        _run(repo, store, campaign, "job-a", None)
        rows = _rows(repo, campaign, tmp_path / "blobs")
        assert (rows["empty"]["seconds"], rows["square"]["seconds"]) == (0.75, 0.0)
    finally:
        repo.close()
