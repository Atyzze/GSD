from __future__ import annotations

import json

import numpy as np
import pytest

from graph_scale_dynamics.research import film as F

LAW = "334ee9a54f99bd5f360c3da8dd0103cad67305aa066ddac825afe868c98ecdca"
SPEC = {"dsl_version": 1, "init": "empty",
        "dynamics": {"beta": 5.11008, "kind": "equilibrium", "locality": 0.813754, "sweeps": 30, "zero_temperature": True,
                     "move_mix": {"add": 0.016128, "delete": 0.016128, "swap": 0.967744}},
        "terms": [{"coeff": {"c0": 4.67761, "scale": "one"}, "op": "degree_anchor_abs", "params": {"k": 25}},
                  {"coeff": {"c0": 0.353496, "scale": "one"}, "op": "degree_cube_sum", "params": {}}]}


def _spec():
    from graph_scale_dynamics.dsl import dsl
    return dsl.normalize(json.loads(json.dumps(SPEC)))


def _ran(n, seed, sweeps, **starts):
    from graph_scale_dynamics.engine import engine as E
    out = E.run_simulation(_spec(), n, seed, target_sweeps=sweeps, **starts, **F.work_of(n))
    return {c["start"]: np.array(c["edge_list"], dtype=np.int64).reshape(-1, 2) for c in out["sampling_checkpoint"]["chains"]}


def _record(edges, n, moves, label="empty"):
    end = F.end_of(edges, n)
    return {"moves": moves, "final_edges": end["edges"], "max_degree": end["max_degree"], "init": label,
            "census": {"components": {"size_histogram": dict(end["sizes"])}}}


def test_the_stages_are_spaced_evenly_in_the_logarithm_and_end_at_the_record_s_sweeps():
    found = F.marks(7680)
    assert found[0] == 1 and found[-1] == 7680 and found == sorted(set(found)) and len(found) == 165
    assert F.marks(7, 220) == [1, 2, 3, 4, 5, 6, 7]
    with pytest.raises(ValueError):
        F.marks(0)
    assert F.family_of("family_periodic_square_lattice") == "periodic_square_lattice" and F.family_of("square") == "square"


def test_the_share_of_edges_kept_counts_the_new_stage_s_edges_found_in_the_last():
    before = np.array([[0, 1], [1, 2], [2, 3], [3, 4]])
    after = np.array([[0, 1], [1, 2], [5, 6], [6, 7]])
    assert F.kept_share(before, after, 8) == 0.5
    assert F.kept_share(before, np.zeros((0, 2), dtype=np.int64), 8) == 1.0


def test_a_chain_run_again_from_each_kind_of_start_ends_as_the_fleet_s_own_run_of_it_ends(tmp_path):
    from graph_scale_dynamics.scaleflow.one_shot import given_start_of_the_chunk, starts_of_the_chunk
    n, seed, sweeps = 64, 3, 90
    random_label, square_label = "family_random_mean_degree_4.5", "family_periodic_square_lattice"
    fleet = _ran(n, seed, sweeps, given_start=given_start_of_the_chunk({"family": "random_mean_degree_4.5"}, None, n, seed),
                 more_given=starts_of_the_chunk([{"name": "square", "family": "periodic_square_lattice"}], None, n, seed))
    for start, label in (("empty", None), ("given", random_label), ("square", square_label)):
        stages = F.replay(F.Chain(_spec(), n, seed, start, label), sweeps, 12)
        assert stages[-1]["sweeps"] == sweeps and len(stages) == len(F.marks(sweeps, 12))
        assert sorted(map(tuple, stages[-1]["edges"].tolist())) == sorted(map(tuple, fleet[start].tolist())), start


def test_a_film_is_made_only_where_its_last_stage_is_its_record_s_end(tmp_path):
    n, seed, sweeps = 64, 5, 60
    ended = _ran(n, seed, sweeps)["empty"]
    record = _record(ended, n, sweeps * n)
    said = F.film(law=LAW, class_number=9, spec=SPEC, start="empty", n=n, seed=seed, record=record,
                  out=tmp_path / "film.mp4", stages=10)
    assert (tmp_path / "film.mp4").stat().st_size > 0 and said["end"]["edges"] == len(ended)
    kept = json.loads((tmp_path / "film.json").read_text(encoding="utf-8"))
    assert kept["contract"] == F.CONTRACT and kept["course"]["sweeps"][0] == 0 and kept["course"]["sweeps"][-1] == sweeps and kept["course"]["sweeps"] == sorted(kept["course"]["sweeps"]) and kept["name"] == "C9 334e~03cad673~cdca"
    cuts = sum(1 for share in kept["course"]["kept"][1:] if share < F.MORPH_KEPT)
    assert kept["frames"] >= 2 * (kept["stages"] - 1) + F.HOLD and 0 <= cuts <= kept["stages"] - 1 and kept["rests"] == F.RESTS
    with pytest.raises(ValueError, match="not its record's end"):
        F.film(law=LAW, class_number=9, spec=SPEC, start="empty", n=n, seed=seed,
               record=dict(record, final_edges=record["final_edges"] + 1), out=tmp_path / "wrong.mp4", stages=10)
    assert not (tmp_path / "wrong.mp4").exists(), "nothing is written for a film that is refused"
    with pytest.raises(ValueError, match="whole sweeps"):
        F.film(law=LAW, class_number=9, spec=SPEC, start="empty", n=n, seed=seed, record=dict(record, moves=sweeps * n + 1),
               out=tmp_path / "odd.mp4")
    with pytest.raises(ValueError, match="cap"):
        F.film(law=LAW, class_number=9, spec=SPEC, start="empty", n=n, seed=seed, record=dict(record, ended_at_cap=True),
               out=tmp_path / "cap.mp4")


