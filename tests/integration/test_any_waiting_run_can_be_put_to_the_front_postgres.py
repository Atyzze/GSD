from __future__ import annotations

import pytest

from tests.integration.test_the_fleet_runs_one_mode_at_a_time_and_the_push_its_own_ladder_postgres import folder
from tests.integration.test_what_the_operator_started_last_runs_first_and_a_press_s_runs_take_turns_postgres import host

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")
__all__ = ["folder", "host"]


def _by(repo, job: str) -> str | None:
    return repo.conn.execute("SELECT requested_by FROM jobs WHERE job_id=?", (job,)).fetchone()["requested_by"]


def test_a_run_started_now_has_a_worker_within_seconds_and_keeps_it(host):
    from graph_scale_dynamics.operations import held_runs
    repo, clock, fleet, queue, press = host
    fleet = fleet(4)
    design, older = queue(6), press(2)
    clock.on(100)
    newer = press(2)
    clock.on(4)
    fleet.settles()
    assert sorted(fleet.runs()) == sorted(older + newer)
    clock.on(100)
    last = design[5]
    said = held_runs.to_the_front(repo, last)
    assert said["changed"] and said["state"] == held_runs.WAITS and "first in line" in said["said"] and "within seconds" in said["said"]
    assert held_runs.in_line(repo, last) == {"first": True, "but": None} and held_runs.in_line(repo, design[4]) is None
    clock.on(1)
    [moved] = fleet.settles()
    assert moved["took"] == last and moved["gave"] in older, "with every worker on what they started, the oldest of it makes room"
    assert _by(repo, last) == "put first, on the operator's press"
    for _ in range(30):
        clock.on(60)
        fleet.settles()
        assert last in fleet.runs(), "and it gives its place to nothing started before it"
    [newest] = press(1)
    assert held_runs.in_line(repo, last) == {"first": False, "but": None}
    clock.on(4)
    assert [row["took"] for row in fleet.settles()] == [newest]


def test_what_they_did_not_start_makes_room_first(host):
    from graph_scale_dynamics.operations import held_runs
    repo, clock, fleet, queue, press = host
    fleet = fleet(3)
    pressed, design = press(2), queue(3)
    fleet.settles()
    clock.on(100)
    waits = next(job for job in design if job not in fleet.runs())
    held_runs.to_the_front(repo, waits)
    clock.on(4)
    [moved] = fleet.settles()
    assert moved["took"] == waits and moved["gave"] in design and set(pressed) < set(fleet.runs())


def test_of_runs_put_first_by_one_press_none_is_first_in_line_until_it_is_put_there_itself(host):
    from graph_scale_dynamics.operations import held_runs, run_window
    from graph_scale_dynamics.scheduling import pressed
    repo, clock, fleet, _queue, press = host
    fleet = fleet(2)
    all_of_a_size = press(5)
    clock.on(100)
    pressed.note_put_first(repo, all_of_a_size)
    clock.on(4)
    fleet.settles()
    waits = [job for job in all_of_a_size if job not in fleet.runs()]
    line = lambda job: run_window.line_of(repo, job, held_runs.state_of(repo, job))  # noqa: E731
    assert len(waits) == 3 and [line(job) for job in waits] == [{"first": False, "but": None, "press": "to_the_front"}] * 3
    clock.on(60)
    assert fleet.settles() == [], "they take turns with the two that run, of a quarter of an hour each"
    held_runs.to_the_front(repo, waits[2])
    assert line(waits[2]) == {"first": True, "but": None, "press": None} and line(waits[0])["press"] == "to_the_front"
    clock.on(4)
    [moved] = fleet.settles()
    assert moved["took"] == waits[2] and moved["gave"] in all_of_a_size
    held_runs.to_the_front(repo, waits[0])
    clock.on(1)
    held_runs.to_the_front(repo, waits[1])
    assert [line(job)["first"] for job in waits[:2]] == [False, True], "the one put there last"


def test_a_run_is_not_first_while_one_of_its_moment_waits_beside_it_or_runs_already(host):
    from graph_scale_dynamics.operations import held_runs
    from graph_scale_dynamics.scheduling import pressed
    repo, clock, fleet, _queue, press = host
    fleet = fleet(2)
    three = press(3)
    pressed.note_put_first(repo, three)
    assert not fleet.runs() and [held_runs.in_line(repo, job)["first"] for job in three] == [False] * 3, "all three wait"
    clock.on(4)
    fleet.settles()
    [last] = [job for job in three if job not in fleet.runs()]
    assert held_runs.in_line(repo, last) == {"first": False, "but": None}, "the other two run, and give it no place before their turn is over"


