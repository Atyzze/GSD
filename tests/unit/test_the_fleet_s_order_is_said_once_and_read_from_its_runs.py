from __future__ import annotations

from graph_scale_dynamics.observability import fleet_order as F

CAMPAIGNS = [{"campaign_id": "1", "study_design": {"kind": "blind"}},
             {"campaign_id": "5", "study_design": {"kind": "focus", "focus": {"part": "N"}}},
             {"campaign_id": "9", "study_design": {"kind": "focus", "focus": {"part": "P"}}},
             {"campaign_id": "7", "study_design": None}]


def _row(job, campaign, created, number=None, started=None, finished=None, *, status="done", error=None, by=None,
         wall=None):
    return {"job_id": job, "campaign_id": campaign, "candidate_id": "l", "n": 64, "seed": 0, "status": status,
            "requested_by": by, "created_utc": created, "number": number, "started_utc": started,
            "finished_utc": finished, "wall_seconds": wall, "user_cpu_seconds": None, "error_class": error}


def test_each_run_is_a_part_of_the_order_and_a_press_is_first_whatever_its_campaign():
    from graph_scale_dynamics.scheduling import pressed
    parts = F.parts_of(CAMPAIGNS)
    assert parts == {"1": F.BLIND, "5": F.CLASS, "9": F.PUSH, "7": F.CLASS}
    assert F.part_of({"campaign_id": "1", "requested_by": pressed.BY}, parts) == F.PRESS
    assert F.ORDER == (F.PRESS, F.PUSH, F.CLASS, F.BLIND) and "998" in F.SAID


def test_the_hour_before_a_bundle_says_who_held_the_fleet_what_gave_its_slot_and_when_it_idled():
    parts = F.parts_of(CAMPAIGNS)
    from graph_scale_dynamics.scheduling import pressed
    rows = [_row("b1", "1", "2026-12-07T15:00:00Z", 1, "2026-12-07T15:00:00Z", "2026-12-07T15:10:00Z",
                 error="preempted_fleet_mode", wall=600.0),
            _row("b1", "1", "2026-12-07T15:00:00Z", 2, "2026-12-07T15:20:00Z", "2026-12-07T15:30:00Z", wall=600.0),
            _row("p1", "5", "2026-12-07T15:09:00Z", 1, "2026-12-07T15:10:00Z", "2026-12-07T15:20:00Z",
                 by=pressed.BY, wall=600.0),
            _row("q1", "1", "2026-12-07T15:40:00Z", status="queued")]
    found = F.reading(rows, parts, until="2026-12-07T16:00:00Z", hours=1.0)
    assert found["core_seconds"] == {F.PRESS: 600.0, F.PUSH: 0.0, F.CLASS: 0.0, F.BLIND: 1200.0}
    assert found["gave"]["preempted_fleet_mode"]["runs"] == 1 and found["gave"]["preempted_fleet_mode"]["of"][F.BLIND] == 1
    assert found["lost_at_most_seconds"] == 600.0 and found["lost_at_most_share"] == round(600 / 1800, 4)
    assert found["idle_minutes"][0] == "2026-12-07T15:40:00Z" and len(found["idle_minutes"]) == 20, (
        "a run queued from 15:40 and none running: twenty idle minutes, the stall 998 closed")
    resumed = F.reading(rows[:3], parts, until="2026-12-07T16:00:00Z", hours=1.0)
    assert resumed["idle_minutes"] == [], "a run that gave its slot waited while the press ran, never on an idle fleet"
    hours = F.by_hour(rows, parts)
    assert [h["hour"] for h in hours] == ["2026-12-07T15"] and hours[0]["gave"] == {"preempted_fleet_mode": 1}


def test_an_idle_minute_is_a_whole_minute_queued_with_nothing_running_not_the_second_a_worker_leases_its_next_run():
    parts = F.parts_of(CAMPAIGNS)
    rows, at = [], 0
    for k in range(40):
        for worker in range(2):
            began = f"2026-12-08T01:{(at + 2 * k) // 60:02d}:{(at + 2 * k) % 60:02d}Z"
            ended = f"2026-12-08T01:{(at + 2 * k + 1) // 60:02d}:{(at + 2 * k + 1) % 60:02d}Z"
            rows.append(_row(f"r{k}-{worker}", "1", "2026-12-08T01:00:00Z", 1, began, ended, wall=1.0))
    found = F.reading(rows, parts, until="2026-12-08T01:02:00Z", hours=2 / 60)
    assert found["idle_minutes"] == [], (
        "runs of a second each, both workers between two runs for a second at a time: no minute is idle")
    assert found["idle_seconds"] == 39.0, "each second between two runs, both workers at once, is counted"
    stalled = rows[:2] + [_row("late", "1", "2026-12-08T01:00:00Z", 1, "2026-12-08T01:02:30Z",
                               "2026-12-08T01:02:40Z", wall=10.0)]
    found = F.reading(stalled, parts, until="2026-12-08T01:03:00Z", hours=3 / 60)
    assert found["idle_minutes"] == ["2026-12-08T01:01:00Z"], (
        "queued from 01:00:00 and started at 01:02:30: the whole minute from 01:01 idle, the minutes around it not whole")
    assert found["idle_seconds"] == 149.0
    assert "whole minute" in found["idle_said"]


def test_where_a_bundle_has_no_runs_the_seeds_ends_say_the_longest_stretch_with_none():
    ends = ["2026-12-08T01:00:00Z", "2026-12-08T01:00:00Z", "2026-12-08T01:01:30Z", "2026-12-08T01:08:00Z", None,
            "2026-12-08T01:09:00Z"]
    found = F.quiet_stretches(ends)
    assert found["ends"] == 5 and found["first"] == "2026-12-08T01:00:00Z" and found["last"] == "2026-12-08T01:09:00Z"
    assert found["longest"] == {"from": "2026-12-08T01:01:30Z", "to": "2026-12-08T01:08:00Z", "minutes": 6.5}
    assert found["stretches"] == 1, "one stretch of five minutes or more with no seed ending"
    assert F.quiet_stretches(["2026-12-08T01:00:00Z"])["longest"] is None
