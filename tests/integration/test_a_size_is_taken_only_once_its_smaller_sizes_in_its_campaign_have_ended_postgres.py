from __future__ import annotations

import json

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ARMED = {"execution": {"one_shot": {"run_length_floor_from": 1024}}}


def _queued(repo, campaign: str, law: str, n: int, seed: int, spec: dict, by: str | None = None) -> str:
    job = f"job-{campaign}-{law[:8]}-{n}-{seed}"
    repo.insert_job(job_id=job, campaign_id=campaign, candidate_id=law, kind="simulate", stage=f"rung_n{n}", n=n,
                    seed=seed, spec=spec, priority=n, requested_by=by)
    return job


def _study(dsn):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import study_map
    from graph_scale_dynamics.operations import study_design as SD
    from tests.integration.test_a_push_keeps_the_seeds_a_law_already_ran_postgres import H12, ROOT, SURVEY
    init_db(dsn)
    repo = Repo(dsn)
    repo.__enter__()
    SD.start(repo, SD.design_for(ROOT, "178"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    one, two = sorted((str(c["campaign_id"]) for c in repo.all_campaigns()
                       if c["spec"]["study_design"]["kind"] == "blind"), key=int)[:2]
    law = study_map._insert(repo, one, H12)
    assert study_map._insert(repo, two, H12) == law
    repo.conn.execute("UPDATE jobs SET status='done' WHERE status IN ('queued','leased')")
    return repo, one, two, law


def test_a_larger_size_waits_for_every_smaller_size_of_its_law_in_its_campaign(isolated_postgres_schema):
    repo, one, _two, law = _study(isolated_postgres_schema.dsn)
    try:
        small = [_queued(repo, one, law, 1024, seed, ARMED) for seed in range(2)]
        large = _queued(repo, one, law, 4096, 0, ARMED)
        first = repo.claim_job("w1", ("simulate",), order="deepest")
        assert first["job_id"] in small, "deepest first, yet the 4,096 waits while a 1,024 of its law is queued"
        second = repo.claim_job("w2", ("simulate",), order="deepest")
        assert second["job_id"] in small and second["job_id"] != first["job_id"]
        assert repo.claim_job("w3", ("simulate",), order="deepest") is None, "nor is it taken while one runs"
        repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (first["job_id"],))
        assert repo.claim_job("w3", ("simulate",), order="deepest") is None, "one seed of the 1,024 still runs"
        repo.conn.execute("UPDATE jobs SET status='failed' WHERE job_id=?", (second["job_id"],))
        third = repo.claim_job("w3", ("simulate",), order="deepest")
        assert third["job_id"] == large, "every smaller size ended, the 4,096 is taken"
    finally:
        repo.__exit__(None, None, None)


def test_the_order_holds_only_from_the_floor_s_size_only_in_the_campaign_and_only_where_the_floor_is_armed(
        isolated_postgres_schema):
    repo, one, two, law = _study(isolated_postgres_schema.dsn)
    try:
        _queued(repo, one, law, 256, 0, ARMED)
        below = _queued(repo, one, law, 1024, 0, ARMED)
        assert repo.claim_job("w1", ("simulate",), order="deepest")["job_id"] == below, (
            "the floor holds from 1,024: a 256 does not hold back the 1,024")
        _queued(repo, two, law, 1024, 1, ARMED)
        elsewhere = _queued(repo, one, law, 16384, 0, ARMED)
        repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (below,))
        assert repo.claim_job("w2", ("simulate",), order="deepest")["job_id"] == elsewhere, (
            "a 1,024 queued in another campaign does not hold it back")
        loose = _queued(repo, two, law, 65536, 0, {})
        _queued(repo, two, law, 4096, 2, {})
        assert repo.claim_job("w3", ("simulate",), order="deepest")["job_id"] == loose, (
            "a campaign whose design arms no floor takes its sizes as before")
    finally:
        repo.__exit__(None, None, None)


def test_a_size_the_operator_pressed_for_waits_only_for_smaller_ones_running_or_pressed_for_too(isolated_postgres_schema):
    from graph_scale_dynamics.scheduling import pressed
    repo, one, _two, law = _study(isolated_postgres_schema.dsn)
    try:
        for seed in range(2):
            _queued(repo, one, law, 1024, seed, ARMED, "decider")
        asked = _queued(repo, one, law, 4096, 7, ARMED, pressed.BY)
        assert repo.claim_job("w1", ("simulate",), order="deepest")["job_id"] == asked, "two of its 1,024 are queued, and nobody pressed for them"
        held = _queued(repo, one, law, 16384, 7, ARMED, pressed.BY)
        smaller = _queued(repo, one, law, 1024, 7, ARMED, pressed.BY)
        assert repo.claim_job("w2", ("simulate",), job_id=held) is None, "its own 4,096 runs"
        repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (asked,))
        assert repo.claim_job("w2", ("simulate",), job_id=held) is None, "a 1,024 was pressed for too"
        repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (smaller,))
        assert repo.claim_job("w2", ("simulate",), job_id=held)["job_id"] == held
        assert _queued(repo, one, law, 4096, 8, ARMED, "decider") and repo.claim_job("w3", ("simulate",), order="deepest")["n"] == 1024
    finally:
        repo.__exit__(None, None, None)
