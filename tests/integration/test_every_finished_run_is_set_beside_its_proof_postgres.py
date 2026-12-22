from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

FOUR = {"dsl_version": 1, "init": "empty", "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 1.0, "scale": "one"}}],
        "dynamics": {"kind": "equilibrium", "beta": 1.0, "zero_temperature": True, "sweeps": 6, "move_mix": {"add": 0.5, "delete": 0.5, "swap": 0.0}}}


def _ended(repo, campaign: str, law: str, start: str, seed: int, accepted: int, at: str, *, n: int = 64, began: str | None = None) -> None:
    job = f"job-{start}-{n}-{seed}"
    repo.insert_job(job_id=job, campaign_id=campaign, candidate_id=law, kind="simulate", stage=f"rung_n{n}", n=n, seed=seed, start=start, spec={}, priority=n)
    repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (job,))
    chains = [{"start": start, "parts": {"moves": 6 * n}, "accepted_moves": accepted, "seconds": 0.5, "whole_seconds": 2.0, "certified": True, "looks": [{"sweeps": 6, "edges": 2 * n}],
               "final": {"edge_count": 2 * n}}]
    repo.conn.execute("INSERT INTO seed_chains(job_id,campaign_id,candidate_id,n,seed,start,replicate,sweeps_multiplier,execution_key,result_artifact,"
                      "chains_json,created_utc) VALUES(?,?,?,?,?,?,0,1,'k',?,?,?)", (job, campaign, law, n, seed, start, f"art-{job}", json.dumps(chains), at))
    if began:
        repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,started_utc) VALUES(?,?,1,?)", (f"attempt-{job}", job, began))


def test_every_finished_run_is_counted_once_beside_the_paper_and_a_wrong_call_is_named(isolated_postgres_schema, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import told_ahead, study_map
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.research import frozen_paper as FP
    from tests.integration.test_a_push_keeps_the_seeds_a_law_already_ran_postgres import ROOT, SURVEY
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "178"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        one = sorted((str(c["campaign_id"]) for c in repo.all_campaigns() if c["spec"]["study_design"]["kind"] == "blind"), key=int)[0]
        law = study_map._insert(repo, one, dsl.normalize(FOUR))
        now = datetime(2026, 12, 22, 3, 0, tzinfo=timezone.utc)
        assert told_ahead.tick(repo, now=now, force=True) is None and told_ahead.kept(repo)["by_reason"] == {}
        _ended(repo, one, law, "square", 0, 0, "2026-12-22T02:00:00Z")
        _ended(repo, one, law, "square", 1, 0, "2026-12-22T02:00:00Z")
        _ended(repo, one, law, "triangular", 0, 40, "2026-12-22T02:00:01Z")
        _ended(repo, one, law, "bcc", 0, 40, "2026-12-22T02:59:30Z")
        monkeypatch.setattr(told_ahead, "AT_ONCE", 1)
        first = told_ahead.tick(repo, now=now, force=True)
        assert first["by_reason"] == {FP.CANNOT: {"runs": 2, "moved": 0, "seconds": 4.0}} and first["to"] == "2026-12-22T02:00:00Z", (
            "a pass takes a bounded number of runs, and every run of the second it ends on")
        second = told_ahead.tick(repo, now=now, force=True)
        assert second["by_reason"][FP.TAKEN] == {"runs": 1, "moved": 1, "seconds": 2.0} and told_ahead.kept(repo) == second
        assert told_ahead.tick(repo, now=now, force=True) is None, "a run of the last two minutes waits until no older one can still be committed"
        assert told_ahead.tick(repo, now=now) is None, "between two passes nothing is read"
        _ended(repo, one, law, "square", 2, 3, "2026-12-22T03:01:00Z")
        told_ahead.tick(repo, now=now + timedelta(hours=1), force=True)
        last = told_ahead.tick(repo, now=now + timedelta(hours=1), force=True)
        assert last["wrongs"] == 1 and last["wrong"] == [{"law": law, "start": "square", "n": 64, "seed": 2, "accepted": 3, "least": 2.0, "odds": None}]
        assert sum(held["runs"] for held in last["by_reason"].values()) == 5 and "and 1 of them did" in last["said"]
        _ended(repo, one, law, "square", 0, 0, "2026-12-22T03:30:00Z", n=256, began="2026-12-22T03:20:00Z")
        _ended(repo, one, law, "bcc", 0, 9, "2026-12-22T03:30:01Z", n=256, began="2026-12-22T01:00:00Z")
        for _ in range(3):
            told = told_ahead.tick(repo, now=now + timedelta(hours=2), force=True) or told_ahead.kept(repo)
        assert told["sizes"]["256"]["runs"] == 1 and told["sizes"]["256"]["ran_seconds"] == 2.0 and told["untold"] == {"its first size": 6}, (
            "the square run of 256 began after its seeds of 64 had ended and is told from them; the bcc one began before, and is not")
        assert told["forecast_said"].startswith("N=256: 1 runs told, none needed longer")
