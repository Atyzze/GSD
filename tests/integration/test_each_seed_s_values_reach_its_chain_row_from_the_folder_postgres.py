from __future__ import annotations

import json

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

LAW = "law-values".ljust(64, "0")
WHEN = "2026-12-19T19:00:00Z"
N = 1024


def _envelope(seed: int) -> dict:
    from tests.support import chains as C
    final = {"edge_count": 2048, "peak_edge_count": 2048, "mean_degree": 4.0, "max_degree": 4}
    parts = {"parts": {"moves": 5000, "evaluations": 5000, "changes": 0, "lists": 0, "entries": 0, "tests": 0}}
    return C.envelope(N, C.chain("empty", init="empty", final=final, termination={"reason": "completed"}, accounting=parts,
                                 accepted_moves=0, seconds=0.5),
                      C.chain("square", init="periodic_square_lattice", final=final, termination={"reason": "completed"},
                              accounting=parts, accepted_moves=0, seconds=0.5), seed=seed)


def _metrics(d_s: float) -> dict:
    return {"d_s": {"valid": True, "value": d_s, "se": 0.01, "reason": "x" * 2000}, "d_V": {"valid": False, "refusal": "TOO_SMALL"},
            "half_volume_radius": 7.0, "small_world": {"flag": True},
            "chain_probes": {"square": {"d_s": {"valid": True, "value": 2.0, "se": 0.0}, "small_world": False}},
            "census": {"square": {"contract": "structure-census-3", "edges": 2048, "seconds": 0.1, "squares": 1024}}}


def _run(repo, store, campaign, job, seed):
    from graph_scale_dynamics.artifact_store.retention import compact_payload
    raw = f"{seed:064x}"
    compact = store.put_json(compact_payload(_envelope(seed), {}))[0]
    repo.insert_job(job_id=job, campaign_id=campaign, candidate_id=LAW, kind="simulate", stage="rung_n1024",
                    n=N, seed=seed, replicate=0, spec={}, priority=64, requested_by="test", sealed=False)
    repo.conn.execute("UPDATE jobs SET status='done', result_artifact=? WHERE job_id=?", (raw, job))
    for digest in (raw, compact):
        repo.conn.execute("INSERT INTO artifacts(artifact_hash,size_bytes,media_type,producer_job,meta_json,"
                          "created_utc) VALUES(?,?,?,?,?,?)", (digest, 1, "application/json", job, "{}", WHEN))
    repo.conn.execute("INSERT INTO artifact_retention(artifact_hash,storage_class,body_state,compact_artifact,"
                      "created_utc,updated_utc) VALUES(?,?,?,?,?,?)", (raw, "raw_simulation", "transient", compact, WHEN, WHEN))
    return raw


def _measure(repo, campaign, raw, seed, analysis, when, d_s):
    repo.conn.execute("INSERT INTO measurements(campaign_id,analysis_id,candidate_id,n,seed,start,analysis_version,"
                      "input_artifact,metrics_json,created_utc) VALUES(?,?,?,?,?,'empty',?,?,?,?)",
                      (campaign, analysis, LAW, N, seed, "analysis-test", raw, json.dumps(_metrics(d_s)), when))


def test_each_seed_s_newest_measurement_reaches_its_chain_rows_in_the_bundle_and_through_the_dex_s_cache(isolated_postgres_schema,
                                                                                                       tmp_path):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex_kept as K
    from graph_scale_dynamics.reporting import study_tables as T
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    try:
        store = BlobStore(tmp_path / "blobs")
        campaign = str(repo.create_campaign({"name": "values"}, search_seed=3)["campaign_id"])
        repo.insert_candidate(LAW, campaign, {"terms": []}, "equilibrium", 1, "BASE_BLOCK_RUNNING")
        raw = _run(repo, store, campaign, "job-a", 1)
        _run(repo, store, campaign, "job-b", 2)
        before = {(row["job_id"], row["chain"]): row for row in T.chain_rows(repo, [campaign], store)}
        assert all(row["probes"] is None and row["census"] is None for row in before.values()), "not measured yet"
        _measure(repo, campaign, raw, 1, "analysis-1", WHEN, 1.9)
        _measure(repo, campaign, raw, 1, "analysis-2", "2026-12-19T20:00:00Z", 2.1)
        rows = {(row["job_id"], row["chain"]): row for row in T.chain_rows(repo, [campaign], store)}
        empty, square = rows[("job-a", "empty")], rows[("job-a", "square")]
        assert empty["probes"] == {"d_s": {"value": 2.1, "se": 0.01}, "d_V": {"refusal": "TOO_SMALL"}, "d_B": {}, "d_w": {},
                                   "reach": 7.0, "small_world": True, "analysis_version": "analysis-test"}, "its newest measurement"
        assert square["probes"]["d_s"] == {"value": 2.0, "se": 0.0} and square["probes"]["small_world"] is False
        assert square["census"] == {"contract": "structure-census-3", "edges": 2048, "squares": 1024} and empty["census"] is None
        assert rows[("job-b", "empty")]["probes"] is None, "a seed not yet measured"
        kept = K.opened(tmp_path, build=1109, science="s")
        first = {(row["job_id"], row["chain"]): row["probes"] for row in T.chain_rows(repo, [campaign], store, kept=kept)}
        assert first[("job-a", "empty")] == empty["probes"] and kept.made[K.VALUES] == 1 and kept.save()
        later = K.opened(tmp_path, build=1109, science="s")
        again = {(row["job_id"], row["chain"]): row["probes"] for row in T.chain_rows(repo, [campaign], store, kept=later)}
        assert again == first and later.used[K.VALUES] == 1 and later.made[K.VALUES] == 0, "kept, not parsed again"
        _measure(repo, campaign, f"{2:064x}", 2, "analysis-3", "2026-12-19T21:00:00Z", 1.5)
        third = {(row["job_id"], row["chain"]): row["probes"] for row in T.chain_rows(repo, [campaign], store, kept=later)}
        assert third[("job-b", "empty")]["d_s"] == {"value": 1.5, "se": 0.01} and later.made[K.VALUES] == 1, (
            "a seed measured after the last write is read at the next")
    finally:
        repo.close()