def test_the_film_s_head_is_the_law_page_s_name_composition_and_rows_with_its_local_moves_always_said():
    from graph_scale_dynamics.operations import law_code
    from graph_scale_dynamics.research import degree_screen
    from graph_scale_dynamics.services.api.overview import law_label
    head = F.header(LAW, 9, _spec(), start="empty", n=1024, seed=15)
    assert head["name"] == law_code.name(LAW, 9) == "C9 334e~03cad673~cdca"
    assert head["label"] == law_label(_spec()) and head["lowest"] == pytest.approx(float(degree_screen.screen(_spec())["per_node"]))
    assert len(head["rows"]) == 3 and all(F.fitting(text, 9, F.WIDTH - F.EDGE - F.ROWS_FROM) > 8.5 for _, text in head["rows"]), "one line each, and still to be read"
    joined = " ".join(text for _, text in head["rows"])
    assert "zero: a move is taken only if it does not raise the energy (the beta drawn with the law, 5.11008, is not used)" in joined
    assert "81.4% of the moves are local" in joined and "add 1.6% \u00b7 delete 1.6% \u00b7 swap 96.8%" in joined
    assert [key for key, _ in head["rows"] if key] == ["temperature", "locality", "global moves"], "what the paper says of a law stays on its page"
    everywhere = _spec()
    everywhere["dynamics"].pop("locality")
    assert ("locality", "0: none of the moves are local, every one is global, between any two nodes") in F.dynamics_rows(everywhere), "babe's videos left the line out, and one could not tell"


@pytest.mark.parametrize("start, init, said", [
    ("empty", None, "0D, mean degree 0"), ("given", "family_random_mean_degree_11.443475", "no dimension, mean degree 11.44"),
    ("given", "family_random_mean_degree_0.000109", "no dimension, mean degree 0.000109"),
    ("square", "family_periodic_square_lattice", "2D, mean degree 4"), ("fcc", "family_periodic_face_centred_cubic_lattice", "3D, mean degree 12"),
    ("tesseract", "family_periodic_tesseract_quotient", "4D, mean degree 8"), ("given", "family_periodic_cubic_quotient", "3D, mean degree 6"),
    ("given", None, "")], ids=["empty", "random", "random, thin", "square", "fcc", "tesseract", "a lattice given by hand", "no family"])
def test_the_film_says_the_dimension_and_the_mean_degree_of_the_graph_it_starts_from(start, init, said):
    assert F.header(LAW, 9, _spec(), start=start, n=1024, seed=15, init=init)["start_said"] == said


def test_what_a_film_says_of_a_start_is_what_the_graph_built_holds():
    from graph_scale_dynamics.measurements import calibration, starts
    from graph_scale_dynamics.measurements.random_starts import drawn_family
    family = drawn_family(LAW, "random", 32.0)
    for start in starts.run():
        if start.name == "empty":
            continue
        name, built = ("given", family) if start.name == "random" else (start.name, start.family)
        edges = calibration.control_family_edges(built, 256, seed=3)
        said = float(F.start_said(name, f"family_{built}").rsplit(" ", 1)[1])
        assert 2 * len(edges) / 256 == pytest.approx(said, abs=1 / 128), f"{start.name} is said to start at {said}"


def _course(**more):
    return dict({"sweeps": 10, "mean_degree": 2.0, "h": 0.5, "junctions": 3, "accepted": 0.02, "largest": 0.9, "pieces": 4, "kept": 0.9,
                 "degrees": np.array([1, 2, 2, 1]), "place": np.array([[0.0, 0.0], [0.4, 0.0], [0.4, 0.4], [0.0, 0.4]])}, **more)


def _stage(sweeps, edges, proposed=100, accepted=10):
    pairs = np.array([[i, i + 1] for i in range(edges)], dtype=np.int64).reshape(-1, 2)
    return {"sweeps": sweeps, "edges": pairs, "energy": 0.0, "proposed": proposed, "accepted": accepted, "work": sweeps}


