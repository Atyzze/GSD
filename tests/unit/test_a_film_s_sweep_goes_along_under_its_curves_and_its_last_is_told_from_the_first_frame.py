from __future__ import annotations

import math

import numpy as np
import pytest

from graph_scale_dynamics.domain.version import BUILD_NUMBER
from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.research import film as F
from graph_scale_dynamics.research import film_pace

LAW = dsl.normalize({"dsl_version": 1, "init": "empty", "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 1.0, "scale": "one"}}],
                     "dynamics": {"kind": "equilibrium", "beta": 4.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}, "sweeps": 50}})
LONG = 33_554_432_000
RING, CHORDS = np.array([[0, 1], [1, 2], [2, 3]]), np.array([[0, 2], [1, 3]])


def _head(**more):
    return dict(F.header("a" * 64, 0, LAW, start="empty", n=4, seed=1), **more)


def _course(*sweeps, **more):
    return [dict({"sweeps": sweep, "mean_degree": 2.0, "h": 0.5, "junctions": 3, "accepted": 0.02, "largest": 0.9, "pieces": 4, "kept": 0.9,
                  "degrees": np.array([1, 2, 2, 1]), "place": np.array([[0.0, 0.0], [0.4, 0.0], [0.4, 0.4], [0.0, 0.4]])}, **more) for sweep in sweeps]


def _drawn(screen, one, sweep=None):
    return screen.draw(one, one["place"], [(RING, 0.55)], one["sweeps"] if sweep is None else sweep)


def _texts(screen):
    renderer = screen.canvas.get_renderer()
    return {text.get_text(): text.get_window_extent(renderer) for text in screen.figure.texts if text.get_text().strip()}


def _curves(screen):
    return screen.figure.axes[1].get_window_extent()


def _line(screen):
    return float(screen.now.get_transform().transform((screen.now.get_xdata()[0], 0.0))[0])


def _middle(box):
    return (box.x0 + box.x1) / 2


@pytest.mark.parametrize("last", [100_000, LONG])
def test_the_sweep_stands_under_the_curves_at_the_line_and_inside_the_picture_at_both_ends(last):
    screen = F.Screen(_head(), _course(0, 3, 1000, last))
    for sweep in (0, 0.7, 12.34, 1000, last / 7, last):
        _drawn(screen, _course(sweep)[0])
        texts, said = _texts(screen), f"sweep {F.swept(sweep)}"
        assert [text for text in texts if text.startswith("sweep")] == [said] and not any("sweep" in text.get_text() for text in screen.state), "it has left the counters above"
        box, curves = texts[said], _curves(screen)
        assert box.y1 <= curves.y0 and box.y0 > texts[F.last_said(last, False)].y1, "between the curves and the numbers that stand still"
        assert F.EDGE - 1 <= box.x0 and box.x1 <= F.WIDTH - F.EDGE + 1, f"{said!r} leaves the picture: {box}"
        assert box.x0 - 2 <= _line(screen) <= box.x1 + 2, "the line meets it"
        if F.EDGE + 2 < box.x0 and box.x1 < F.WIDTH - F.EDGE - 2:
            assert _middle(box) == pytest.approx(_line(screen), abs=1.5)
    assert _line(screen) == pytest.approx(F.WIDTH - F.EDGE, abs=1)
    _drawn(screen, _course(0)[0])
    assert _line(screen) == pytest.approx(F.EDGE, abs=1)


@pytest.mark.parametrize("last", [100_000, LONG])
def test_the_marks_name_the_sweeps_at_a_quarter_half_and_three_quarters_of_the_width(last):
    screen = F.Screen(_head(), _course(0, 3, 1000, last))
    _drawn(screen, _course(3)[0])
    texts, across = _texts(screen), math.log10(last / film_pace.FIRST_LOOK)
    for share in (0.25, 0.5, 0.75):
        at, sweep = F.EDGE + share * (F.WIDTH - 2 * F.EDGE), film_pace.FIRST_LOOK * 10 ** (share * across)
        [said] = [text for text, box in texts.items() if box.y1 < _curves(screen).y0 and abs(_middle(box) - at) < 2 and text != "sweep 3"]
        assert float(said.replace(",", "")) == pytest.approx(sweep, rel=0.01) and abs(sweep / last - share) > 0.2, "the sweep at that place, not that share of them all"
        _drawn(screen, _course(sweep)[0])
        assert _line(screen) == pytest.approx(at, abs=1), "the line stands on the mark when the video is there"


def test_the_last_sweep_stands_at_the_right_end_from_the_first_frame_on():
    head, course = _head(), _course(0, 5, LONG)
    stages = [{"edges": RING}] * 3
    seen, draw = [], F.Screen.draw

    def watched(screen, *given):
        seen.append((given[-1], dict(_texts(screen))))
        return draw(screen, *given)
    F.Screen.draw = watched
    try:
        next(F.frames(head, stages, course))
    finally:
        F.Screen.draw = draw
    [(sweep, texts)] = seen
    assert sweep == 0 and texts["33,554,432,000 sweeps"].x1 == pytest.approx(F.WIDTH - F.EDGE, abs=2)
    assert [F.last_said(1, False), F.last_said(2, False), F.last_said(5_427_199.95, True)] == ["1 sweep", "2 sweeps", "5,427,199 so far"]


