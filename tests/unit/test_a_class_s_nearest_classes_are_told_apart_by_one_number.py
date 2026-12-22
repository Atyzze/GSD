from __future__ import annotations

import json
import math

from graph_scale_dynamics.classes import nearest as N
from graph_scale_dynamics.classes import pages
from tests.support.class_dex import KEPT, LINE, dex, law


def _law(weight, *, beta=2.0, cold=False, locality=0.5):
    terms = [] if weight is None else [{"op": "triangle_count", "coeff": {"c0": weight}}]
    return {"terms": terms + [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 1.0}}],
            "dynamics": {"zero_temperature": cold, "beta": beta, "locality": locality, "move_mix": {"swap": 0.2}}}


def test_a_law_s_numbers_count_a_zero_temperature_as_infinitely_cold():
    assert N.numbers_of(_law(-1.0, cold=True)) == {"beta": math.inf, "locality": 0.5, "share of swaps": 0.2, "weight of triangle_count": -1.0,
                                                   "weight of degree_anchor": 1.0, "k of degree_anchor": 4.0}
    assert N.numbers_of(_law(None))["beta"] == 2.0 and "weight of triangle_count" not in N.numbers_of(_law(None))


def test_the_number_that_parts_two_classes_is_found_with_its_side_and_shares():
    mine, theirs = [_law(-0.5 - i) for i in range(6)], [_law(None) for _ in range(5)] + [_law(0.3)]
    assert N.told_by(mine, theirs) == {"what": "weight of triangle_count", "side": "under", "at": -0.25, "mine": 1.0, "theirs": 0.0, "told": True}
    assert N.told_by(theirs, mine)["side"] == "above", "the same number, said from the other side"
    cold = N.told_by([_law(1.0, cold=True)] * 5, [_law(1.0)] * 5)
    assert (cold["what"], cold["side"], cold["at"], cold["told"]) == ("beta", "above", 2.0, True)


def test_no_number_is_said_to_tell_them_where_none_does_or_too_few_laws_are_held():
    mixed = N.told_by([_law(weight) for weight in (1, 2, 3, 4, 5)], [_law(weight) for weight in (1, 2, 3, 4, 6)])
    assert mixed["told"] is False and mixed["mine"] - mixed["theirs"] < 0.3
    assert N.told_by([_law(1.0)] * 5, [_law(2.0)] * 4) is None and N.told_by([_law(1.0)] * 5, [_law(1.0)] * 5) is None


def test_a_class_is_set_beside_the_nearest_of_enough_laws_and_the_small_ones_are_named():
    classes = {1: {"words": LINE}, 2: {"words": LINE | {"cubic": "kept"}}, 3: {"words": KEPT}, 4: {"words": LINE | {"bcc": "empty"}}}
    specs = {1: [_law(-1.0)] * 6, 2: [_law(1.0)] * 5, 3: [_law(None)] * 9, 4: [_law(None)]}
    found = N.nearest(1, classes, specs)
    assert [(one["number"], len(one["differs"])) for one in found["classes"]] == [(2, 1), (3, 3)]
    assert found["classes"][0]["differs"] == [{"start": "cubic", "here": "dark", "there": "kept"}] and found["classes"][0]["by"]["told"]
    assert [one["number"] for one in found["small"]] == [4]


def test_a_page_says_its_nearest_and_each_law_apart_in_one_row_as_plain_json():
    _listed, paged = pages.made(dex())
    json.dumps(paged, allow_nan=False)
    assert paged[1]["near"]["classes"] == [] and paged[1]["near"]["small"] == [], "class 2 holds three laws and lies three starts away"
    [row] = paged[1]["apart"]
    assert row["law"] == law(11) and len(row["also"]) == 7 and row["value"] == 9.0 and row["widths"] > 3
    assert {one["law"]: one["apart"] for one in paged[1]["members"]}[law(11)] == 8
