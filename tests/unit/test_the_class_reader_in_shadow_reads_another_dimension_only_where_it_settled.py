from __future__ import annotations

import math

import pytest

from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.research import class_shadow as S


def _side(d_v: float, reach: float, d: float | None = None) -> dict:
    d = d_v if d is None else d
    return {"d_s": {"mean": d, "se": 0.01}, "d_V": {"mean": d_v, "se": 0.01}, "d_B": {"mean": d, "se": 0.01},
            "d_w": {"mean": 2.0, "se": 0.01}, "reach": {"mean": reach, "se": 0.01}}


def test_a_start_settles_where_its_d_v_holds_and_its_reach_grows_as_its_d_says():
    grown = 20.0 * math.exp(math.log(4) / 3.0)
    assert S.tested(_side(2.95, 20.0), _side(3.0, grown))["holds"] is True
    rising = S.tested(_side(2.4, 20.0), _side(3.0, grown))
    assert (rising["holds"], rising["why"]) == (False, S.NOT_SETTLED)
    flat = S.tested(_side(2.95, 20.0), _side(3.0, 20.5))
    assert (flat["holds"], flat["why"]) == (False, S.REACH_APART), "a reach that does not grow is no space of d 3"
    both = S.tested(_side(2.4, 20.0), _side(3.0, 20.5))
    assert both["why"] == S.BOTH
    assert S.tested(None, _side(3.0, grown))["why"] == S.UNREAD_BELOW


def test_every_lattice_the_table_reads_settles_by_the_band():
    from tests.support.calibration_table import skip_if_references_owed
    skip_if_references_owed()
    refs = C.references()
    for name in ("square", "triangular", "cubic", "bcc", "fcc", "tesseract"):
        found = refs.get(name) or {}
        assert abs(found[4096]["d_V"] - found[1024]["d_V"]) <= S.SETTLED_WITHIN, name


def test_the_shadow_turns_an_unsettled_start_and_says_it_in_the_class():
    found = {"starts": {"empty": {"state": C.IS_EMPTY}, "given": {"state": C.IS_EMPTY},
                        "square": {"state": C.IS_ANOTHER}, "fcc": {"state": C.IS_KEPT, "did": C.UNTOUCHED}}}
    by_n = {1024: {"per_start": {"square": {"d_V": [2.0, 0.01], "reach": [10.0, 0.1], "d_s": [2.0, 0.01]}}},
            4096: {"per_start": {"square": {"d_V": [2.6, 0.01], "reach": [20.0, 0.1], "d_s": [2.6, 0.01]}}}}
    shadow, tests = S.shadowed(found, by_n)
    assert shadow["starts"]["square"]["state"] == S.UNSETTLED and tests["square"]["why"] == S.NOT_SETTLED
    assert found["starts"]["square"]["state"] == C.IS_ANOTHER, "the reading as read is not touched"
    assert S.class_said(found).startswith("changes square")
    assert S.class_said(shadow).endswith("unsettled on square") and not S.class_said(shadow).startswith("changes")


@pytest.mark.parametrize("start, where", [("square", "more_given"), ("empty", None)])
def test_a_start_s_side_is_found_where_the_readings_keep_it(start, where):
    sides = {"empty": {"d_V": 1}, "more_given": {"square": {"d_V": 2}}}
    assert S.side_of(sides, start) == (sides["more_given"]["square"] if where else sides["empty"])
    assert S.side_of(sides, "fcc") is None
