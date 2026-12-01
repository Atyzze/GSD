from __future__ import annotations

import pytest

from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.observability import schemes as S

NAMES = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")


def _found(numbers: dict | None = None, **states) -> dict:
    starts = {}
    for name in NAMES:
        state = states.get(name, "dark")
        starts[name] = {"state": state, "did": "untouched" if state == "kept" else "thinned",
                        "reads": {"kept": "its own", "another": "another", "a line": "a line"}.get(state, "nothing"),
                        "d": None, "degree": None, "moved": None, "flags": []}
    return {"contract": C.CONTRACT, "n": 4096, "starts": starts, "numbers": numbers or {}}


def _reading(found: dict, scheme: str | None = None) -> dict:
    return dict(S.reading_of(found), **({"scheme": scheme} if scheme else {}))


def test_every_part_is_reached_by_its_kind_and_name_and_says_what_it_does():
    found = S.catalogue()
    assert found["contract"] == "gsd-schemes-1" and found["default"] == "913"
    assert tuple(found["kinds"]) == S.KINDS == ("reader", "steadier", "shaper", "classer", "judge", "zoner", "scorer",
                                                 "forecaster")
    assert set(found["parts"]["judge"]) == {"curves", "conditions", "margin"}, "the judges there have been, and one new"
    assert set(found["parts"]["reader"]) == {"quarter", "half"}, "both rules for the thinned tesseract"
    assert set(found["parts"]["scorer"]) == {"frozen", "makes"} and set(found["parts"]["forecaster"]) == {"persist", "trend"}
    for kind in S.KINDS:
        for name, said in found["parts"][kind].items():
            assert callable(S.of(kind, name)) and len(said) > 20, (kind, name)
    assert set(found["schemes"]) == {"913", "915", "916", "curves", "half", "coarse"}
    held = S.scheme("915")
    assert (held["judge"], held["steadier"], held["scorer"], held["forecaster"]) == ("margin", "margin", "makes", "persist")
    assert S.scheme(None)["name"] == "913" and S.scheme("913")["judge"] == "conditions"
    with pytest.raises(ValueError, match="no scheme named 'x': there is 913, 915"):
        S.scheme("x")
    with pytest.raises(ValueError, match="no judge named 'x': there is conditions, curves, margin"):
        S.of("judge", "x")
    with pytest.raises(ValueError, match="registered twice"):
        S.part("judge", "margin", "again")(lambda a, b: None)
    with pytest.raises(ValueError, match="a part is one of"):
        S.part("oracle", "x", "y")


def test_the_scheme_in_force_is_the_plan_s_and_a_state_that_names_none_is_read_by_913_s():
    assert S.in_force(None) == S.in_force({"plan": {"search": {}}}) == "913"
    assert S.in_force({"plan": {"search": {"scheme": "915"}}}) == "915"
    with pytest.raises(ValueError):
        S.in_force({"plan": {"search": {"scheme": "999"}}})

    class Repo:
        def __init__(self):
            self.flags, self.writes = {}, 0

        def get_flag(self, key, default=""):
            return self.flags.get(key, default)

        def set_flag(self, key, value):
            self.flags[key] = value
            self.writes += 1

    repo = Repo()
    assert S.here(repo) == "913", "a folder that never named one"
    assert S.keep(repo, {"plan": {"search": {"scheme": "915"}}}) == "915" and S.here(repo) == "915"
    assert S.keep(repo, {"plan": {"search": {"scheme": "915"}}}) == "915" and repo.writes == 1, "written once"
    assert S.here(object()) == "913", "a reader with no flags reads by 913's"
    from graph_scale_dynamics.operations import focus
    assert focus.plan()["search"]["scheme"] == "915", "a study started on this build is judged by 915's"


