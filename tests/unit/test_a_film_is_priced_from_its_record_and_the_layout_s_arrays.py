from __future__ import annotations

import numpy as np
import pytest

from graph_scale_dynamics.operations import films
from graph_scale_dynamics.research import film as F

GIB = 1024 ** 3


def test_a_film_needs_the_layout_s_arrays_or_its_seed_s_own_peak_and_its_stages_edges():
    assert films.needed_bytes(4096, 0, 220, None) == films.LAYOUT_BYTES_PER_NODE_PAIR * 4096 ** 2
    assert films.needed_bytes(4096, 10_000, 220, None) == films.LAYOUT_BYTES_PER_NODE_PAIR * 4096 ** 2 + 220 * 10_000 * films.EDGE_BYTES
    assert films.needed_bytes(64, 0, 10, 5 * GIB) == 5 * GIB, "a seed that took more than the layout prices the film by itself"
    assert films.LAYOUT_BYTES_PER_NODE_PAIR * 65536 ** 2 > 150 * GIB > 11 * GIB > films.LAYOUT_BYTES_PER_NODE_PAIR * 16384 ** 2


def test_the_largest_size_that_fits_is_said_from_the_ladder():
    room = 30 * GIB
    largest = films.largest_fitting(room, 2.0, 220)
    assert largest == 16384 and films.needed_bytes(65536, 65536, 220, None) > room
    assert films.largest_fitting(1024, 2.0, 220) is None
    found = {"n": 65536, "bytes": films.needed_bytes(65536, 65536, 220, None), "room_bytes": room, "fits": False, "largest_n": largest}
    said = films.refused_by_room(found)
    assert said.startswith("a film at N=65,536 needs ") and "the host's room is 30.0 GiB" in said and said.endswith("16,384")
    assert films.refused_by_room(dict(found, fits=True)) is None


def _made(n, stages, frames, layout, drawn, size, build=1122, wall=None, peak=None):
    return {"status": films.DONE, "n": n, "stages": stages, "frames": frames, "build": build, "wall_seconds": wall, "peak_bytes": peak,
            "seconds": {"replay": 10.0, "layout": layout, "frames": drawn}, "film": {"bytes": size}, "finished_utc": "2026-12-21T20:00:00Z"}


def test_a_film_is_timed_by_what_a_stage_and_a_frame_took_here_on_the_newest_build_that_made_one():
    assert films.expected(films.costs([]), 1024, 165, 40.0) is None, "nothing made here: no time is said"
    made = [_made(256, 150, 1000, 15.0, 100.0, 3_000_000, build=1121), _made(256, 150, 1000, 15.0, 50.0, 3_000_000),
            _made(1024, 150, 1000, 240.0, 100.0, 4_000_000)]
    model = films.costs(made)
    assert model["build"] == 1122 and {n: size["films"] for n, size in model["sizes"].items()} == {256: 1, 1024: 1}, (
        "a build that draws faster is not timed by the one before it")
    same = films.expected(model, 1024, 150, 40.0)
    frames, drawn = F.frames_of(150), F.drawn_of(150) / 150
    assert same["layout"] == pytest.approx(240.0 * drawn, abs=0.1) and same["frames"] == pytest.approx(0.1 * frames, abs=0.1) and same["replay"] == 40.0
    assert same["bytes"] == pytest.approx(4000 * frames, rel=1e-6) and same["timed_by"] == {"build": 1122, "films": 2, "measured": True}
    larger = films.expected(model, 4096, 150, 40.0)
    assert larger["layout"] == pytest.approx(240.0 * 16 * drawn, rel=1e-4), "a size not made here grows as the two nearest sizes did: here as N squared"
    assert not larger["timed_by"]["measured"]
    alone = films.expected(films.costs(made[2:]), 2048, 150, 0.0)
    assert alone["layout"] == pytest.approx(240.0 * drawn * 2 ** films.LAYOUT_GROWS_AS, rel=1e-4), "one size made: the layout as N cubed"


def test_the_film_s_refusals_come_before_any_run_and_its_progress_can_stop_it(tmp_path):
    assert F.refusal({"moves": 6401}, 64).endswith("not whole sweeps of 64 nodes: no film")
    assert "mean-degree cap" in F.refusal({"moves": 6400, "ended_at_cap": True}, 64)
    assert F.refusal({"moves": 6400}, 64) is None
    assert F.frames_of(10) - F.frames_of(4) == 6 * F.STEPS and F.frames_of(1) > F.HOLD and F.drawn_of(10) > 10
    seen = []

    def told(phase, done, of):
        seen.append((phase, done, of))
        if phase == "replay" and done == 2:
            raise films.Stopped(phase)

    spec = {"dsl_version": 1, "init": "empty",
            "dynamics": {"beta": 1.0, "kind": "equilibrium", "locality": 0.0, "sweeps": 30,
                         "move_mix": {"add": 0.5, "delete": 0.5, "swap": 0.0}},
            "terms": [{"coeff": {"c0": 1.0, "scale": "one"}, "op": "degree_cube_sum", "params": {}}]}
    from graph_scale_dynamics.dsl import dsl
    with pytest.raises(films.Stopped):
        F.replay(F.Chain(dsl.normalize(spec), 64, 1, "empty", None), 40, 8, progress=told)
    assert seen[0] == ("replay", 0, 40) and seen[-1][1] == 2, "it is told in sweeps from 1145, no longer in stages"


