from __future__ import annotations

from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.observability import schemes as S
from tools import schemes_compared as T


def _side(degree, giant, probes=None, moved=0.35, kappa=0.0):
    d_s, d_v, d_b = probes or (None, None, None)
    return {"mean_degree": {"mean": degree, "se": 0.01}, "giant_fraction": {"mean": giant}, "kappa": {"mean": kappa},
            "d_s": {"mean": d_s}, "d_V": {"mean": d_v}, "d_B": {"mean": d_b}, "d_w": {"mean": None},
            "reach": {"mean": None}, "triangles_per_node": {"mean": 0.0},
            "moved": {"median": moved, "values": [moved] * 3, "seeds": 3, "of": 3}, "ended_at_cap": {"seeds": 0, "of": 3}}


def _law(code, square_4096, square_16384):
    rungs = [{"n": 1024, "empty": _side(0.0, 0.0, moved=0.0), "more_given": {"square": _side(4.4, 0.99, (2.0, 2.2, 2.0))}},
             {"n": 4096, "empty": _side(0.0, 0.0, moved=0.0), "more_given": {"square": square_4096}},
             {"n": 16384, "empty": _side(0.0, 0.0, moved=0.0), "more_given": {"square": square_16384}}]
    return {"code": code, "spec": None, "chains": {"rungs": rungs}, "seconds": {}}


def _found():
    centre = _law("S182-C8-G727", _side(4.506, 0.992, (2.013, 2.265, 2.008)), _side(4.192, 1.0, (1.968, 2.105, 2.138), 0.08))
    inside = _law("S182-C10-G1", _side(4.383, 0.99, (2.016, 2.242, 2.065)), _side(4.189, 1.0, (1.996, 2.099, 2.130), 0.08))
    outside = _law("S182-C10-G2", _side(2.1, 0.30), _side(2.0, 0.25))
    points = {"centre": centre, "inside": inside, "outside": outside}
    search = {"contract": "gsd-zone-search-5", "lines": {"term 1 c0 +": {"param": "term 1 c0", "lo": 0.1, "hi": 0.2}},
              "edges": {"term 1 c0 +": {"param": "term 1 c0", "lo_law": "inside", "hi_law": "outside", "held": False,
                                        "curves": False}}}
    steps = [{"line": "term 1 c0 +", "param": "term 1 c0", "at": 0.1, "law": "inside", "verdict": S.OTHER, "curves": True,
              "light": None},
             {"line": "term 1 c0 +", "param": "term 1 c0", "at": 0.2, "law": "outside", "verdict": S.OTHER, "curves": False,
              "light": None},
             {"line": "term 1 c0 +", "param": "term 1 c0", "at": 0.4, "law": "never", "verdict": None, "curves": None,
              "light": None}]
    twice = {"8": {"centre": centre}, "10": {"centre": _law("S182-C8-G727", _side(4.506, 0.992, (2.013, 2.24, 2.008)),
                                                           _side(4.192, 1.0, (1.968, 2.105, 2.138), 0.08))}}
    return {"study": "182", "focus": {}, "loaded": twice, "dex": {"centre": centre, "inside": inside},
            "dex_campaign": "8", "points": points, "recorded": {"centre": 27, "inside": 1},
            "searches": [{"label": "S182-C8-G727", "law": "centre", "of": "8", "stage": "mapped", "search": search,
                          "steps": steps}], "refs": C.references()}


def test_a_recorded_step_is_judged_again_by_every_scheme_s_judge():
    found, readings = _found(), T.Readings(C.references())
    centre = readings.of("913", found["points"]["centre"], 4096)["conditions"]["starts"]["square"]
    inside = readings.of("913", found["points"]["inside"], 4096)["conditions"]["starts"]["square"]
    assert (centre["state"], inside["state"]) == ("another", "kept"), (
        "study 182's first zone: d_V 2.265 and 2.242 either side of a quarter above the untouched square's 1.999")
    old = T.steps_reading("913", found, readings)
    assert (old["judged"], old["alike"], old["other"], old["as_recorded"]) == (2, 0, 2, 2), "913's: both steps other"
    new = T.steps_reading("915", found, readings)
    assert (new["alike"], new["other"], new["as_recorded"]) == (1, 1, 1), "915's: the nearer step alike, in word only"
    curves = T.steps_reading("curves", found, readings)
    assert (curves["alike"], curves["other"]) == (1, 1), "the curves' verdict is the one the search kept beside the step"
    assert T.recorded_curves({"contract": "gsd-zone-search-4"}, {"verdict": S.ALIKE}) is True, (
        "before 913 a step's verdict was the curves' own")
    assert T.recorded_curves({"contract": "gsd-zone-search-5"}, {"verdict": S.ALIKE}) is None
    assert T.verdict_of("curves", readings, None, None, 4096, None) is None