def test_the_margin_judge_tells_a_threshold_a_law_sits_on_from_an_edge():
    centre = _found({"square": {"mean_degree": [4.506, 0.02], "giant_fraction": [0.992, None], "d_s": [2.013, None],
                                "d_V": [2.265, None]},
                     "given": {"mean_degree": [0.050, 0.004], "giant_fraction": [0.002, None]},
                     "tesseract": {"mean_degree": [2.638, 0.05], "giant_fraction": [0.01, None]}},
                    square="another", given="empty", bcc="kept")
    wobble = _found({"square": {"mean_degree": [4.383, 0.02], "giant_fraction": [0.99, None], "d_s": [2.016, None],
                                "d_V": [2.242, None]},
                     "given": {"mean_degree": [0.052, 0.004], "giant_fraction": [0.002, None]},
                     "tesseract": {"mean_degree": [2.667, 0.05], "giant_fraction": [0.01, None], "d_s": [0.85, None]}},
                    square="kept", given="dark", tesseract="a line", bcc="kept")
    assert S.judged("913", _reading(centre), _reading(wobble))[0] == S.OTHER, "913: three starts change their word"
    verdict, why = S.judged("915", _reading(centre), _reading(wobble))
    assert verdict == S.ALIKE and "in word only, their numbers inside their margins" in why, (
        "study 182's first zone: d_V 2.265 against 2.242 either side of the quarter, a mean degree of 0.050 against "
        "0.052 either side of the empty line, a tesseract in pieces read as a line on one: no edge")
    assert "square another to kept" in why and "random empty to dark" in why and "tesseract dark to a line" in why
    edge = _found({"square": {"mean_degree": [2.1, 0.02], "giant_fraction": [0.31, None]},
                   "given": {"mean_degree": [0.052, 0.004], "giant_fraction": [0.002, None]}},
                  square="dark", given="dark", bcc="kept")
    verdict, why = S.judged("915", _reading(centre), _reading(edge))
    assert verdict == S.OTHER and why.startswith("square another to dark (mean_degree 4.506 against 2.1, margin 0.4506)")
    assert "random" not in why, "the start whose word alone differs is not what makes the edge"
    same = S.judged("915", _reading(centre), _reading(centre))
    assert same == (S.ALIKE, "all 8 starts in the centre's state")
    bare = _found(square="kept", bcc="kept")
    assert S.judged("915", _reading(centre), _reading(bare))[0] == S.OTHER, "no numbers read: 913's judge decides"
    assert S.needs_numbers("915") and not S.needs_numbers("913")


def test_a_margin_is_three_standard_errors_or_its_floor_whichever_is_wider():
    assert S.margin_of("mean_degree", [4.0, None], [4.2, None], 4096) == pytest.approx(0.42), "a tenth of the degree"
    assert S.margin_of("mean_degree", [0.05, None], [0.052, None], 4096) == 0.05, "never under 0.05"
    assert S.margin_of("mean_degree", [4.0, 0.2], [4.2, 0.2], 4096) == pytest.approx(3 * (0.08 ** 0.5)), "the seeds' spread"
    assert S.margin_of("giant_fraction", [0.2, None], [0.9, None], 4096) == 0.10
    assert S.margin_of("d_s", [2.0, None], [2.1, None], 4096) == pytest.approx(2.1 * S._tolerance("d_s", 4096))
    assert S.margin_of("d_s", [0.5, None], [0.6, None], 4096) == 0.10, "a probe's floor"
    found = S.apart({"mean_degree": [4.0, None], "d_s": [2.0, None], "kappa": [0.9, None]},
                    {"mean_degree": [4.3, None], "d_s": [3.0, None], "kappa": [0.0, None]}, 4096)
    assert [row["what"] for row in found] == ["d_s"], "the degree inside its tenth; the curvature is a word, not a margin"
    assert S.apart({"d_s": [2.0, None]}, {"d_V": [3.0, None]}, 4096) == [], "nothing both read: nothing apart"


def test_a_law_read_again_keeps_its_recorded_word_where_its_numbers_are_inside_their_margins():
    before = _found({"bcc": {"mean_degree": [7.9, None], "giant_fraction": [1.0, None], "d_s": [3.05, None]},
                     "cubic": {"mean_degree": [5.1, None], "giant_fraction": [1.0, None], "d_s": [3.0, None]}},
                    bcc="kept", cubic="kept")
    again = _found({"bcc": {"mean_degree": [7.9, None], "giant_fraction": [1.0, None], "d_s": [3.12, None]},
                    "cubic": {"mean_degree": [3.1, None], "giant_fraction": [0.4, None]}},
                   bcc="another", cubic="dark")
    steady = S.steadied("915", again, before)
    assert steady["starts"]["bcc"]["state"] == "kept" and steady["steadied"] == ["bcc"], (
        "d_s 3.05 against 3.12: the recorded word stands")
    assert steady["starts"]["cubic"]["state"] == "dark", "a start whose numbers moved is read as it now is"
    assert again["starts"]["bcc"]["state"] == "another", "the new reading itself is not written on"
    assert S.class_of("915", steady) != S.class_of("915", again)
    assert S.steadied("913", again, before) is again, "913's classes a law from its new reading alone"
    assert S.steadied("915", again, None) is again and S.steadied("915", again, _found(bcc="kept")) is again


