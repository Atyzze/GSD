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
    assert films.LAYOUT_BYTES_PER_NODE_PAIR * 65536 ** 2 > 350 * GIB > films.LAYOUT_BYTES_PER_NODE_PAIR * 16384 ** 2


def test_the_largest_size_that_fits_is_said_from_the_ladder():
    room = 30 * GIB
    largest = films.largest_fitting(room, 2.0, 220)
    assert largest == 16384 and films.needed_bytes(65536, 65536, 220, None) > room
    assert films.largest_fitting(1024, 2.0, 220) is None
    found = {"n": 65536, "bytes": films.needed_bytes(65536, 65536, 220, None), "room_bytes": room, "fits": False, "largest_n": largest}
    said = films.refused_by_room(found)
    assert said.startswith("a film at N=65,536 needs ") and "the host's room is 30.0 GiB" in said and said.endswith("16,384")
    assert films.refused_by_room(dict(found, fits=True)) is None


def test_the_time_beside_the_replay_is_scaled_from_the_folder_s_own_largest_film_and_not_guessed_before_one():
    assert films.other_seconds([], 1024, 165) is None, "nothing made here: no time is said"
    made = [{"n": 256, "stages": 150, "seconds": {"replay": 10.0, "layout": 60.0, "frames": 15.0}, "finished_utc": "a"},
            {"n": 1024, "stages": 165, "seconds": {"replay": 40.0, "layout": 300.0, "frames": 30.0}, "finished_utc": "b"}]
    found = films.other_seconds(made, 2048, 165)
    assert found["from"] == {"n": 1024, "stages": 165, "seconds": 330.0} and found["seconds"] == pytest.approx(330.0 * 8, rel=1e-3)


def test_the_film_s_refusals_come_before_any_run_and_its_progress_can_stop_it(tmp_path):
    assert F.refusal({"moves": 6401}, 64).endswith("not whole sweeps of 64 nodes: no film")
    assert "mean-degree cap" in F.refusal({"moves": 6400, "ended_at_cap": True}, 64)
    assert F.refusal({"moves": 6400}, 64) is None
    assert F.frames_of(10) == 9 * F.STEPS + F.HOLD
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
        F.replay(dsl.normalize(spec), 64, 1, "empty", None, 40, 8, progress=told)
    assert seen[0] == ("replay", 0, len(F.marks(40, 8))) and seen[-1][1] == 2


def test_a_film_s_row_is_read_back_as_the_page_will_show_it():
    row = {"auxiliary_attempt_id": "film-abc-empty-n64-s3", "status": "done", "candidate_id": "abc", "campaign_id": "4",
           "submitted_utc": "t0", "started_utc": "t1", "finished_utc": "t2", "worker": "executor-3-1", "wall_seconds": 12.5,
           "metadata_json": '{"n": 64, "start": "empty", "seed": 3, "name": "C9 abc", "film": {"artifact": "f"}, '
                            '"seconds": {"replay": 1.0}, "stages_made": 10, "frames": 117}'}
    found = films.shown(row)
    assert (found["n"], found["start"], found["seed"], found["film"], found["stages"], found["frames"]) == (
        64, "empty", 3, {"artifact": "f"}, 10, 117)
    assert films.attempt_id("abc" * 10, 64, "square", 2) == "film-abcabcabcabcabca-square-n64-s2"
    assert np.isclose(films.LAYOUT_BYTES_PER_NODE_PAIR, 89)


def test_a_film_being_made_says_its_phase_its_share_and_its_time_left_at_its_own_pace():
    import calendar
    clock = calendar.timegm((2026, 12, 20, 22, 0, 0, 0, 0, 0))
    film = {"status": "running", "started_utc": "2026-12-20T21:50:00Z",
            "phases": {"replay": "2026-12-20T21:50:00Z", "layout": "2026-12-20T21:55:00Z"},
            "progress": {"phase": "layout", "done": 50, "of": 150}, "price": {"rest": {"seconds": 900.0, "layout_share": 0.8}}}
    left = films.left_of(film, clock)
    assert left["phase"] == "layout" and left["left_seconds"] == 780.0, "600 s more of the layout at its own pace, then the frames' 180 s"
    assert left["share"] == round(600 / 1380, 4) and left["said"].startswith("layout: 50 of 150, about 600 s of it left")
    unknown = films.left_of(dict(film, price={}), clock)
    assert unknown["left_seconds"] is None and unknown["said"].endswith("not timed in this folder yet")
    assert unknown["share"] == round((1 + 50 / 150) / 3, 4), "with no time known the bar is the phase's own share"
    assert films.left_of(dict(film, progress={"phase": "replay", "done": 0, "of": 165}), clock)["left_seconds"] is None