def test_an_edge_is_an_edge_by_a_scheme_only_where_its_inside_is_alike_and_it_is_read_again_deeper():
    found, readings = _found(), T.Readings(C.references())
    old = T.edges_reading("913", found, readings)
    assert (old["recorded"], old["an_edge_at_4096"], old["read_at_16384"], old["share"]) == (1, 0, 0, None), (
        "by 913's the inside already differs from the centre: where it found its edge is not this one")
    new = T.edges_reading("915", found, readings)
    assert (new["an_edge_at_4096"], new["read_at_16384"], new["held"], new["share"]) == (1, 1, 1, 1.0), (
        "by 915's the inside is alike and the outside in pieces, at 4,096 and again at 16,384: it holds")
    curves = T.edges_reading("curves", found, readings)
    assert (curves["an_edge_at_4096"], curves["held"]) == (1, 0), "the curves found it and it did not hold by them"


def test_a_law_read_twice_is_classed_the_same_where_its_numbers_are_inside_their_margins():
    found = _found()
    found["loaded"]["10"]["centre"]["chains"]["rungs"][1]["more_given"]["square"] = _side(4.5, 0.99, (2.013, 2.24, 2.008))
    readings = T.Readings(C.references())
    old = T.second_reading("913", found, readings)
    assert (old["laws_read_twice"], old["same_class"]) == (1, 0), "d_V 2.265 then 2.24: 913's classes it twice"
    assert old["moved"][0][0] == "S182-C8-G727"
    new = T.second_reading("915", found, readings)
    assert (new["same_class"], new["share"], new["same_state"], new["starts"]) == (1, 1.0, 2, 2), (
        "915's steadier keeps the word recorded first")


def test_the_whole_comparison_is_one_table_a_scheme_and_says_which_pass_their_bars(monkeypatch, tmp_path):
    monkeypatch.setattr(T, "gathered", lambda root: _found())
    found = T.compared(tmp_path, ["913", "915"])
    assert found["contract"] == "gsd-schemes-compared-1" and list(found["by_scheme"]) == ["913", "915"]
    assert found["bars"] == {"edges_held_at_least": 0.7, "same_class_at_least": 0.95}
    assert found["by_scheme"]["915"]["passes"] == {"edges": True, "class": True}
    assert found["by_scheme"]["913"]["passes"]["edges"] is None, "no edge of its own read deeper: not judged"
    row = found["by_scheme"]["915"]
    assert row["parts"]["judge"] == "margin" and row["classes"]["laws"] == 2 and row["scores"]["laws"] == 2
    assert set(row["forecast"]["by_target"]["the dex, to 4,096"]) == {"persist", "trend"}, "every forecaster, side by side"
    assert row["settled_from"] and row["shapes"]["by_size"]["4096"] == {"flat": 2, "no edges": 2}
    assert found["by_scheme"]["913"]["shapes"] is None, "913's has no word for a shape"
    said = T.render(found)
    for wanted in ("# Study 182 under every scheme (gsd-schemes-1), 1 searches replayed, no run",
                   "| 915 | margin | 1 / 1 | 1 of 2 | 1 of 1 | 1 of 1 (100%) |", "| 913 | conditions | 0 / 2 | 2 of 2 | 0 of 1 | 0 of 0 |",
                   "told by the persist forecaster, the dex, to 4,096", "the second score (of 26) by role"):
        assert wanted in said, (wanted, said[:1500])
    assert T.main(["--list"]) == 0