def test_the_curvature_is_a_word_and_the_one_reading_there_is_at_the_smallest_sizes():
    word = S.of("shaper", "curvature")
    assert word({"kappa": [0.97, None], "mean_degree": [20.9, None]}) == S.CLUMPS
    assert word({"kappa": [0.333, None], "mean_degree": [6.0, None]}) == S.TRIANGLED
    assert word({"kappa": [0.0, None], "mean_degree": [8.0, None]}) == S.FLAT
    assert word({"kappa": [-0.3, None], "mean_degree": [3.0, None]}) == S.BRANCHING
    assert word({"kappa": [-1.43, None], "mean_degree": [7.0, None]}) == S.WEB
    assert word({"kappa": [0.9, None], "mean_degree": [0.0, None]}) is None and word({}) is None, "no edges: no word"
    assert S.shapes("913", {"starts": {"square": {"kappa": [0.0, None]}}}) == {"square": None}
    assert S.shapes("915", {"starts": {"square": {"kappa": [0.0, None]}, "empty": {}}}) == {"square": "flat", "empty": None}
    assert set(S.SHAPE_WORDS) == set(S.SHAPES)


def test_the_second_score_counts_what_a_law_makes_or_changes_and_a_keeper_scores_nothing():
    makes = S.of("scorer", "makes")
    keeper = dict(_found(bcc="kept", tesseract="kept"), below={"n": 1024, "states": {"bcc": "kept"}})
    assert makes({"conditions": keeper}) == {"score": 0, "of": 26.0, "parts": {}, "late": []}
    grown = dict(_found(empty="another", given="another", square="another", cubic="a line", bcc="kept"),
                 below={"n": 1024, "states": {"empty": "another", "given": "dark", "square": "another", "cubic": "a line"}})
    found = makes({"conditions": grown})
    assert found["parts"] == {"empty": 6.0, "given": 3.0, "square": 2.0, "cubic": 0.5, "late": 1.0}, (
        "six for a dimension from empty that held from the size below, half of it from random where the size below "
        "read otherwise, and one for that start: it shows late")
    assert found["score"] == 12.5 and found["late"] == ["given"]
    grown["starts"]["empty"]["flags"] = [C.APART]
    assert makes({"conditions": grown})["parts"]["empty"] == 3.0, "d_s and d_V apart: half"
    unread = dict(_found(square="another"), below=None)
    assert makes({"conditions": unread})["parts"] == {"square": 1.0}, "no size below read: not lasting, and not late"
    assert makes({})["score"] is None
    both = S.both_scores({"recorded": 27, "conditions": keeper})
    assert both["frozen"]["score"] == 27.0 and both["makes"]["score"] == 0, "a keeper recorded at 27 makes nothing"
    assert S.MAKES_OF == 26.0


def _by_n(states: dict[int, str], numbers: dict[int, dict] | None = None) -> dict[int, dict]:
    return {n: {"conditions": {"square": {"state": state, "did": "thinned", "moved": 1.0}},
                "numbers": {"square": (numbers or {}).get(n, {})}} for n, state in states.items()}


