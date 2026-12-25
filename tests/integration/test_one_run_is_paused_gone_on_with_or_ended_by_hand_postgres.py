from __future__ import annotations

import pytest

from tests.integration.test_the_fleet_runs_one_mode_at_a_time_and_the_push_its_own_ladder_postgres import _job, _law, folder

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")
__all__ = ["folder"]


@pytest.fixture
def runs(folder):
    from graph_scale_dynamics.operations import study_map
    repo, W, focus, camps, _laws = folder
    focus.step(repo, force=True)
    repo.conn.execute("UPDATE jobs SET status='cancelled' WHERE status='queued'")
    laws = [study_map._insert(repo, camps["blind"], _law(0.51 + 0.01 * at)) for at in range(3)]
    yield repo, W, [_job(repo, camps["blind"], law, 64) for law in laws]


def _gives_way(repo, job: dict) -> str | None:
    from graph_scale_dynamics.db.lane_yield import mode_yield_reason, release_defer_seconds
    reason = mode_yield_reason(repo, job)
    if reason is not None:
        repo.release_job(job["job_id"], job["lease_owner"], int(job["lease_generation"]), defer_seconds=release_defer_seconds(reason))
    return reason


def test_a_run_paused_by_hand_gives_its_worker_up_and_no_worker_takes_it_until_it_is_let_go_on(runs):
    from graph_scale_dynamics.db.lane_yield import HELD_REASON
    from graph_scale_dynamics.operations import held_runs
    repo, W, jobs = runs
    taken = [W.claim_simulation_for_owner(repo, f"executor-{at}") for at in range(2)]
    paused, other = taken
    said = held_runs.pause(repo, paused["job_id"])
    assert said["changed"] and said["state"] == held_runs.SAVING and "within seconds" in said["said"]
    assert _gives_way(repo, other) is None and _gives_way(repo, paused) == HELD_REASON, "the one named, and no other"
    assert held_runs.state_of(repo, paused["job_id"]) == held_runs.PAUSED
    rest = [W.claim_simulation_for_owner(repo, f"executor-{at}") for at in (2, 3)]
    assert rest[0]["job_id"] == next(job for job in jobs if job not in {row["job_id"] for row in taken}) and rest[1] is None, "an idle worker does not take it"
    repo.conn.execute("UPDATE jobs SET next_attempt_utc=NULL WHERE job_id=?", (paused["job_id"],))
    assert W.claim_simulation_for_owner(repo, "executor-4") is None, "nor once another part of the folder has let every waiting run be tried again"
    assert not held_runs.pause(repo, paused["job_id"])["changed"]
    assert held_runs.go_on(repo, paused["job_id"])["changed"] and held_runs.paused(repo) == {}
    again = W.claim_simulation_for_owner(repo, "executor-5")
    assert again["job_id"] == paused["job_id"] and again["lease_generation"] == paused["lease_generation"] + 1 and _gives_way(repo, again) is None


def test_a_run_paused_while_it_waits_is_passed_over_and_one_paused_at_a_stop_stays_paused(runs):
    from graph_scale_dynamics.operations import held_runs
    repo, W, jobs = runs
    assert held_runs.pause(repo, jobs[1])["state"] == held_runs.PAUSED
    taken = [W.claim_simulation_for_owner(repo, f"executor-{at}") for at in range(3)]
    assert {row["job_id"] for row in taken if row} == {jobs[0], jobs[2]} and taken[2] is None
    held_runs.pause(repo, taken[0]["job_id"])
    assert repo.release_job(taken[0]["job_id"], "executor-0", int(taken[0]["lease_generation"])), "the fleet is stopped before the worker has seen the pause"
    assert W.claim_simulation_for_owner(repo, "executor-6") is None
    assert [row["queued"] for row in repo.worker_allocation(claimable=True) if row["queued"]] == [], "and no page counts it as a run a worker could take"


def test_a_run_let_go_on_while_it_still_saves_is_not_put_away_for_good(runs, monkeypatch):
    from graph_scale_dynamics.db.held_work import HeldWork
    from graph_scale_dynamics.operations import held_runs
    repo, W, _jobs = runs
    job = W.claim_simulation_for_owner(repo, "executor-0")
    held_runs.pause(repo, job["job_id"])
    release = HeldWork._release

    def let_go_on_first(self, *args):
        held_runs.go_on(repo, job["job_id"])
        return release(self, *args)
    monkeypatch.setattr(HeldWork, "_release", let_go_on_first)
    assert repo.release_job(job["job_id"], "executor-0", int(job["lease_generation"]))
    monkeypatch.undo()
    assert repo.conn.execute("SELECT next_attempt_utc AS at FROM jobs WHERE job_id=?", (job["job_id"],)).fetchone()["at"] is None


def test_a_run_ended_by_hand_frees_its_worker_at_once_and_can_still_be_gone_on_with(runs):
    from graph_scale_dynamics.db.lane_yield import ENDED_REASON
    from graph_scale_dynamics.operations import held_runs
    repo, W, jobs = runs
    job = W.claim_simulation_for_owner(repo, "executor-0")
    said = held_runs.end(repo, job["job_id"])
    assert said["state"] == held_runs.ENDED and "within seconds" in said["said"]
    assert _gives_way(repo, job) == ENDED_REASON, "asked every two seconds, not at the lease's next renewal, a minute later"
    assert not repo.renew_lease(job["job_id"], "executor-0", int(job["lease_generation"])), "what it would still record is refused"
    others = [W.claim_simulation_for_owner(repo, f"executor-{at}") for at in range(1, 4)]
    assert {row["job_id"] for row in others if row} == set(jobs) - {job["job_id"]}
    assert not held_runs.end(repo, job["job_id"])["changed"] and not held_runs.pause(repo, job["job_id"])["changed"]
    assert held_runs.go_on(repo, job["job_id"])["changed"]
    assert W.claim_simulation_for_owner(repo, "executor-7")["job_id"] == job["job_id"]


def test_a_run_that_is_not_there_is_refused_and_one_that_is_over_is_left_alone(runs):
    from graph_scale_dynamics.operations import held_runs
    repo, _W, jobs = runs
    for act in (held_runs.pause, held_runs.go_on, held_runs.end):
        with pytest.raises(ValueError, match="no run 'nothing'"):
            act(repo, "nothing")
    repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (jobs[0],))
    assert [act(repo, jobs[0])["changed"] for act in (held_runs.pause, held_runs.go_on, held_runs.end)] == [False] * 3
    assert not held_runs.go_on(repo, jobs[1])["changed"], "nothing to go on with: it was not paused"
