from __future__ import annotations

import pytest

from tests.integration.test_the_fleet_runs_one_mode_at_a_time_and_the_push_its_own_ladder_postgres import (_finish, _job,
                                                                                                           folder)

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")
__all__ = ["folder"]


def _running(repo, job_id: str, started: str) -> dict:
    repo.conn.execute("UPDATE jobs SET status='leased', lease_owner=? WHERE job_id=?", (f"executor-{job_id}", job_id))
    repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,worker,started_utc) VALUES(?,?,?,?,?)",
                      (f"run-{job_id}", job_id, 1, "w", started))
    return dict(repo.conn.execute("SELECT * FROM jobs WHERE job_id=?", (job_id,)).fetchone())


def _pressed(repo, campaign: str, law: str, n: int, seed: int, *, may_pause: bool = False) -> str:
    from graph_scale_dynamics.scheduling import pressed
    job_id = _job(repo, campaign, law, n, seed=seed)
    repo.conn.execute("UPDATE jobs SET requested_by=?, created_utc='2026-12-03T10:00:00Z' WHERE job_id=?",
                      (pressed.BY + (f"; {pressed.MAY_PAUSE}" if may_pause else ""), job_id))
    return job_id


def test_a_press_is_taken_first_whatever_the_mode_and_never_given_back_to_it(folder):
    from graph_scale_dynamics.db.lane_yield import mode_yield_reason
    from graph_scale_dynamics.operations import modes
    repo, W, focus, camps, laws = folder
    focus.step(repo, force=True)
    assert modes.here(repo)["mode"] == modes.BLIND
    older = _job(repo, camps["blind"], laws["blind"], 64)
    zone = str(focus.load(repo)["campaigns"][focus.NEIGHBOURS])
    from graph_scale_dynamics.operations import study_map
    from tests.integration.test_the_fleet_runs_one_mode_at_a_time_and_the_push_its_own_ladder_postgres import _law
    neighbour = study_map._insert(repo, zone, _law(0.2))
    asked = _pressed(repo, zone, neighbour, 1024, 7)
    taken = W.claim_simulation_for_owner(repo, "executor-0-1")
    assert taken["job_id"] == asked, "the press before the blind ladder's own run, though its campaign is not the mode's"
    assert mode_yield_reason(repo, taken) is None, "and it never gives its slot back to the mode"
    assert W.claim_simulation_for_owner(repo, "executor-1-1")["job_id"] == older


def test_with_no_worker_free_the_newest_run_beside_the_push_makes_room_and_the_push_only_when_allowed(folder):
    from graph_scale_dynamics.operations import push_ladder
    from graph_scale_dynamics.scheduling import pressed, worker_count
    from graph_scale_dynamics.services.api import focus_route
    repo, _W, focus, camps, laws = folder
    focus.step(repo, force=True)
    focus_route.act(repo, {"do": "push", "law": laws["pushed"], "campaign": camps["pushed"]})
    push_ladder.tick(repo, force=True)
    camp = str(focus.load(repo)["campaigns"][push_ladder.PUSH])
    repo.set_flag(worker_count.FLAG, "3")
    early = _running(repo, _job(repo, camps["blind"], laws["blind"], 64, seed=1), "2026-12-03T10:00:00Z")
    late = _running(repo, _job(repo, camps["focus"], laws["focus"], 256, seed=1), "2026-12-03T10:05:00Z")
    push_job = repo.conn.execute("SELECT job_id FROM jobs WHERE campaign_id=? AND status='queued' ORDER BY seed LIMIT 1",
                                 (camp,)).fetchone()["job_id"]
    newest = _running(repo, push_job, "2026-12-03T10:09:00Z")
    assert pressed.room_reason(repo, late) is None, "every worker busy, nothing pressed: nothing stops"
    _pressed(repo, camps["focus"], laws["focus"], 1024, 5)
    assert pressed.room_reason(repo, late) == pressed.YIELD_REASON, "the newest run beside the push gives its slot"
    assert pressed.room_reason(repo, early) is None and pressed.room_reason(repo, newest) is None, (
        "one press, one slot: the older run goes on, and the push's own run is never the one stopped unasked")
    assert pressed.blocked_by_the_push(repo) is None
    _pressed(repo, camps["focus"], laws["focus"], 1024, 6)
    _pressed(repo, camps["focus"], laws["focus"], 1024, 8)
    assert {pressed.room_reason(repo, job) for job in (early, late)} == {pressed.YIELD_REASON}
    assert pressed.room_reason(repo, newest) is None, "three presses, and still the push's run is kept"
    _pressed(repo, camps["focus"], laws["focus"], 1024, 9, may_pause=True)
    assert pressed.room_reason(repo, newest) == pressed.YIELD_REASON, "the operator said the push may give a slot"


def test_a_press_says_when_every_worker_runs_the_push_and_a_push_asks_before_it_pauses_another(folder):
    from graph_scale_dynamics.operations import push, push_ladder
    from graph_scale_dynamics.scheduling import pressed, worker_count
    from graph_scale_dynamics.services.api import focus_route
    repo, _W, focus, camps, laws = folder
    focus.step(repo, force=True)
    focus_route.act(repo, {"do": "push", "law": laws["pushed"], "campaign": camps["pushed"]})
    camp = str(focus.load(repo)["campaigns"][push_ladder.PUSH])
    for _ in range(8):
        push_ladder.tick(repo, force=True)
        found = push_ladder.rungs(repo, camp, laws["pushed"])
        if max(found) >= 262144:
            break
        _finish(repo, camp, laws["pushed"], max(found))
    repo.set_flag(worker_count.FLAG, "1")
    deep = repo.conn.execute("SELECT job_id FROM jobs WHERE campaign_id=? AND n=262144 AND status='queued' LIMIT 1",
                             (camp,)).fetchone()
    assert deep is not None, push_ladder.rungs(repo, camp, laws["pushed"])
    deep = deep["job_id"]
    _running(repo, deep, "2026-12-03T10:00:00Z")
    blocked = pressed.blocked_by_the_push(repo)
    assert blocked == {"campaign": camp, "law": laws["pushed"], "running": 1}, "every worker on the push's first law"
    state = focus.load(repo)
    asked = push.pauses(repo, state, laws["focus"])
    assert asked["law"] == laws["pushed"] and asked["running"] == 1 and asked["n"] == 262144, (
        "pushing another law first would pause its seed at N=262,144, above what a law beside it may run: "
        "the operator is asked first")
    assert push.pauses(repo, state, laws["pushed"]) is None, "pushing the first law again pauses nothing"
