from __future__ import annotations

from graph_scale_dynamics.reporting.chains_meeting_report import chains_meeting


def _check(sweeps, passed, start="empty", rest=None):
    certificate = {} if rest is None else {"at_rest": {"limit_late_descent_share": 0.01,
                                                       "chains": {start: {"late_descent_share": rest}}}}
    return {"start": start, "cumulative_sweeps": sweeps, "multiplier": sweeps // 100, "passed": passed, "certificate": certificate}


def _row(law, n, seed, checks, reading="agreeing", reason="completed", multiplier=8, audit=False):
    health = {"sampling_checkpoints": checks, "equilibration": {"sweeps_multiplier": multiplier},
              "starts": {start: {"rung_terminal": {"reason": reason}} for start in {check["start"] for check in checks}}}
    if audit:
        health["sampler"] = {"sampler_audit": True}
    return {"candidate_id": law, "n": n, "seed": seed,
            "metrics": {"health": health, "meeting_reading": {"reading": reading}}}


def test_when_each_run_settled_per_rung_and_how_many_never_did():
    rows = [
        _row("a", 1024, 0, [_check(200, False), _check(400, True), _check(800, True), _check(300, True, "bcc")]),
        _row("a", 1024, 1, [_check(200, True), _check(400, False), _check(800, True), _check(1600, True)]),
        _row("b", 1024, 0, [_check(200, False), _check(400, False)], reading="disagreeing_while_moving", reason="ceiling"),
        _row("b", 1024, 0, [_check(100, False)], reading="disagreeing_while_moving", multiplier=1),
        _row("a", 4096, 0, [_check(400, True)]),
        _row("c", 1024, 0, [_check(200, True)], audit=True),
    ]
    section = chains_meeting(rows)
    first = section["rungs"][0]
    assert first["n"] == 1024 and first["seeds"] == 3 and first["laws"] == 2
    assert first["readings"] == {"agreeing": 2, "disagreeing_while_moving": 1}
    assert first["ends"] == {"completed": 3, "ceiling": 1}, "a run a start and a seed"
    finite = first["finite"]
    assert (finite["seeds"], finite["met"], finite["never"]) == (4, 3, 1)
    assert finite["sweeps"]["median"] == 400 and finite["sweeps"]["max"] == 800
    assert finite["share_of_the_run"]["median"] == 0.5
    assert "zero_temperature" not in first
    assert section["rungs"][1]["n"] == 4096 and section["rungs"][1]["finite"]["sweeps"]["median"] == 400


def test_a_zero_temperature_run_is_counted_apart():
    rows = [_row("z", 4096, 0, [_check(300, False, rest=0.2), _check(600, True, rest=0.004), _check(1200, True, rest=0.002)],
                 reading="frozen")]
    rung = chains_meeting(rows)["rungs"][0]
    assert "finite" not in rung
    cold = rung["zero_temperature"]
    assert (cold["seeds"], cold["met"], cold["never"]) == (1, 1, 0)
    assert cold["sweeps"]["median"] == 600 and cold["share_of_the_run"]["median"] == 0.5


def test_no_checks_no_rungs_and_the_record_carries_the_section():
    assert chains_meeting([])["rungs"] == []
    assert chains_meeting([{"candidate_id": "x", "n": 64, "seed": 0, "metrics": {}}])["rungs"] == []
    from graph_scale_dynamics.research.record_report import build_record_sections
    sections = build_record_sections({}, [_row("a", 256, 0, [_check(100, True)])])
    assert sections["chains_meeting"]["rungs"][0]["finite"]["met"] == 1