def test_where_every_worker_makes_a_video_it_is_not_told_that_one_comes_within_seconds(host):
    from graph_scale_dynamics.operations import films, held_runs
    repo, clock, _fleet, queue, _press = host
    [waits] = queue(1)
    for at in range(films.slots(repo)):
        repo.conn.execute("INSERT INTO auxiliary_attempts(auxiliary_attempt_id,campaign_id,work_kind,status,started_utc,metadata_json) SELECT ?,campaign_id,?,?,?,? FROM jobs WHERE job_id=?", (f"film-{at}", films.WORK_KIND, "running", clock.stamp(), "{}", waits))
    said = held_runs.to_the_front(repo, waits)
    assert "first in line: but every worker makes a video" in said["said"] and held_runs.in_line(repo, waits) == {"first": True, "but": held_runs.ALL_ELSEWHERE}
    repo.conn.execute("DELETE FROM auxiliary_attempts WHERE auxiliary_attempt_id='film-0'")
    assert held_runs.in_line(repo, waits) == {"first": True, "but": None}


def test_who_asked_for_a_run_is_not_lost_when_it_is_put_first(host):
    from graph_scale_dynamics.operations import engine_bench, held_runs, to_the_end
    from graph_scale_dynamics.scheduling import pressed
    repo, _clock, _fleet, queue, _press = host
    by_hand, carried, bench = (queue(1, by=by)[0] for by in (f"written by hand a1a1, {pressed.MARK}", to_the_end.BY, f"{engine_bench.BY} 7"))
    held_runs.to_the_front(repo, by_hand)
    assert _by(repo, by_hand) == f"written by hand a1a1, {pressed.MARK}"
    held_runs.to_the_front(repo, carried)
    assert _by(repo, carried) == to_the_end.BY_PRESS, "the name such a run has when they ask for it themselves"
    with pytest.raises(ValueError, match="bench of the engines"):
        held_runs.to_the_front(repo, bench)
    assert _by(repo, bench) == f"{engine_bench.BY} 7" and held_runs.in_line(repo, bench) is None
    assert [row["job_id"] for row in pressed.waiting(repo)] == [by_hand, carried] or [row["job_id"] for row in pressed.waiting(repo)] == [carried, by_hand]


@pytest.mark.parametrize("before", ["pause", "end"])
def test_a_run_that_was_paused_or_ended_is_taken_up_again_at_once(host, before):
    from graph_scale_dynamics.operations import held_runs
    repo, clock, fleet, queue, press = host
    fleet = fleet(2)
    [stopped], _others = queue(1), press(2)
    getattr(held_runs, before)(repo, stopped)
    fleet.settles()
    clock.on(100)
    assert fleet.settles() == [] and stopped not in fleet.runs() and held_runs.state_of(repo, stopped) in (held_runs.PAUSED, held_runs.ENDED)
    held_runs.to_the_front(repo, stopped)
    clock.on(4)
    assert [row["took"] for row in fleet.settles()] == [stopped] and held_runs.paused(repo) == {}


def test_what_keeps_a_run_waiting_all_the_same_is_said(host):
    from graph_scale_dynamics.operations import held_runs
    repo, _clock, _fleet, queue, _press = host
    [small] = queue(1)
    law = repo.conn.execute("SELECT candidate_id FROM jobs WHERE job_id=?", (small,)).fetchone()["candidate_id"]
    [large] = queue(1, of=law, n=256)
    repo.conn.execute("UPDATE jobs SET spec_json=?", ('{"execution": {"one_shot": {"run_length_floor_from": 64}}}',))
    assert held_runs.to_the_front(repo, large)["said"].endswith("a worker takes it within seconds. With none free, another run saves itself, gives up its place and goes on later"), "a smaller run nobody pressed for is passed by"
    repo.conn.execute("UPDATE jobs SET status='leased' WHERE job_id=?", (small,))
    assert "but a smaller size of its law has not ended yet" in held_runs.to_the_front(repo, large)["said"] and held_runs.in_line(repo, large)["but"].startswith("a smaller size")
    repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (small,))
    repo.conn.execute("UPDATE campaigns SET workers_target=0")
    assert held_runs.to_the_front(repo, large)["said"].endswith("but the campaign it belongs to is paused")


def test_a_run_that_runs_or_is_over_is_left_as_it_is(host):
    from graph_scale_dynamics.operations import held_runs
    repo, _clock, fleet, queue, _press = host
    fleet = fleet(1)
    [runs] = queue(1)
    fleet.settles()
    assert not held_runs.to_the_front(repo, runs)["changed"] and _by(repo, runs) is None
    fleet.ends(runs)
    assert not held_runs.to_the_front(repo, runs)["changed"]
    with pytest.raises(ValueError, match="no run 'nothing'"):
        held_runs.to_the_front(repo, "nothing")
