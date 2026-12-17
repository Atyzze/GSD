from __future__ import annotations

import pytest

from tests.integration.test_the_fleet_runs_one_mode_at_a_time_and_the_push_its_own_ladder_postgres import (_job, _law,
                                                                                                           folder)

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")
__all__ = ["folder"]


def _started(repo, job: dict, at: str) -> dict:
    repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,worker,started_utc) VALUES(?,?,?,?,?)",
                      (f"run-{job['job_id']}", job["job_id"], 1, "w", at))
    return job


def _zone_in_focus(repo, focus, camps, laws, monkeypatch) -> str:
    scored = [{"candidate_id": laws["focus"], "campaign": camps["focus"], "score": 1, "graph": 1,
               "label": "S193-C4-G2392"}]
    focus.step(repo, force=True)
    monkeypatch.setattr(focus, "best", lambda repo, study, state=None: [dict(e) for e in scored])
    focus.step(repo, force=True)
    return str(focus.load(repo)["campaigns"][focus.NEIGHBOURS])


def _three_running(repo, W, camps, laws, *, central_seed: int) -> list[dict]:
    from graph_scale_dynamics.operations import central_work
    from graph_scale_dynamics.scheduling import worker_count
    for seed in range(3):
        _job(repo, camps["blind"], laws["blind"], 64, seed=seed)
    repo.conn.execute("UPDATE jobs SET requested_by=? WHERE campaign_id=? AND seed=?",
                      (central_work.BY, camps["blind"], central_seed))
    repo.set_flag(worker_count.FLAG, "3")
    taken = [W.claim_simulation_for_owner(repo, f"executor-{i}-1") for i in range(3)]
    assert all(taken)
    by_seed = {int(job["seed"]): job for job in taken}
    return [_started(repo, by_seed[seed], at) for seed, at in ((0, "2026-12-13T10:16:00Z"), (1, "2026-12-13T10:17:00Z"),
                                                               (2, "2026-12-13T10:18:00Z"))]


def test_the_newest_run_that_is_no_central_reading_gives_its_slot_to_the_mode(folder, monkeypatch):
    from graph_scale_dynamics.db.lane_yield import mode_yield_reason
    from graph_scale_dynamics.domain.model import MODE_YIELD_REASON
    from graph_scale_dynamics.operations import modes, study_map
    from graph_scale_dynamics.scheduling import pressed
    repo, W, focus, camps, laws = folder
    zone = _zone_in_focus(repo, focus, camps, laws, monkeypatch)
    assert zone in modes.here(repo)["first"]
    runs = _three_running(repo, W, camps, laws, central_seed=2)
    assert pressed.one_unit(pressed.running(repo)[0]) in (True, False)
    assert [pressed.one_unit(row) for row in sorted(pressed.running(repo), key=lambda row: str(row["started"]))] == [
        False, False, True]
    waits = _job(repo, zone, study_map._insert(repo, zone, _law(0.2)), 16384)
    repo.conn.execute("UPDATE jobs SET created_utc='2026-12-13T10:19:00Z' WHERE job_id=?", (waits,))
    said = {int(job["seed"]): pressed.room_reason(repo, job) for job in runs}
    assert said == {0: None, 1: MODE_YIELD_REASON, 2: None}, (
        "193's healing: 655 replays of central laws gave their slot to the mode and began again from nothing, 32 of "
        "their 51 hours; the newest run is the central law's reading and keeps its slot, the next newest gives its own")
    assert mode_yield_reason(repo, runs[2]) is None and mode_yield_reason(repo, runs[1]) == MODE_YIELD_REASON


def test_where_every_other_run_is_a_central_reading_the_mode_s_run_waits_for_a_slot(folder, monkeypatch):
    from graph_scale_dynamics.operations import central_work, study_map
    from graph_scale_dynamics.scheduling import pressed
    repo, W, focus, camps, laws = folder
    zone = _zone_in_focus(repo, focus, camps, laws, monkeypatch)
    runs = _three_running(repo, W, camps, laws, central_seed=2)
    repo.conn.execute("UPDATE jobs SET requested_by=? WHERE campaign_id=?", (central_work.BY, camps["blind"]))
    waits = _job(repo, zone, study_map._insert(repo, zone, _law(0.2)), 16384)
    repo.conn.execute("UPDATE jobs SET created_utc='2026-12-13T10:19:00Z' WHERE job_id=?", (waits,))
    assert {pressed.room_reason(repo, job) for job in runs} == {None}, (
        "a reading of a central law is one unit of work and is never stopped for the mode: the zone's run takes the "
        "next slot that frees")


def test_a_seed_the_operator_pressed_for_takes_a_central_reading_s_slot_only_after_every_other_run(folder, monkeypatch):
    from graph_scale_dynamics.scheduling import pressed
    repo, W, focus, camps, laws = folder
    focus.step(repo, force=True)
    runs = _three_running(repo, W, camps, laws, central_seed=2)
    for seed in (7, 8):
        asked = _job(repo, camps["blind"], laws["blind"], 256, seed=seed)
        repo.conn.execute("UPDATE jobs SET requested_by=?, created_utc='2026-12-13T10:19:00Z' WHERE job_id=?",
                          (pressed.BY, asked))
    said = {int(job["seed"]): pressed.room_reason(repo, job) for job in runs}
    assert said == {0: pressed.YIELD_REASON, 1: pressed.YIELD_REASON, 2: None}, (
        "two pressed seeds wait and no worker is free: the two runs that are no central reading give their slots, the "
        "central law's reading, though the newest, keeps its own")
    third = _job(repo, camps["blind"], laws["blind"], 256, seed=9)
    repo.conn.execute("UPDATE jobs SET requested_by=?, created_utc='2026-12-13T10:19:00Z' WHERE job_id=?",
                      (pressed.BY, third))
    assert pressed.room_reason(repo, runs[2]) == pressed.YIELD_REASON, (
        "a third pressed seed, with every other slot given: the operator's press is served before any other work")
