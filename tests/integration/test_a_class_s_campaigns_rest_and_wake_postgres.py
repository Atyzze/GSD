from __future__ import annotations

import pytest

from graph_scale_dynamics.db.repo import Repo, init_db
from graph_scale_dynamics.domain.model import content_hash
from graph_scale_dynamics.observability.log import Log
from graph_scale_dynamics.operations import class_rest, focus, quiet_report
from graph_scale_dynamics.services.controller import main as controller

pytestmark = [pytest.mark.integration, pytest.mark.postgres]

SPEC = {"mode": "continuous", "ladder": [64, 256], "analysis_version": "rest-v1"}
LAW = {"terms": [{"kind": "edge_count", "coefficient": 0.3}],
       "dynamics": {"kind": "metropolis", "beta": 1.0, "sweeps": 2}}
DONE = "STOPPED"


def _study(dsn: str) -> Repo:
    init_db(dsn)
    repo = Repo(dsn)
    for name in ("blind", "shared-N", "shared-S", "c4-N", "c4-S", "c9-N", "c9-S", "c9-E"):
        repo.insert_campaign(name, SPEC, content_hash(dict(SPEC, name=name)))
    for name in ("blind", "c4-N", "c4-S", "c9-N", "c9-S"):
        repo.insert_candidate(f"law-{name}", name, LAW, "metropolis", 1, DONE)
    state = {"contract": focus.CONTRACT, "study": "9", "campaigns": {"N": "c9-N", "S": "c9-S"}, "events": [],
             focus.IN_FOCUS: "C9",
             "class_campaigns": {focus.SHARED: {"campaigns": {"N": "shared-N", "S": "shared-S"}},
                                 "C4": {"campaigns": {"N": "c4-N", "S": "c4-S"}},
                                 "C9": {"campaigns": {"N": "c9-N", "S": "c9-S", "E": "c9-E"}}}}
    focus.save(repo, state)
    return repo


def _status(repo: Repo, campaign_id: str) -> str:
    return str(repo.campaign(campaign_id)["status"])


def _pass(repo: Repo, tmp_path) -> None:
    held = focus.load(repo)
    may_rest = class_rest.may_rest(held)
    for campaign in repo.active_campaigns():
        controller._completion(repo, Log(tmp_path, "controller"), campaign, may_rest)
    class_rest.wake_owed(repo, held)


def test_a_class_out_of_focus_rests_once_its_laws_are_decided_and_nothing_is_queued(isolated_postgres_schema,
                                                                                     tmp_path):
    repo = _study(isolated_postgres_schema.dsn)
    try:
        assert class_rest.may_rest(focus.load(repo)) == {"c4-N", "c4-S"}, "only the class out of focus may rest"
        _pass(repo, tmp_path)
        assert {c: _status(repo, c) for c in ("c4-N", "c4-S")} == {"c4-N": "completed", "c4-S": "completed"}
        assert all(_status(repo, c) == "active" for c in ("blind", "shared-N", "shared-S", "c9-N", "c9-S", "c9-E")), (
            "the blind draw, the shared campaigns and the class in focus stay")
        assert {str(row["campaign_id"]) for row in repo.active_campaigns()} == {
            "blind", "shared-N", "shared-S", "c9-N", "c9-S", "c9-E"}
        rested = [e for e in repo.campaign_events("c4-N") if e["event_type"] == "campaign_status_changed"]
        assert rested and rested[-1]["detail"]["to"] == "completed"
        assert set(class_rest.resting(repo, focus.load(repo))) == {"c4-N", "c4-S"}
        assert {"c4-N", "c4-S"} <= set(quiet_report.reportable(repo)), "a class at rest is still in the study bundle"
    finally:
        repo.close()


def test_a_class_with_a_law_undecided_or_work_queued_does_not_rest(isolated_postgres_schema, tmp_path):
    repo = _study(isolated_postgres_schema.dsn)
    try:
        repo.insert_candidate("law-open", "c4-N", LAW, "metropolis", 1, "BASE_BLOCK_RUNNING")
        repo.insert_job(job_id="job-c4-S", campaign_id="c4-S", candidate_id="law-c4-S", kind="simulate",
                        stage="base", n=64, seed=0, replicate=0, spec={"candidate_spec": LAW}, priority=10,
                        sealed=False, requested_by="rest-test")
        _pass(repo, tmp_path)
        assert _status(repo, "c4-N") == "active" and _status(repo, "c4-S") == "active"
    finally:
        repo.close()


def test_work_put_into_a_class_at_rest_wakes_it(isolated_postgres_schema, tmp_path):
    repo = _study(isolated_postgres_schema.dsn)
    try:
        _pass(repo, tmp_path)
        assert _status(repo, "c4-S") == "completed"
        repo.insert_job(job_id="job-press", campaign_id="c4-S", candidate_id="law-c4-S", kind="simulate",
                        stage="base", n=256, seed=1, replicate=0, spec={"candidate_spec": LAW}, priority=10,
                        sealed=False, requested_by="a press")
        assert _status(repo, "c4-S") == "active", "a press into a class at rest is run, not left queued"
        repo.conn.execute("UPDATE campaign_candidates SET state='BASE_BLOCK_RUNNING' WHERE campaign_id='c4-S'")
        job = repo.claim_job("executor-rest", ("simulate",), campaigns=("c4-S",))
        assert job is not None and job["job_id"] == "job-press"
        assert _status(repo, "c4-N") == "completed"
        repo.insert_candidate("law-new", "c4-N", LAW, "metropolis", 1, "BASE_BLOCK_RUNNING")
        assert _status(repo, "c4-N") == "active", "a law put into a class at rest wakes it for the engine"
    finally:
        repo.close()


def test_work_queued_again_in_a_class_at_rest_wakes_it_at_the_next_pass(isolated_postgres_schema, tmp_path):
    repo = _study(isolated_postgres_schema.dsn)
    try:
        _pass(repo, tmp_path)
        repo.conn.execute("UPDATE campaign_candidates SET state='BASE_BLOCK_RUNNING' WHERE campaign_id='c4-N'")
        assert _status(repo, "c4-N") == "completed"
        assert class_rest.wake_owed(repo, focus.load(repo)) == ["c4-N"]
        assert _status(repo, "c4-N") == "active" and _status(repo, "c4-S") == "completed"
        woken = [e for e in repo.campaign_events("c4-N") if e["event_type"] == "campaign_woken"]
        assert woken and woken[-1]["detail"]["reason"] == class_rest.WOKEN
    finally:
        repo.close()


def test_an_empty_campaign_completes_only_as_a_class_at_rest():
    from graph_scale_dynamics.services.controller.main import campaign_complete

    class Repo_:
        def candidates(self, campaign_id):
            return []

        def campaign_pending_work(self, campaign_id):
            return False

    assert not campaign_complete(Repo_(), {"campaign_id": "x"}), "an empty campaign is not complete"
    assert campaign_complete(Repo_(), {"campaign_id": "x"}, empty_done=True), "an empty class campaign may rest"
