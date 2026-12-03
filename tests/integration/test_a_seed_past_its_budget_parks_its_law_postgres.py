from __future__ import annotations

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

OLD = "2026-12-03T09:00:00Z"


@pytest.fixture
def world(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    campaign = str(repo.create_campaign({"name": "a budget a ceiling"}, search_seed=7)["campaign_id"])
    yield repo, campaign
    repo.close()


def _job(repo, campaign, law, job_id, *, n, seed, status, error=None, cls=None):
    repo.insert_job(job_id=job_id, campaign_id=campaign, candidate_id=law, kind="simulate", stage=f"rung_n{n}", n=n,
                    seed=seed, replicate=0, spec={}, priority=n, requested_by="test", sealed=False)
    repo.conn.execute("UPDATE jobs SET status=?,error=?,updated_utc=? WHERE job_id=?", (status, error, OLD, job_id))
    if cls:
        repo.record_attempt(f"{job_id}-1", job_id, 1, "executor-9-541")
        repo.close_attempt(f"{job_id}-1", 1, 0, 1.0, error, {}, error_class=cls)


def test_a_seed_past_its_budget_is_its_law_s_own_end_at_that_size(world):
    from graph_scale_dynamics.db.decision_store import DecisionStore
    from graph_scale_dynamics.observability import child_diagnostics as D
    from graph_scale_dynamics.operations import failure_repair as F
    from graph_scale_dynamics.operations import first_chunks
    repo, campaign = world
    law, other = "law-past".ljust(64, "0"), "law-failed".ljust(64, "0")
    for name in (law, other):
        repo.insert_candidate(name, campaign, {"terms": []}, "equilibrium", 1, "EXTENDING")
    said = D.concise_failure({"classification": "python_exception", "returncode": 1, "terminal_receipt": {
        "stage": "simulation_child", "exception_type": "PastBudgetBeforeAWholeChunk",
        "message": f"{D.PAST_BUDGET_TEXT}: 1,500 units of work, its budget 1,000"}})
    for seed in (0, 1, 2):
        _job(repo, campaign, law, f"a{seed}", n=256, seed=seed, status="done")
    _job(repo, campaign, law, "b0", n=1024, seed=0, status="failed", error=said, cls=D.PAST_BUDGET_CLASS)
    _job(repo, campaign, law, "b1", n=1024, seed=1, status="done")
    _job(repo, campaign, other, "c0", n=1024, seed=0, status="failed", error="child failed", cls="exception:ValueError")
    store = DecisionStore(repo, _Quiet(), repo.campaign(campaign))
    evidence = store.law_evidence(campaign, law)
    assert evidence["past_budget_seeds"] == {1024: 1} and evidence["failed_seeds"] == {}, (
        "943: a seed past its budget is counted apart from a failed one")
    assert "past_budget_seeds" not in store.law_evidence(campaign, other)
    assert first_chunks.past_sizes(repo, campaign, law) == {1024: 1}
    assert 1024 in first_chunks.refused_sizes(repo, campaign, law), "the zone search skips the size, as one priced over"
    assert first_chunks.past_sizes(repo, campaign, other) == {}
    failed = {job["job_id"]: job for jobs in F._failed_seeds(repo).values() for job in jobs}
    assert failed["b0"]["fleets"] is False, "the fleet gives back none of it: it is the law's own"


class _Quiet:
    def write(self, *_a, **_k) -> None:
        return None