def test_a_film_s_row_is_read_back_as_the_page_will_show_it():
    row = {"auxiliary_attempt_id": "film-abc-empty-n64-s3", "status": "done", "candidate_id": "abc", "campaign_id": "4",
           "submitted_utc": "t0", "started_utc": "t1", "finished_utc": "t2", "worker": "executor-3-1", "wall_seconds": 12.5,
           "metadata_json": '{"n": 64, "start": "empty", "seed": 3, "name": "C9 abc", "film": {"artifact": "f"}, '
                            '"seconds": {"replay": 1.0}, "stages_made": 10, "frames": 117}'}
    found = films.shown(row)
    assert (found["n"], found["start"], found["seed"], found["film"], found["stages"], found["frames"]) == (
        64, "empty", 3, {"artifact": "f", "file": "C9_abc_N64_empty_seed3.mp4"}, 10, 117)
    assert films.attempt_id("abc" * 10, 64, "square", 2) == "film-abcabcabcabcabca-square-n64-s2"


def test_a_film_being_made_says_its_phase_its_share_and_its_time_left_at_its_own_pace():
    import calendar
    clock = calendar.timegm((2026, 12, 20, 22, 0, 0, 0, 0, 0))
    film = {"status": "running", "started_utc": "2026-12-20T21:50:00Z",
            "phases": {"replay": "2026-12-20T21:50:00Z", "layout": "2026-12-20T21:55:00Z"},
            "progress": {"phase": "layout", "done": 50, "of": 150}}
    plan = {"replay": 300.0, "layout": 720.0, "frames": 180.0}
    left = films.left_of(film, plan, clock)
    assert left["phase"] == "layout" and left["left_seconds"] == 780.0, "600 s more of the layout at its own pace, then the frames' 180 s"
    assert left["share"] == round(600 / 1380, 4) and left["said"] == "layout: 50 of 150" and left["elapsed_seconds"] == 600.0
    unknown = films.left_of(film, None, clock)
    assert unknown["left_seconds"] is None and unknown["said"].endswith(films.NOT_TIMED)
    assert unknown["share"] == round((1 + 50 / 150) / 3, 4), "with no time known the bar is the phase's own share"
    first = dict(film, progress={"phase": "replay", "done": 0, "of": 165}, phases={"replay": "2026-12-20T21:59:00Z"})
    assert films.left_of(first, plan, clock)["left_seconds"] == 240.0 + 720.0 + 180.0, "before a stage is done, the time it was priced at"
    drawing = dict(film, progress={"phase": "frames", "done": 100, "of": 400}, phases={"frames": "2026-12-20T21:59:40Z"})
    assert films.left_of(drawing, None, clock)["left_seconds"] == 60.0, "the last phase needs no other film to say its time"


def test_the_first_film_in_the_queue_that_fits_is_taken_and_a_large_one_is_not_passed_by_for_ever():
    asked = "2026-12-21T15:00:00Z"
    import calendar
    clock = calendar.timegm((2026, 12, 21, 15, 1, 0, 0, 0, 0))
    waiting = [{"attempt": "large", "bytes": 30 * GIB, "asked_utc": asked}, {"attempt": "small", "bytes": 1 * GIB, "asked_utc": asked}]
    assert films.next_that_fits(waiting, 40 * GIB, True, clock) == "large"
    assert films.next_that_fits(waiting, 5 * GIB, True, clock) == "small", "what fits beside the runs goes on"
    late = clock + films.PASSED_BY_SECONDS
    assert films.next_that_fits(waiting, 5 * GIB, True, late) is None, "passed by for ten minutes, it waits for the room the runs give back"
    assert films.next_that_fits(waiting, 5 * GIB, False, late) == "small", "with nothing running no room will come: the queue goes on"
    assert films.next_that_fits([], 5 * GIB, False, late) is None


def test_the_layout_holds_no_more_than_its_price():
    import tracemalloc
    n = 600
    ring = np.array([[at, at + 1] for at in range(n - 1)] + [[0, n - 1]] + [[at, at + 7] for at in range(n - 7)])
    stages = [{"sweeps": sweeps, "edges": ring, "energy": 0.0, "proposed": n, "accepted": 0} for sweeps in (1, 2)]
    F.layouts(stages[:1], n)
    tracemalloc.start()
    F.layouts(stages, n)
    held = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert 24 * n * n < held < films.LAYOUT_BYTES_PER_NODE_PAIR * n * n, held / n / n


def test_a_run_made_again_whose_later_sweeps_cost_nothing_is_told_from_its_record_and_not_from_its_first_sweeps():
    import calendar
    clock = calendar.timegm((2026, 12, 24, 19, 0, 0, 0, 0, 0))
    film = {"status": "running", "started_utc": "2026-12-24T18:59:50Z", "phases": {"replay": "2026-12-24T18:59:50Z"}, "progress": {"phase": "replay", "done": 10_000, "of": 1_000_000}}
    plan = {"replay": 60.0, "layout": 100.0, "frames": 50.0}
    assert films.left_of(film, plan, clock)["left_seconds"] == 50.0 + 100.0 + 50.0, "at the pace of its first sweeps it would be 990 s"
    late = dict(film, phases={"replay": "2026-12-24T18:58:20Z"}, progress={"phase": "replay", "done": 500_000, "of": 1_000_000})
    assert films.left_of(late, plan, clock)["left_seconds"] == 100.0 + 100.0 + 50.0, "past the time of its record its own pace is all there is"
