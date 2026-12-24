from __future__ import annotations

import pytest

from tests.integration.test_the_fleet_takes_its_work_in_one_order_postgres import _job, _law, folder

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")
__all__ = ["folder"]
BASE = 100_000_000


def test_a_law_whose_chains_run_for_hours_leaves_the_other_workers_to_the_rest_of_the_dex(folder, monkeypatch):
    from graph_scale_dynamics.operations import push_ladder, study_map
    from graph_scale_dynamics.scheduling import longer_runs, pressed, work_groups
    repo, W, _focus, camps, laws = folder
    monkeypatch.setattr(push_ladder, "workers", lambda _repo: 8)
    assert longer_runs.most(repo) == 2, "a quarter of the workers"
    slow = [study_map._insert(repo, camps["seeded"], _law(0.31 + 0.01 * at)) for at in range(4)]
    long_runs = [_job(repo, camps["seeded"], law, 256, priority=2) for law in slow]
    repo.conn.execute(f"UPDATE jobs SET stage='longer_n256_x2048', created_utc='2026-12-23T20:21:00Z' WHERE job_id IN ({','.join('?' for _ in long_runs)})", tuple(long_runs))
    rest = [_job(repo, camps["seeded"], study_map._insert(repo, camps["seeded"], _law(0.41 + 0.01 * at)), 1024, priority=BASE + 1024) for at in range(3)]
    blind = _job(repo, camps["blind"], laws["blind"], 64, priority=BASE + 64)
    repo.set_flag(work_groups.VERIFYING_FLAG, "256")
    taken = [W.claim_simulation_for_owner(repo, f"executor-{i}")["job_id"] for i in range(6)]
    assert set(taken[:2]) <= set(long_runs) and set(taken[2:5]) == set(rest) and taken[5] == blind, (
        "198, 2026-12-23 20:21: sixteen workers of sixteen ran one law at N=256 for hours while 3,432 runs of the rest of the dex waited")
    assert not [row for row in pressed.waiting(repo, campaigns=(camps["seeded"],)) if row["job_id"] in long_runs], "and no run is stopped for one that may not start"
    assert W.claim_simulation_for_owner(repo, "executor-7")["job_id"] in long_runs, "with nothing else to take no worker stands idle"


def _went_on(repo, job: str, *spent: float, since: str | None = None) -> None:
    for number, seconds in enumerate(spent, 1):
        repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,started_utc,finished_utc,wall_seconds) VALUES(?,?,?,'2026-12-24T00:00:00Z','2026-12-24T00:30:00Z',?)",
                          (f"{job}-{number}", job, number, seconds))
    repo.conn.execute("UPDATE jobs SET lease_generation=? WHERE job_id=?", (len(spent) + bool(since), job))
    if since:
        repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,started_utc) VALUES(?,?,?,?)", (f"{job}-now", job, len(spent) + 1, since))
        repo.conn.execute("UPDATE jobs SET status='leased' WHERE job_id=?", (job,))


