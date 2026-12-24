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


def test_a_zone_in_focus_with_nothing_to_run_leaves_every_worker_to_the_blind_ladder_and_takes_back_what_it_needs(
        folder, monkeypatch):
    from graph_scale_dynamics.db.lane_yield import mode_yield_reason
    from graph_scale_dynamics.domain.model import MODE_YIELD_REASON
    from graph_scale_dynamics.operations import modes, study_map
    from graph_scale_dynamics.scheduling import pressed, worker_count
    repo, W, focus, camps, laws = folder
    focus.step(repo, force=True)
    scored = [{"candidate_id": laws["focus"], "campaign": camps["focus"], "score": 1, "graph": 1,
               "label": "S188-C4-G1090"}]
    monkeypatch.setattr(focus, "best", lambda repo, study, state=None: [dict(e) for e in scored])
    focus.step(repo, force=True)
    zone = str(focus.load(repo)["campaigns"][focus.NEIGHBOURS])
    mode = modes.here(repo)
    assert mode["mode"] == modes.ZONE and mode["why"].endswith("is in focus") and zone in mode["first"]
    queued = {_job(repo, camps["blind"], laws["blind"], 64, seed=seed) for seed in range(3)}
    repo.set_flag(worker_count.FLAG, "3")
    taken = [W.claim_simulation_for_owner(repo, f"executor-{i}-1") for i in range(3)]
    assert {job["job_id"] for job in taken if job} == queued, (
        "188 from 10:15:27Z: a law in focus, its zone with nothing queued, 337 blind runs queued and not one leased")
    runs = [_started(repo, job, at) for job, at in zip(taken, ("2026-12-07T10:16:00Z", "2026-12-07T10:17:00Z",
                                                                "2026-12-07T10:18:00Z"), strict=True)]
    from graph_scale_dynamics.operations import zone_search
    assert zone_search.free_runs(repo) == 3, "the blind runs the zone leads leave its look-ahead every slot"
    assert {pressed.room_reason(repo, job) for job in runs} == {None}, "nothing of the zone waits: nothing stops"
    neighbour = study_map._insert(repo, zone, _law(0.2))
    waits = _job(repo, zone, neighbour, 16384)
    repo.conn.execute("UPDATE jobs SET created_utc='2026-12-07T10:19:00Z' WHERE job_id=?", (waits,))
    said = {job["job_id"]: pressed.room_reason(repo, job) for job in runs}
    assert said == {runs[0]["job_id"]: None, runs[1]["job_id"]: None, runs[2]["job_id"]: MODE_YIELD_REASON}, (
        "one run of the zone waits and no worker is free: the newest blind run gives its slot, its seed saved")
    assert mode_yield_reason(repo, runs[2]) == MODE_YIELD_REASON and mode_yield_reason(repo, runs[0]) is None
    repo.conn.execute("UPDATE jobs SET status='queued', lease_owner=NULL WHERE job_id=?", (runs[2]["job_id"],))
    repo.conn.execute("DELETE FROM attempts WHERE job_id=?", (runs[2]["job_id"],))
    assert W.claim_simulation_for_owner(repo, "executor-2-2")["job_id"] == waits, (
        "the freed worker takes the zone's run before the blind run it gave way for")


def test_a_zone_s_run_set_behind_takes_no_slot_from_the_blind_ladder(folder, monkeypatch):
    from graph_scale_dynamics.operations import modes, study_map
    from graph_scale_dynamics.scheduling import pressed, worker_count
    from graph_scale_dynamics.scheduling.work_groups import BEHIND
    repo, W, focus, camps, laws = folder
    focus.step(repo, force=True)
    scored = [{"candidate_id": laws["focus"], "campaign": camps["focus"], "score": 1, "graph": 1,
               "label": "S188-C4-G1090"}]
    monkeypatch.setattr(focus, "best", lambda repo, study, state=None: [dict(e) for e in scored])
    focus.step(repo, force=True)
    zone = str(focus.load(repo)["campaigns"][focus.NEIGHBOURS])
    assert zone in modes.here(repo)["first"]
    queued = {_job(repo, camps["blind"], laws["blind"], 64, seed=seed) for seed in range(4)}
    repo.set_flag(worker_count.FLAG, "3")
    taken = [W.claim_simulation_for_owner(repo, f"executor-{i}-1") for i in range(3)]
    runs = [_started(repo, job, at) for job, at in zip(taken, ("2026-12-07T10:16:00Z", "2026-12-07T10:17:00Z",
                                                                "2026-12-07T10:18:00Z"), strict=True)]
    left = study_map._insert(repo, zone, _law(0.3))
    behind = _job(repo, zone, left, 16384)
    repo.conn.execute("UPDATE jobs SET created_utc='2026-12-07T10:19:00Z', priority=priority+? WHERE job_id=?",
                      (BEHIND, behind))
    assert {pressed.room_reason(repo, job) for job in runs} == {None}, (
        "1065: 42,326 blind runs gave their slot in eight hours of 192, a median 2.8 s after they began, and each "
        "freed worker took the blind draw again: a run its zone set behind waits after the blind draw, so no run "
        "gives its slot for it")
    repo.conn.execute("UPDATE jobs SET status='queued', lease_owner=NULL WHERE job_id=?", (runs[2]["job_id"],))
    repo.conn.execute("DELETE FROM attempts WHERE job_id=?", (runs[2]["job_id"],))
    again = W.claim_simulation_for_owner(repo, "executor-2-2")["job_id"]
    assert again in queued and again != behind, "what a freed worker takes is the blind draw, as the room was owed"