@pytest.mark.parametrize("under_way", [False, True], ids=["a run that has ended", "a run under way"])
def test_the_video_of_a_run_under_way_says_so_far_and_that_of_an_ended_run_does_not(under_way, tmp_path, monkeypatch):
    n, sweeps, moves = 32, 90, 32 * 90 + (13 if under_way else 0)
    chain = F.Chain(LAW, n, 3, F.EMPTY, None)
    end = chain.until(moves) if under_way else chain.to(sweeps)
    drawn = {}
    monkeypatch.setattr(F, "frames", lambda head, stages, laid, paces=None: drawn.update(head=head, laid=laid) or [])
    monkeypatch.setattr(F, "encode", lambda *_a, **_k: 0)
    monkeypatch.setattr(F, "cover", lambda *_a, **_k: None)
    F.film(law="a" * 64, class_number=None, spec=LAW, start=F.EMPTY, n=n, seed=3, record={"moves": moves, "init": "empty"}, out=tmp_path / "one.mp4", stages=12,
           so_far={"moves": moves, "graph": F.graph_digest(end["edges"])} if under_way else None)
    said = [text.get_text() for text in F.Screen(drawn["head"], drawn["laid"]).figure.texts]
    assert ("90.4 so far" in said, "90 sweeps" in said) == (under_way, not under_way)


@pytest.mark.parametrize("so_far", [False, True])
@pytest.mark.parametrize("last", [2, 1000, LONG, 10 ** 15])
def test_no_number_runs_into_another_wherever_the_line_stands(last, so_far):
    from matplotlib.transforms import Bbox
    screen = F.Screen(_head(so_far=so_far), _course(0, 1, last))
    for share in np.linspace(0, 1, 41):
        _drawn(screen, _course(last)[0], F.between(0, last, share))
        boxes = [(said, box) for said, box in _texts(screen).items() if box.y1 <= _curves(screen).y0]
        assert len(boxes) == 5, "the sweep, three marks and the last"
        for at, (one, box) in enumerate(boxes):
            assert box.x0 >= F.EDGE - 1 and box.x1 <= F.WIDTH - F.EDGE + 1 and box.y0 >= 0, f"{one!r} leaves the picture"
            for other, beside in boxes[at + 1:]:
                assert Bbox.intersection(box, beside) is None, f"{one!r} runs into {other!r}"


def test_a_run_of_one_stage_or_two_is_drawn_and_a_number_stands_once():
    for sweeps in ((0,), (1,), (7,), (0, 1), (100, 101), (LONG, LONG)):
        course = _course(*sweeps)
        screen = F.Screen(_head(), course)
        for one in course:
            assert _drawn(screen, one).shape == (F.HEIGHT, F.WIDTH, 3)
        assert _line(screen) == pytest.approx(F.WIDTH - F.EDGE, abs=1), "at the last sweep the line is at the end"
        said = [text.get_text() for text in screen.figure.texts if text.get_window_extent().y1 <= _curves(screen).y0]
        assert F.last_said(sweeps[-1], False) in said and len(said) == len(set(said))
    assert F.quarters(2.0, math.log10(101)) == [(0.25, "100")]


def test_a_cut_from_one_wiring_to_the_next_shows_one_line_and_one_sweep():
    head, course = _head(), _course(0, 10) + _course(5000, 90_000, kept=0.0)
    pictures = list(F.frames(head, [{"edges": RING}, {"edges": RING}, {"edges": CHORDS}, {"edges": CHORDS}], course))
    curves, screen = F.HEIGHT - F.STRIP, F.Screen(head, course)
    for step in range(F.FADE):
        share = (step + 1) / (F.FADE + 1)
        faded = pictures[2 * F.STEPS - F.FADE + step]
        alone = _drawn(screen, course[1], F.between(10, 5000, share))
        assert np.array_equal(faded[curves:], alone[curves:]), "one line and one sweep, on their way from the one stage to the next"
        first, second = pictures[F.STEPS], pictures[2 * F.STEPS]
        assert np.array_equal(faded[:curves], ((1 - share) * first[:curves] + share * second[:curves]).astype(np.uint8)), "the graph fades as before"
    assert not np.array_equal(first[curves:], second[curves:])


def test_the_build_that_drew_it_stands_tiny_in_the_top_right_corner():
    assert _head()["build"] == BUILD_NUMBER
    screen = F.Screen(_head(), _course(0, 100))
    [build] = [text for text in screen.figure.texts if text.get_text() == f"B{BUILD_NUMBER}"]
    box = build.get_window_extent()
    assert F.WIDTH - F.EDGE - 60 < box.x0 and box.x1 <= F.WIDTH and F.HEIGHT - F.EDGE < box.y1 <= F.HEIGHT
    assert build.get_fontsize() < min(text.get_fontsize() for text in screen.figure.texts if text is not build)
    head = _head()
    head.pop("build")
    assert not [text for text in F.Screen(head, _course(0, 100)).figure.texts if text.get_text().startswith("B")]


def test_a_film_half_made_by_the_drawing_before_is_begun_anew(tmp_path, monkeypatch):
    kept, targets = tmp_path / "half.npz", F.marks(300, 12)
    chain = F.Chain(LAW, 32, 3, F.EMPTY, None)
    run = [chain.to(sweeps) for sweeps in targets[:4]]
    with monkeypatch.context() as before:
        before.setattr(F, "CONTRACT", "gsd-film-8")
        F.keep(kept, chain, run, "a")
    fresh = F.Chain(LAW, 32, 3, F.EMPTY, None)
    assert F.taken_up(kept, fresh, targets, "a") == [] and fresh.at == 0
    F.keep(kept, chain, run, "a")
    assert len(F.taken_up(kept, fresh, targets, "a")) == 4 and fresh.at == targets[3]
