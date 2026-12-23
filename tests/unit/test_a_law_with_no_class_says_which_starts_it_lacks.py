from __future__ import annotations

from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.operations import dex_level, law_place

REST = {"d_s": {"mean": 2.0}}
LOST = {"refused_rung": {"refused": "2 of 3 seeds not at rest", "seeds": 3}}
EIGHT = tuple(C.ORDER)


def _rung(n: int, sides: dict) -> dict:
    return {"n": n, **{name: side for name, side in sides.items() if name in ("empty", "given")},
            "more_given": {name: side for name, side in sides.items() if name not in ("empty", "given")}}


def test_each_start_without_a_reading_at_4096_is_named_with_the_size_it_was_lost_at():
    lost = ("given", "square", "cubic", "tesseract")
    first = _rung(64, {name: LOST if name in lost else REST for name in EIGHT})
    last = _rung(4096, {name: REST for name in EIGHT if name not in lost})
    found = law_place.lacks_of({"rungs": [last, first]})
    assert found["said"] == "random, square, cubic and tesseract not at rest at N=64"
    assert [row["start"] for row in found["starts"]] == [name for name in EIGHT if name in lost]


def test_a_start_read_only_lower_down_and_one_never_run_are_told_apart():
    found = law_place.lacks_of({"rungs": [_rung(1024, {name: REST for name in EIGHT if name != "fcc"}),
                                          _rung(4096, {name: REST for name in EIGHT if name not in ("fcc", "bcc")})]})
    assert found["said"] == "bcc read only to N=1,024; fcc not run"
    assert law_place.lacks_of({"rungs": [_rung(4096, dict.fromkeys(EIGHT, REST))]}) is None


def test_a_start_lost_at_4096_and_read_at_16384_lacks_nothing():
    rungs = [_rung(4096, dict(dict.fromkeys(EIGHT, REST), cubic=LOST)), _rung(16384, dict.fromkeys(EIGHT, REST))]
    assert law_place.lacks_of({"rungs": rungs}) is None
    assert law_place.lacks_of({"rungs": rungs[:1]})["said"] == "cubic not at rest at N=4,096"


def test_the_next_size_says_it_waits_only_above_the_level_the_dex_is_checked_to():
    class Repo:
        def get_flag(self, name, default=""):
            return '{"contract":"gsd-dex-level-1","campaign":"3","n":4096}' if name == dex_level.FLAG else default

    assert "waits for a press on the Dex page" in dex_level.waits_said(Repo(), "3", [{"next_n": 256}, {"next_n": 16384}])
    assert dex_level.waits_said(Repo(), "3", [{"next_n": 4096}]) is None and dex_level.waits_said(Repo(), "3", []) is None
    assert dex_level.waits_said(Repo(), "1", [{"next_n": 16384}]) is None, "a campaign that is not the dex's waits for no press"