def _zone_leads(folder, monkeypatch):
    from graph_scale_dynamics.scheduling import worker_count
    repo, W, focus, camps, laws = folder
    focus.step(repo, force=True)
    scored = [{"candidate_id": laws["focus"], "campaign": camps["focus"], "score": 1, "graph": 1, "label": "S188-C4-G1090"}]
    monkeypatch.setattr(focus, "best", lambda repo, study, state=None: [dict(e) for e in scored])
    focus.step(repo, force=True)
    for seed in range(4):
        _job(repo, camps["blind"], laws["blind"], 64, seed=seed)
    repo.set_flag(worker_count.FLAG, "3")
    taken = [W.claim_simulation_for_owner(repo, f"executor-{i}-1") for i in range(3)]
    runs = [_started(repo, job, at) for job, at in zip(taken, ("2026-12-07T10:16:00Z", "2026-12-07T10:17:00Z", "2026-12-07T10:18:00Z"), strict=True)]
    return repo, W, runs, str(focus.load(repo)["campaigns"][focus.NEIGHBOURS])


def test_no_run_gives_its_slot_for_one_that_waits_for_a_smaller_size_of_its_own(folder, monkeypatch):
    import json

    from graph_scale_dynamics.operations import study_map
    from graph_scale_dynamics.scheduling import pressed
    repo, W, runs, zone = _zone_leads(folder, monkeypatch)
    law = study_map._insert(repo, zone, _law(0.4))
    small, large = _job(repo, zone, law, 256), _job(repo, zone, law, 1024)
    repo.conn.execute("UPDATE jobs SET created_utc='2026-12-07T10:19:00Z', spec_json=? WHERE job_id IN (?,?)",
                      (json.dumps({"execution": {"one_shot": {"run_length_floor_from": 64}}}), small, large))
    repo.conn.execute("UPDATE jobs SET status='leased', lease_owner='w', lease_expires_utc='2999-01-01T00:00:00Z' WHERE job_id=?", (small,))
    monkeypatch.setattr(pressed, "free_workers", lambda _repo, _busy: 0)
    assert {pressed.room_reason(repo, job) for job in runs} == {None}, (
        "198: 25,401 blind runs gave their slot in three hours for runs no worker could take yet, and each freed worker took the blind draw again: 36.7 core hours")
    repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (small,))
    assert [pressed.room_reason(repo, job) is not None for job in runs] == [False, False, True]


def test_slots_given_and_not_taken_are_not_given_again_and_again(folder, monkeypatch):
    from graph_scale_dynamics.operations import study_map
    from graph_scale_dynamics.scheduling import pressed
    repo, W, runs, zone = _zone_leads(folder, monkeypatch)
    law = study_map._insert(repo, zone, _law(0.5))
    waits = [_job(repo, zone, law, 1024, seed=seed) for seed in range(9)]
    repo.conn.execute(f"UPDATE jobs SET created_utc='2026-12-07T10:19:00Z' WHERE job_id IN ({','.join('?' for _ in waits)})", tuple(waits))
    monkeypatch.setattr(pressed, "free_workers", lambda _repo, _busy: 0)
    assert all(pressed.room_reason(repo, job) for job in runs)
    from datetime import datetime, timedelta, timezone
    soon = (datetime.now(timezone.utc) + timedelta(seconds=50)).strftime("%Y-%m-%dT%H:%M:%SZ")
    blind = str(runs[0]["campaign_id"])
    for seed in range(20, 23):
        given = _job(repo, blind, str(runs[0]["candidate_id"]), 64, seed=seed)
        repo.conn.execute("UPDATE jobs SET next_attempt_utc=? WHERE job_id=?", (soon, given))
    assert pressed.resting(repo, {zone}) == 3 and not any(pressed.room_reason(repo, job) for job in runs), (
        "every worker gave its slot within the last minute and what it was given for did not start: nothing more is stopped for it")
