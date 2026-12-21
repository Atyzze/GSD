from __future__ import annotations

import json
from pathlib import Path

import pytest

from tests.support.starts import EVERY

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
LAW = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.188203, "kind": "equilibrium", "locality": 0.357622,
                    "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30},
       "terms": [{"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}}]}


def test_a_point_is_bought_whole_and_read_once_every_run_and_probe_of_it_has_ended(isolated_postgres_schema, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    from graph_scale_dynamics.operations import focus, zone_search
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "181"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        state = focus.load(repo)
        campaign = zone_search.edges_campaign(repo, state, tree=ROOT)
        focus.save(repo, state)
        spec = repo.campaign(campaign)["spec"]
        assert zone_search.owned(spec) and spec["ladder"] == [64, 256, 1024, 4096, 16384]
        law = zone_search.bought(repo, campaign, LAW, 4096)

        def jobs(status=None):
            rows = repo.conn.execute("SELECT n, status FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate'",
                                     (campaign, law)).fetchall()
            return sorted(int(r["n"]) for r in rows if status is None or r["status"] == status)

        whole = 3 * len(EVERY)
        assert jobs() == [n for n in (64, 256, 1024, 4096) for _run in range(whole)], (
            "every size to 4,096, three seeds of every start each, at once")
        assert jobs() == jobs("queued") and repo.candidate(law, campaign)["state"] == "EXTENDING"
        assert zone_search.bought(repo, campaign, LAW, 4096) == law and len(jobs()) == 4 * whole, "bought once"
        assert zone_search.reading(repo, campaign, law, 4096) is None, "its runs wait for a worker: not read"
        repo.conn.execute("UPDATE jobs SET status='done' WHERE campaign_id=? AND candidate_id=? AND n<4096", (campaign, law))
        assert zone_search.reading(repo, campaign, law, 4096) is None, "4,096 not run yet"
        repo.conn.execute("UPDATE jobs SET status='done' WHERE campaign_id=? AND candidate_id=?", (campaign, law))
        unread = zone_search.reading(repo, campaign, law, 4096)
        assert unread == {"kind": "stopped: no run of N=4,096 was read", "curves": {}}, "run and never probed: said so"
        monkeypatch.setattr(focus, "kinds", lambda _repo, _campaign, _law, **_k: {4096: "still", 16384: "still"})
        for n in (64, 256, 1024, 4096):
            repo.conn.execute(
                "INSERT INTO rung_summaries(campaign_id,candidate_id,n,analysis_version,summary_json,created_utc) "
                "VALUES(?,?,?,?,?,?)", (campaign, law, n, ANALYSIS_VERSION,
                                        json.dumps({"mean_degree": {"mean": 4.0}, "seeds": 3}), "2026-11-28T22:00:00Z"))
        found = zone_search.reading(repo, campaign, law, 4096)
        assert found["kind"] == "still" and found["curves"]["mean_degree"]["form"] == "constant" and found["print"] is None
        job = repo.conn.execute("SELECT job_id FROM jobs WHERE campaign_id=? AND candidate_id=? AND n=4096 LIMIT 1",
                                (campaign, law)).fetchone()["job_id"]
        repo.conn.execute("INSERT INTO artifacts(artifact_hash,size_bytes,media_type,producer_job,meta_json,created_utc) "
                          "VALUES(?,?,?,?,?,?)", ("a" * 64, 1, "application/json", job, "{}", "2026-11-28T22:00:00Z"))
        repo.conn.execute(
            "INSERT INTO analysis_queue(campaign_id,input_artifact,analysis_version,candidate_id,n,seed,start,producer_job,"
            "status,created_utc,updated_utc) VALUES(?,?,?,?,?,?,'empty',?,?,?,?)",
            (campaign, "a" * 64, ANALYSIS_VERSION, law, 4096, 0, job, "queued", "2026-11-28T22:00:00Z",
             "2026-11-28T22:00:00Z"))
        assert zone_search.reading(repo, campaign, law, 4096) is None, "a probe of it still waits: not read"
        repo.conn.execute("UPDATE analysis_queue SET status='done' WHERE campaign_id=? AND candidate_id=?", (campaign, law))
        repo.conn.execute(
            "INSERT INTO candidate_evidence_rebuilds(campaign_id,candidate_id,analysis_version,status,"
            "requested_measurement_count,requested_newest_utc,created_utc,updated_utc) VALUES(?,?,?,'queued',?,?,?,?)",
            (campaign, law, ANALYSIS_VERSION, 1, "2026-11-28T22:00:00Z", "2026-11-28T22:00:00Z", "2026-11-28T22:00:00Z"))
        assert zone_search.reading(repo, campaign, law, 4096) is None, "its probes read, its sizes not yet summed: not read"
        repo.conn.execute("UPDATE candidate_evidence_rebuilds SET status='done' WHERE campaign_id=? AND candidate_id=?",
                          (campaign, law))
        assert zone_search.reading(repo, campaign, law, 4096)["kind"] == "still"
        assert zone_search.bought(repo, campaign, LAW, 16384) == law
        assert jobs("queued") == [16384] * whole and len(jobs()) == 5 * whole, "an edge's law gets 16,384 added, nothing run again"
        assert zone_search.reading(repo, campaign, law, 16384) is None
        assert zone_search.reading(repo, campaign, law, 4096)["kind"] == "still", "what is read below stays read"
        repo.conn.execute("UPDATE jobs SET status='failed' WHERE campaign_id=? AND candidate_id=? AND n=16384 AND seed=0",
                          (campaign, law))
        repo.conn.execute("UPDATE jobs SET status='done' WHERE campaign_id=? AND candidate_id=? AND n=16384 AND seed>0",
                          (campaign, law))
        assert zone_search.reading(repo, campaign, law, 16384)["kind"] == "still", "a seed that failed does not hold it"
        from graph_scale_dynamics.services.controller import main as controller
        assert zone_search.owned(spec) and controller.decided_by_no_engine(spec), "and no decision is made for it"
