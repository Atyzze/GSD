from __future__ import annotations

from graph_scale_dynamics.reporting import study_bundle as B


def test_the_clock_names_each_step_as_it_begins_and_keeps_what_each_took():
    now = [0.0]
    said: list[dict] = []
    clock = B.StepClock(said.append, clock=lambda: now[0])
    clock.step("focus")
    now[0] = 2.0
    clock.step("tables")
    now[0] = 92.5
    clock.step("archive")
    now[0] = 95.0
    clock.step(None)
    assert clock.seconds == {"focus": 2.0, "tables": 90.5, "archive": 2.5}
    assert [s["step"] for s in said] == ["focus", "tables", "archive", None]
    assert said[1]["index"] == 5 and said[1]["of"] == len(B.STEPS) and said[1]["words"].startswith("the tables")
    assert said[2]["done"] == [{"step": "focus", "seconds": 2.0}, {"step": "tables", "seconds": 90.5}]
    assert said[3]["index"] == said[3]["of"] and said[3]["words"] == "done"


def test_a_page_that_cannot_be_told_never_stops_the_bundle():
    def broken(_step):
        raise OSError("the database went away")

    clock = B.StepClock(broken)
    clock.step("focus")
    clock.step(None)
    assert set(clock.seconds) == {"focus"}
