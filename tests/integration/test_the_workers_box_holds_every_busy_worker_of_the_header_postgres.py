from __future__ import annotations

import json

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

LATER = "2999-01-01T00:00:00Z"
NOW = "2026-12-22T12:00:00Z"
SPEC = {"dsl_version": 1, "init": "empty", "terms": [{"coeff": {"c0": -0.5, "scale": "one"}, "op": "triangle_count", "params": {}}],
        "dynamics": {"kind": "equilibrium", "beta": 1.0, "locality": 0.3, "sweeps": 30, "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}}}


def _law(repo, campaign: str, letter: str, coefficient: float) -> str:
    law = letter * 64
    spec = json.loads(json.dumps(SPEC))
    spec["terms"][0]["coeff"]["c0"] = coefficient
    repo.insert_candidate(law, campaign, spec, "equilibrium", 1, "BASE_BLOCK_RUNNING")
    return law


def _job(repo, campaign: str, law: str, start: str, n: int, status: str) -> str:
    job = f"{campaign}-{law[:4]}-{start}-{n}-{status}"
    repo.insert_job(job_id=job, campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=n, start=start, seed=0, replicate=0,
                    spec={}, priority=100, requested_by="test")
    repo.conn.execute("UPDATE jobs SET status=?, lease_owner=? WHERE job_id=?", (status, f"worker-{job}", job))
    return job


def _probe(repo, campaign: str, law: str, job: str, status: str) -> None:
    repo.conn.execute("INSERT INTO artifacts(artifact_hash,size_bytes,media_type,producer_job,meta_json,created_utc) VALUES(?,1,'x',?,'{}',?)",
                      (f"a-{job}", job, NOW))
    repo.conn.execute("INSERT INTO analysis_queue(campaign_id,input_artifact,analysis_version,candidate_id,n,seed,start,producer_job,status,"
                      "lease_expires_utc,created_utc,updated_utc) VALUES(?,?,'v',?,256,0,'cubic',?,?,?,?,?)",
                      (campaign, f"a-{job}", law, job, status, LATER if status == "leased" else None, NOW, NOW))


def test_every_run_probe_rebuild_and_film_under_way_is_a_row_whatever_its_campaign(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import films
    from graph_scale_dynamics.services.api.overview import build_fast_overview
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        blind, dex = (str(repo.create_campaign({"name": name, "ladder": [64, 256, 1024]}, search_seed=seed)["campaign_id"])
                      for name, seed in (("the blind draw", 1), ("the dex", 2)))
        drawn, checked, filmed, idle = (_law(repo, campaign, letter, value) for campaign, letter, value in (
            (blind, "a", -0.1), (dex, "b", -0.2), (blind, "c", -0.3), (dex, "d", -0.4)))
        assert build_fast_overview(repo, blind)["active"] == [], "nothing under way: no row"
        _job(repo, blind, drawn, "empty", 64, "leased")
        for start in ("empty", "cubic"):
            _job(repo, dex, checked, start, 256, "leased")
        _probe(repo, dex, checked, _job(repo, dex, checked, "cubic", 1024, "done"), "leased")
        _job(repo, dex, idle, "empty", 64, "queued")
        _probe(repo, dex, idle, _job(repo, dex, idle, "cubic", 64, "done"), "queued")
        repo.conn.execute("INSERT INTO candidate_evidence_rebuilds(campaign_id,candidate_id,analysis_version,status,lease_expires_utc,created_utc,"
                          "updated_utc) VALUES(?,?,'v','leased',?,?,?)", (blind, drawn, LATER, NOW, NOW))
        repo.conn.execute("INSERT INTO auxiliary_attempts(auxiliary_attempt_id,work_kind,campaign_id,candidate_id,status,submitted_utc,started_utc,"
                          "metadata_json) VALUES('film-1',?,?,?,?,?,?,?)",
                          (films.WORK_KIND, blind, filmed, films.RUNNING, NOW, NOW, json.dumps({"n": 256, "start": "bcc", "seed": 4})))
        shown = {open_on: build_fast_overview(repo, open_on) for open_on in (blind, dex)}
    for overview in shown.values():
        busy, rows = overview["compute_utilization"], {(row["campaign_id"], row["candidate_id"]): row for row in overview["active"]}
        assert set(rows) == {(blind, drawn), (dex, checked), (blind, filmed)}, "a law that only waits is no worker's work"
        work = [one for row in rows.values() for one in (*row["running"], *row["probing"], *row["filming"])]
        assert len(work) == 6 == busy["simulation_busy"] + busy["analysis_busy"] + busy["film_busy"], "a row a busy worker, one for one"
        assert sorted((run["start"], run["n"]) for run in rows[(dex, checked)]["running"]) == [("cubic", 256), ("empty", 256)]
        assert [probe["start"] for probe in rows[(dex, checked)]["probing"]] == ["cubic"]
        assert [probe.get("joins") for probe in rows[(blind, drawn)]["probing"]] == [True], "the join of a law's readings is a worker's work too"
        assert [(film["start"], film["n"], film["seed"]) for film in rows[(blind, filmed)]["filming"]] == [("bcc", 256, 4)]
