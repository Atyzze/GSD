from __future__ import annotations


from graph_scale_dynamics.research import plateau_break as PB


def test_a_plateau_that_holds_a_wobble_a_gap_and_the_small_rungs_mark_nothing():
    sizes = [64, 256, 1024, 4096, 16384, 65536]
    errors = [0.5, 0.3, 0.05, 0.05, 0.05, 0.05]
    assert PB.breaks(sizes, [1.0, 1.9, 2.0, 2.0, 2.01, 2.0], errors) == [], "held to the top"
    wobble = PB.breaks(sizes, [1.0, 1.9, 2.0, 2.0, 2.0, 2.18], errors)
    assert wobble == [], "2.5 standard errors: unsettled, not a break"
    gap = PB.breaks(sizes, [1.0, 1.9, 2.0, None, 2.0, 3.0], errors)
    assert gap == [], "a refused rung ends a run: one settled step after it is no plateau"
    small = PB.breaks([64, 256, 1024, 4096], [2.0, 2.0, 2.0, 3.0], [0.05] * 4)
    assert small == [], "the rungs below 1,024 do not make a plateau"
    two_steps = PB.breaks(sizes, [1.0, 1.9, 2.0, 2.0, 2.0, 1.2], errors)
    assert [(b["plateau_from"], b["break_at"], b["direction"]) for b in two_steps] == [(1024, 65536, "down")]
    assert PB.reading(sizes, [1.0, 1.9, 2.0, 2.0, 2.0, 1.2], errors)["label"] == PB.LABEL