def test_a_start_is_told_from_the_smallest_size_from_which_every_forecast_was_right():
    by_n = _by_n({64: "dark", 256: "dark", 1024: "another", 4096: "another", 16384: "another"})
    assert S.forecast("915", {n: by_n[n] for n in (64, 256, 1024)}, "square", 4096) == "another"
    assert S.told_from("915", by_n, "square", 16384) == 1024, "told from 1,024 on, not from 256"
    assert S.told_from("915", by_n, "square", 4096) == 1024
    assert S.late_starts("915", by_n, 16384) == [] and S.late_starts("915", {n: by_n[n] for n in (64, 256, 1024)}, 1024) == [
        "square"], "at 1,024 the size below read dark: it showed late there"
    flips = _by_n({1024: "kept", 4096: "another"})
    assert S.told_from("915", flips, "square", 4096) is None and S.late_starts("915", flips, 4096) == ["square"]
    assert S.told_from("915", by_n, "cubic", 4096) is None, "a start never read is never told"
    falling = _by_n({1024: "kept", 4096: "kept"}, {1024: {"mean_degree": [4.0, None], "giant_fraction": [1.0, None]},
                                                   4096: {"mean_degree": [2.0, None], "giant_fraction": [0.6, None]}})
    carried = S._extended(falling, "square", 16384)
    assert carried["mean_degree"]["mean"] == 0.0 and carried["giant_fraction"]["mean"] == pytest.approx(0.2), (
        "each number carried on along its line in log N, a degree never below nothing")
    assert S.forecast("915", falling, "square", 16384) == "kept", "persist: the state stays"
    assert S.forecast("915", falling, "square", 16384, by="trend") in C.STATES


def test_a_reading_is_enriched_with_its_numbers_its_shapes_and_the_states_below():
    def side(degree, kappa, d_s=None, moved=0.0):
        return {"mean_degree": {"mean": degree, "se": 0.01}, "giant_fraction": {"mean": 1.0}, "kappa": {"mean": kappa},
                **({"d_s": {"mean": d_s}, "d_V": {"mean": d_s}, "d_B": {"mean": d_s}} if d_s else {}),
                "moved": {"median": moved, "values": [moved] * 3, "seeds": 3, "of": 3},
                "ended_at_cap": {"seeds": 0, "of": 3}}
    chains = {"rungs": [{"n": 1024, "empty": side(0.0, None), "more_given": {"bcc": side(8.0, 0.0, 3.05)}},
                        {"n": 4096, "empty": side(0.0, None), "more_given": {"bcc": side(8.0, 0.0, 3.01)}}]}
    found = S.enriched("915", chains, 4096)
    assert found["starts"]["bcc"]["state"] == "kept" and found["scheme"] == "915"
    assert found["numbers"]["bcc"]["mean_degree"] == [8.0, 0.01] and found["numbers"]["bcc"]["d_s"] == [3.01, None]
    assert found["shapes"] == {"empty": None, "bcc": "flat"} and found["below"] == {"n": 1024, "states": {
        "empty": "empty", "bcc": "kept"}}
    assert S.reading_of(found)["numbers"] == {"n": 4096, "starts": found["numbers"]}
    assert S.enriched("913", chains, 4096)["shapes"] == {"empty": None, "bcc": None}, "913's has no word for a shape"
    assert S.enriched("915", chains, 16384) is None and S.enriched("915", chains, 1024)["below"] is None
    assert S.conditions("half", chains, 4096)["starts"]["bcc"]["state"] == "kept"
    assert C.rule(S.of("reader", "half")())["own_within"] == 0.5 and C.rule()["own_within"] == 0.25


def test_a_class_and_a_zone_follow_the_scheme_s_classer_and_zoner():
    laws = {"a": _found(square="another", bcc="kept"), "b": _found(cubic="another", bcc="kept"), "c": _found(bcc="kept")}
    families = {"a": "one", "b": "two", "c": "one"}
    fine = S.zoned("915", laws, families)
    coarse = S.zoned("coarse", laws, families)
    assert (len(fine["classes"]), fine["offered"]) == (3, 2) and (len(coarse["classes"]), coarse["offered"]) == (2, 1), (
        "by lattice: two classes of changers, each a zone; by role over every term set: one")
    assert S.class_of("coarse", laws["a"]) == ["changes"] and S.class_name(["changes"]) == C.ROLE_WORDS["changes"]
    assert S.class_name(S.class_of("915", laws["a"])) == "changes square, keeps bcc"
    assert {zone["name"] for zone in coarse["zones"]} == {C.ROLE_WORDS["changes"], C.ROLE_WORDS["keeps"]}