def _ago(seconds: float) -> str:
    from datetime import datetime, timedelta, timezone
    return (datetime.now(timezone.utc) - timedelta(seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")


@pytest.fixture
def one_run_each(folder, monkeypatch):
    from graph_scale_dynamics.operations import push_ladder, study_map
    from graph_scale_dynamics.scheduling import longer_runs
    repo, W, _focus, camps, _laws = folder
    monkeypatch.setattr(push_ladder, "workers", lambda _repo: 8)
    monkeypatch.setattr(longer_runs, "long_from", lambda _repo: {64: 600.0, 256: 600.0, 1024: 600.0})
    repo.conn.execute("UPDATE jobs SET status='cancelled' WHERE status='queued'")

    def of(count: int, beta: float, n: int = 64) -> list[str]:
        return [_job(repo, camps["seeded"], study_map._insert(repo, camps["seeded"], _law(beta + 0.01 * at)), n, priority=BASE + n) for at in range(count)]
    yield repo, W, of


def test_a_run_with_no_limit_counts_as_long_by_the_time_it_has_run_and_the_one_that_ran_least_goes_first(one_run_each):
    from graph_scale_dynamics.scheduling import longer_runs
    repo, W, of = one_run_each
    slow, rest = of(4, 0.31), of(3, 0.51)
    for job, spent in zip(slow, ((4000.0, 3000.0), (500.0, 400.0), (2000.0,), (5000.0,)), strict=True):
        _went_on(repo, job, *spent)
    _went_on(repo, rest[0], 40.0)
    assert [row["job_id"] for row in longer_runs.waiting(repo)] == [slow[1], slow[2], slow[3], slow[0]], "by all the time it has had, however many turns"
    taken = []
    for at in range(6):
        job = W.claim_simulation_for_owner(repo, f"executor-{at}")["job_id"]
        repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,started_utc) VALUES(?,?,9,?)", (f"now-{job}", job, _ago(1)))
        taken.append(job)
    assert taken[:2] == [slow[1], slow[2]] and set(taken[2:5]) == set(rest) and taken[5] == slow[3], "a quarter of the workers to the long ones, the rest to the others, and then no worker idle"


def test_only_as_many_long_runs_give_way_as_others_wait_the_longest_first_and_none_before_two_minutes(one_run_each):
    from graph_scale_dynamics.scheduling import longer_runs
    repo, _W, of = one_run_each
    slow = of(8, 0.31)
    for at, job in enumerate(slow):
        _went_on(repo, job, 1000.0 * (at + 1), since=_ago(300))
    rows = [{"job_id": job, "kind": "simulate"} for job in slow]
    assert not any(longer_runs.makes_way(repo, row) for row in rows), "with nothing else to take they keep every worker"
    of(3, 0.51)
    assert [bool(longer_runs.makes_way(repo, row)) for row in rows] == [False] * 5 + [True] * 3
    repo.conn.execute("UPDATE attempts SET started_utc=? WHERE finished_utc IS NULL", (_ago(30),))
    assert not any(longer_runs.makes_way(repo, row) for row in rows), "a turn is two minutes at the least, or runs would only be put away and taken up"
    of(9, 0.71)
    repo.conn.execute("UPDATE attempts SET started_utc=? WHERE finished_utc IS NULL", (_ago(300),))
    assert [bool(longer_runs.makes_way(repo, row)) for row in rows] == [False, False] + [True] * 6, "and their share stays theirs"


def test_after_an_hour_a_long_run_gives_its_place_to_one_that_has_run_less(one_run_each):
    from graph_scale_dynamics.db.lane_yield import mode_yield_reason, release_defer_seconds
    from graph_scale_dynamics.operations.campaign_control import pause_attempt_class
    from graph_scale_dynamics.scheduling import longer_runs
    repo, _W, of = one_run_each
    now, others, less = of(2, 0.31), of(6, 0.51), of(1, 0.71)[0]
    for at, job in enumerate(now):
        _went_on(repo, job, 5000.0 * (at + 1), since=_ago(3700))
    for job in others:
        _went_on(repo, job, since=_ago(20))
    _went_on(repo, less, 900.0)
    rows = [dict(repo.conn.execute("SELECT * FROM jobs WHERE job_id=?", (job,)).fetchone()) for job in now]
    assert [longer_runs.makes_way(repo, row) for row in rows] == [None, longer_runs.YIELD_REASON]
    assert mode_yield_reason(repo, rows[1]) is not None and release_defer_seconds(longer_runs.YIELD_REASON) is None
    assert pause_attempt_class(longer_runs.YIELD_REASON) == pause_attempt_class("gave its slot to the mode the fleet is in")
    repo.conn.execute("UPDATE attempts SET started_utc=? WHERE finished_utc IS NULL", (_ago(1800),))
    assert longer_runs.makes_way(repo, rows[1]) is None, "its hour is not over"


def test_a_long_run_that_gave_its_slot_up_stays_long_and_the_rest_gets_the_slot(one_run_each):
    from graph_scale_dynamics.scheduling import longer_runs
    repo, W, of = one_run_each
    slow = of(8, 0.31)
    for at in range(8):
        job = W.claim_simulation_for_owner(repo, f"executor-{at}")
        repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,started_utc) VALUES(?,?,1,?)", (f"{job['job_id']}-1", job["job_id"], _ago(800 + at)))
    rest, turns = of(40, 0.51), 0
    for turn in range(2, 6):
        for at, row in enumerate(repo.conn.execute("SELECT * FROM jobs WHERE status='leased' ORDER BY lease_owner").fetchall()):
            job = dict(row)
            if longer_runs.makes_way(repo, job) is None:
                continue
            repo.conn.execute("UPDATE attempts SET finished_utc=?, wall_seconds=800, error_class='preempted_fleet_mode' WHERE job_id=? AND finished_utc IS NULL", (_ago(0), job["job_id"]))
            assert repo.finish_job(job["job_id"], job["lease_owner"], job["lease_generation"], "queued", spent=False)
            given = W.claim_simulation_for_owner(repo, job["lease_owner"])
            repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,started_utc) VALUES(?,?,?,?)", (f"{given['job_id']}-{turn}-{at}", given["job_id"], turn, _ago(200)))
            assert given["job_id"] in rest, "study 201, 2026-12-24 14:00 to 15:37: the runs of two laws gave their slot up 426 times, and each took it again within the second while 5,721 waited"
            turns += 1
    assert turns == 6 and len(longer_runs.running(repo)) == longer_runs.most(repo) == 2, "a quarter of the workers stays with the long ones"
    assert {row["job_id"] for row in longer_runs.waiting(repo)} < set(slow) and len(longer_runs.waiting(repo)) == 6
