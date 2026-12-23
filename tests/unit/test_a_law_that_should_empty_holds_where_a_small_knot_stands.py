from __future__ import annotations

import json
from pathlib import Path

import pytest

from graph_scale_dynamics.research import class_limits as CL
from graph_scale_dynamics.research import knots as K
from tests.unit.test_how_far_a_class_s_centre_can_go_in_each_weight import law

READINGS = Path(__file__).resolve().parents[2] / "graph_scale_dynamics" / "resources" / "readings"
TRIANGLE = ((0, 1), (0, 2), (1, 2))


def test_every_connected_knot_of_up_to_four_links_is_tried_once():
    assert [len(edges) for edges in K.small()] == [1, 2, 3, 3, 3, 4, 4, 4, 4, 4]
    assert {K.name_of(edges) for edges in K.small()} == {"a link", "a path of two links", "a star of three", "a triangle", "a path of three links", "a star of four", "a triangle with a tail", "a fork",
                                                         "a ring of four", "a path of four links"}
    assert not {tuple(sorted(edges)) for edges in K.large().values()} & set(K.small()) and max(max(max(edge) for edge in edges) for edges in K.large().values()) == K.NODES - 1


def test_a_triangle_stands_while_the_weights_say_so_and_the_formula_turns_there():
    spec = law(("degree_square_sum", None, 1.0), ("triangle_count", None, -6.5))
    found = K.smallest(spec)
    assert found == {"size": K.SMALL, "knot": "a triangle", "while": ["-6 w(degree_square_sum) - w(triangle_count) > 0"]}
    assert not K.stands(law(("degree_square_sum", None, 1.0), ("triangle_count", None, -5.5)), TRIANGLE)
    assert not K.stands(law(("degree_square_sum", None, 1.0), ("triangle_count", None, -6.0)), TRIANGLE), "a move that costs nothing is taken"


def test_a_cost_for_degrees_alone_lets_no_knot_stand_and_a_larger_one_is_told_apart():
    assert K.smallest(law(("degree_square_sum", None, 1.0))) is None and K.size_of(law(("degree_square_sum", None, 1.0))) == K.NONE
    only_large = law(("degree_square_sum", None, 1.0), ("triangle_count", None, -5.5))
    assert K.size_of(only_large) == K.LARGER and K.smallest(only_large)["knot"].startswith("a clique of")
    assert K.smallest(law(("degree_neighbor_gradient", None, -1.0), ("degree_square_sum", None, 0.1)))["knot"] == "a path of two links", "unequal neighbours paid for"


@pytest.mark.parametrize("triangle, holds", [(-5.0, False), (-9.0, True)])
def test_a_run_from_a_lattice_does_as_the_knot_says(triangle, holds):
    from graph_scale_dynamics.research import limit_sweep as LS
    from graph_scale_dynamics.services.worker import engine_rs
    spec = law(("degree_square_sum", None, 1.0), ("triangle_count", None, triangle))
    spec["dynamics"]["kind"] = "equilibrium"
    assert CL.end_told(spec) == CL.EMPTIES and (K.size_of(spec) == K.SMALL) is holds
    word = LS.OnEngine("b" * 64, engine_rs.run_simulation, n=64, sweeps=600)
    assert (word(spec, "triangular", 0) != CL.EMPTIES) is holds


def test_a_law_s_page_says_which_knot_stands_only_where_it_should_empty():
    page = CL.page(law(("degree_square_sum", None, 1.0), ("triangle_count", None, -6.5)))
    assert page["knot"]["knot"] == "a triangle" and page["knot_rule"] == K.SAID
    assert CL.page(law(("degree_square_sum", None, 1.0)))["knot"] is None and "knot" not in CL.page(law(("degree_anchor", 6, 1.0)))


def test_the_test_of_it_is_judged_by_the_bars_committed_before_its_laws_were_drawn():
    from tools import knots_test as T
    criterion = json.loads((READINGS / "knots_criterion.json").read_text(encoding="utf-8"))
    rows = [{"law": "a", "sort": "none", "knot": None, "terms": [], "locality": 0.0, "ends": {"bcc": CL.EMPTIES, "fcc": CL.EMPTIES}}, {"law": "b", "sort": "small", "knot": "a triangle", "terms": [], "locality": 0.0, "ends": {"bcc": CL.WEB}},
            {"law": "c", "sort": "larger", "knot": "a clique of 5", "terms": [], "locality": 0.0, "ends": {"bcc": CL.EMPTIES}}]
    found = T.judged(rows, criterion)
    assert found["holds_all"] and found["not_emptied"] == [] and found["by_knot"]["a triangle"] == [1, 1]
    rows[0]["ends"]["fcc"] = CL.WEB
    assert not T.judged(rows, criterion)["verdicts"]["none_empties"] and T.judged(rows, criterion)["not_emptied"][0]["law"] == "a"


def test_two_of_its_three_bars_held_and_the_third_is_said_to_have_failed():
    criterion, found = (json.loads((READINGS / name).read_text(encoding="utf-8")) for name in ("knots_criterion.json", "knots_judged.json"))
    share = {sort: found["holds"][sort] / found["starts"][sort] for sort in found["starts"]}
    bars = criterion["bars"]
    assert found["laws"] == criterion["laws"] and "rows" not in found
    assert found["verdicts"] == {"none_empties": 1 - share["none"] >= bars["none_empties"], "small_holds": share["small"] >= bars["small_holds"], "larger_holds_at_most": share["larger"] <= bars["larger_holds_at_most"]}
    assert found["verdicts"] == {"none_empties": True, "small_holds": True, "larger_holds_at_most": False} and not found["holds_all"]
