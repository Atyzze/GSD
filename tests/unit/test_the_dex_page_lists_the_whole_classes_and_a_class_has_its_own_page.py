from __future__ import annotations

from graph_scale_dynamics.classes import pages
from tests.support.class_dex import LINE, dex, law


def test_only_a_class_whose_eight_starts_are_read_is_listed_and_paged():
    listed, paged = pages.made(dex())
    assert [row["number"] for row in listed["classes"]] == [1, 2]
    assert sorted(paged) == [1, 2]
    assert listed["not_classed"] == 7 and listed["laws"] == 17 and listed["study"] == "196"


def test_a_law_with_a_start_not_read_waits_beside_the_classes_it_fits():
    listed, _paged = pages.made(dex())
    waiting = {tuple(sorted(row["words"].items())): row for row in listed["waiting"]}
    refused = waiting[tuple(sorted((LINE | {"tesseract": "refused"}).items()))]
    assert refused["laws"] == [law(15)] and refused["fits"] == [1] and refused["fits_in_all"] == 1
    assert [row["fits"] for row in listed["waiting"] if row["laws"] == [law(16)]] == [[]], "a waiting word set that fits no whole class says so"


def test_a_class_page_holds_its_terms_its_dynamics_and_each_start_by_size():
    _listed, paged = pages.made(dex())
    page = paged[1]
    assert page["laws"] == 12 and page["contract"] == pages.CONTRACT
    terms = {row["term"]: row["weights"] for row in page["terms"]}
    assert terms["degree_square_sum"]["laws"] == 12 and terms["triangle_count scale=2"]["laws"] == 6
    assert page["shared"] == ["degree_square_sum"]
    assert page["dynamics"]["zero_temperature"] == 4 and page["dynamics"]["beta"]["laws"] == 8
    assert page["sizes"] == [1024, 4096]
    cell = page["starts"]["square"]["4096"]["mean_degree"]
    assert cell == {"laws": 12, "least": 2.0, "middle": 2.0, "most": 9.0}
    assert page["starts"]["empty"]["1024"]["mean_degree"]["least"] == 2.0
    assert [row["law"] for row in page["members"]][:2] == [law(0), law(1)] and page["members"][0]["code"] == "S195-C1-0"


def test_a_law_far_from_the_rest_at_its_largest_size_stands_apart_and_no_other_does():
    listed, paged = pages.made(dex())
    apart = paged[1]["apart"]
    assert {row["law"] for row in apart} == {law(11)}
    assert [(row["n"], row["what"], len(row["also"])) for row in apart] == [(4096, "mean_degree", 7)], "one row, the other seven starts beside it"
    assert [row["apart"] for row in listed["classes"]] == [1, 0]
    assert paged[2]["apart"] == [], "three laws are too few to judge one apart"


def test_a_class_ends_where_at_least_half_its_laws_were_read():
    listed, _paged = pages.made(dex())
    ends = {row["number"]: row["ends"] for row in listed["classes"]}
    assert ends[1]["square"]["n"] == 4096 and ends[1]["square"]["mean_degree"] == [2.0, 2.0, 9.0]
    assert ends[2]["square"]["n"] == 1024


def test_a_dex_with_no_classes_lists_none():
    listed, paged = pages.made({"laws": [], "rungs": []})
    assert listed["classes"] == [] and listed["waiting"] == [] and paged == {}
