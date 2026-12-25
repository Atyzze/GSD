from __future__ import annotations

import json

import numpy as np
import pytest

from graph_scale_dynamics.research import film as F

SPEC = {"dsl_version": 1, "init": "empty",
        "dynamics": {"beta": 4.0, "kind": "equilibrium", "locality": 0.0, "sweeps": 30, "zero_temperature": False, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}},
        "terms": [{"coeff": {"c0": 5.0, "scale": "one"}, "op": "degree_anchor", "params": {"k": 4}}, {"coeff": {"c0": -6.0, "scale": "one"}, "op": "induced_square_count", "params": {}},
                  {"coeff": {"c0": 1.0, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}
LAW = "a283415b10db0ffe8669e64a137ad31828519a342b2750888fdd4fca3b77babe"
RING = np.array([[i, (i + 1) % 32] if i < 31 else [0, 31] for i in range(32)], dtype=np.int64)


def _spec():
    from graph_scale_dynamics.dsl import dsl
    return dsl.normalize(json.loads(json.dumps(SPEC)))


def _stage(sweeps, accepted, swaps=None):
    return {"sweeps": sweeps, "edges": RING, "energy": 0.0, "proposed": 1000 * sweeps, "accepted": accepted, "work": sweeps, **({} if swaps is None else {"swaps": swaps})}


def test_it_counts_the_last_twenty_changes_or_more_so_that_one_change_does_not_throw_it():
    stages = [_stage(1, 100, 10), _stage(2, 200, 60), _stage(4, 201, 60), _stage(8, 201, 60), _stage(16, 230, 88), _stage(32, 230, 88)]
    assert F.CHANGES_ENOUGH == 20
    assert [one["swapped"] for one in F.layouts(stages, 32)] == [0.1, 0.5, pytest.approx(50 / 101), pytest.approx(50 / 101), pytest.approx(28 / 29), pytest.approx(28 / 29)]
    assert [one["swapped"] for one in F.layouts([_stage(1, 0, 0), _stage(2, 4, 3), _stage(4, 4, 3)], 32)] == [None, 0.75, 0.75], "of fewer than twenty in all it counts them all, of none it says nothing"
    assert [one["swapped"] for one in F.layouts([_stage(1, 40), _stage(2, 80, 60), _stage(4, 120, 95)], 32)] == [None, 0.75, 0.875], "nor where a stage does not know its swaps"


def test_a_chain_s_stages_know_the_swaps_among_their_changes():
    from graph_scale_dynamics.engine import engine as E
    n, seed, sweeps = 32, 4, 60
    block = next(chain for chain in E.run_simulation(_spec(), n, seed, target_sweeps=sweeps, **F.work_of(n))["sampling_checkpoint"]["chains"] if chain["start"] == "empty")
    run = F.replay(F.Chain(_spec(), n, seed, "empty", None), sweeps, 12)
    assert (run[-1]["swaps"], run[-1]["accepted"]) == (block["accepted"]["swap"], sum(block["accepted"].values())) and 0 < run[-1]["swaps"] < run[-1]["accepted"]
    assert all(now["swaps"] >= before["swaps"] for before, now in zip(run, run[1:], strict=False))


def test_it_is_drawn_over_the_other_three_in_a_colour_and_a_line_of_its_own_and_said_among_the_counters():
    head = dict(F.header(LAW, 0, _spec(), start="empty", n=32, seed=4))
    course = F.layouts([_stage(1, 100, 10), _stage(10, 200, 100), _stage(100, 300, 199), _stage(1000, 300, 199)], 32)
    screen = F.Screen(head, course)
    lines = [line for line in screen.figure.axes[1].get_lines() if len(line.get_xdata()) == len(course)]
    assert [line.get_color() for line in lines] == [F.ACCEPTED, F.PIECE, F.DEGREE, F.SWAPPED] and lines[-1].is_dashed() and not any(line.is_dashed() for line in lines[:-1])
    assert list(lines[-1].get_ydata()) == pytest.approx([0.1, 0.9, 0.99, 0.99])
    texts = [text.get_text() for text in screen.figure.texts]
    assert "swaps among them, 0 to 100%" in texts
    screen.draw(course[1], course[1]["place"], [(RING, 0.5)], 10)
    assert "moves accepted 1.1%, 90% of them swaps  largest piece" in screen.state[1].get_text()
    screen.draw(course[3], course[3]["place"], [(RING, 0.5)], 1000)
    assert "moves accepted none  largest piece" in screen.state[1].get_text()


def test_a_law_whose_last_changes_are_few_keeps_every_word_under_the_graph_inside_the_picture():
    head = dict(F.header(LAW, 0, _spec(), start="empty", n=32, seed=4))
    course = [dict(one, accepted=share) for one, share in zip(F.layouts([_stage(1, 100, 10), _stage(10, 200, 100), _stage(10 ** 9, 201, 101)], 32), (0.5, 0.1, 3e-13), strict=True)]
    screen = F.Screen(head, course)
    renderer = screen.canvas.get_renderer()
    keys = [text.get_window_extent(renderer) for text in screen.figure.texts if text.get_color() in (F.ACCEPTED, F.PIECE, F.DEGREE, F.SWAPPED)]
    assert len(keys) == 4 and max(box.x1 for box in keys) <= F.WIDTH - F.EDGE + 3 and all(left.x1 < right.x0 for left, right in zip(keys, keys[1:], strict=False))


def test_a_film_s_record_keeps_it(tmp_path):
    n, seed, sweeps = 32, 4, 200
    run = F.replay(F.Chain(_spec(), n, seed, "empty", None), sweeps, 8)
    F.film(law=LAW, class_number=0, spec=SPEC, start="empty", n=n, seed=seed, record={}, out=tmp_path / "film.mp4", stages=8, so_far={"moves": n * sweeps, "graph": F.graph_digest(run[-1]["edges"])})
    course = json.loads((tmp_path / "film.json").read_text(encoding="utf-8"))["course"]
    assert len(course["swapped"]) == len(course["sweeps"]) and course["swapped"][-1] is not None and all(share is None or 0 <= share <= 1 for share in course["swapped"])