def test_the_words_at_the_end_stand_still_while_the_drawing_settles():
    head = dict(F.header(LAW, 200, _spec(), start="empty", n=4, seed=15), end_said="the end: no move taken for the last 1,234,567,890 sweeps")
    square = np.array([[0, 1], [1, 2], [2, 3]])
    last = 983_040
    stages = [{"edges": square}] * (F.RESTS + 3)
    course = [_course(sweeps=0), _course(sweeps=last / 3)] + [_course(sweeps=last)] * (F.RESTS + 1)
    shown, draw = [], F.Screen.draw

    def watched(screen, *given):
        picture = draw(screen, *given)
        shown.append((given[-1], screen.after.get_text()))
        return picture
    F.Screen.draw = watched
    try:
        made = sum(1 for _ in F.frames(head, stages, course))
    finally:
        F.Screen.draw = draw
    assert made == F.STEPS * (F.RESTS + 2) + F.HOLD and [text for _sweep, text in shown[2 * F.STEPS:]] == [head["end_said"]] * (F.STEPS * F.RESTS + 1)
    assert not any(text for _sweep, text in shown[:2 * F.STEPS]) and {sweep for sweep, _text in shown[2 * F.STEPS:]} == {last}


def test_how_a_run_ended_is_read_from_its_stages_and_else_from_its_record():
    ran = [_stage(sweeps, 900 - 5 * sweeps, 100 * sweeps, 10 * sweeps) for sweeps in F.marks(100, 40)]
    assert F.still_changing(ran) and not F.edges_changing([_stage(50, 400), _stage(100, 420)]), "twenty edges of four hundred is noise"
    assert F.ends_as(ran, None, 64, settled=False) == F.UNSETTLED and F.end_said(ran, F.UNSETTLED) == "the run ends here, still changing"
    assert F.ends_as(ran, None, 64, settled=True) == "settled", "the certificate looks closer than a film's stages do"
    empty = [_stage(sweeps, max(0, 200 - 2 * sweeps), 100 * sweeps, 10 * sweeps) for sweeps in F.marks(100, 40)]
    assert F.ends_as(empty, None, 64, settled=False) == "empty"
    rests = [_stage(sweeps, 400) for sweeps in F.marks(4000, 40)]
    assert F.ends_as(rests, None, 64, settled=False) == "quiet"


def test_the_share_of_moves_accepted_is_that_of_the_moves_since_the_stage_before():
    stages = [_stage(1, 20, 200, 100), _stage(2, 20, 400, 110), _stage(4, 20, 800, 110)]
    assert [round(one["accepted"], 4) for one in F.layouts(stages, 32)] == [0.5, 0.05, 0.0], "a graph that looks still says whether it is"
    assert [F.share_said(share) for share in (0.5, 0.0123, 0.000314, 0.00000271, 0.0)] == ["50.0%", "1.2%", "0.031%", "0.00027%", "none"]
    assert F.decades_of([{"accepted": 0.5}, {"accepted": 0.00031}, {"accepted": 0.0}]) == 4 and F.decades_of([{"accepted": 0.0}]) == 1


def test_a_frame_is_drawn_the_same_whatever_was_drawn_before_it_and_no_text_overlaps_or_leaves_the_picture():
    head = dict(F.header(LAW, 200, _spec(), start="given", n=256, seed=15, init="family_random_mean_degree_11.443475"), label="+1.23456 term " * 12)
    course = [_course(sweeps=1, mean_degree=14.0), _course(sweeps=60, mean_degree=7.0), _course(sweeps=200, mean_degree=1.0, accepted=0.0)]
    pairs = [(np.array([[0, 1], [1, 2], [2, 3]]), 0.55)]
    screen = F.Screen(head, course)
    first = screen.draw(course[0], course[0]["place"], pairs, 1)
    screen.draw(course[2], course[2]["place"] * 1.5, [(np.array([[0, 2]]), 0.3)], 200)
    assert np.array_equal(first, screen.draw(course[0], course[0]["place"], pairs, 1)) and first.shape == (F.HEIGHT, F.WIDTH, 3)
    last = screen.draw(course[2], course[2]["place"], pairs, 200)
    assert not np.array_equal(first, last)
    from matplotlib.transforms import Bbox
    renderer = screen.canvas.get_renderer()
    boxes = [(text.get_text(), text.get_window_extent(renderer)) for text in screen.figure.texts if text.get_text().strip()]
    assert "the start: no dimension, mean degree 11.44" in [said for said, _ in boxes]
    for said, box in boxes:
        assert box.x0 >= 0 and box.x1 <= F.WIDTH and box.y0 >= 0 and box.y1 <= F.HEIGHT, f"{said!r} leaves the picture: {box}"
    for at, (one, box) in enumerate(boxes):
        for other, beside in boxes[at + 1:]:
            shared = Bbox.intersection(box, beside)
            assert shared is None or shared.width * shared.height < 1, f"{one!r} overlaps {other!r}"
    curves = {line.get_color(): max(line.get_ydata()) for line in screen.figure.axes[1].get_lines() if len(line.get_xdata()) == len(course)}
    assert curves[F.DEGREE] == 1.0 and max(curves.values()) <= screen.figure.axes[1].get_ylim()[1], "the mean degree's own largest is the top"
