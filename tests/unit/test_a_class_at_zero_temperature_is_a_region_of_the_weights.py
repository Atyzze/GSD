from graph_scale_dynamics.classes import regions
from graph_scale_dynamics.observability.conditions import ORDER
from graph_scale_dynamics.research import class_limits as CL
from tests.unit.test_how_far_a_class_s_centre_can_go_in_each_weight import LOCKS_FCC, law, with_weight

WORDS = {name: "dark" for name in ORDER}
STRINGS = law(("degree_anchor", 2, 1.0))
WEB = law(("degree_anchor", 6, 1.0))


def test_a_region_is_what_is_locked_and_where_a_node_s_energy_is_least():
    assert regions.region_of(LOCKS_FCC) == (("fcc",), CL.EMPTIES, True, False), "the empty start stays empty where a node's energy is least at none, locked or not"
    assert regions.region_of(law(("degree_square_sum", None, 1.0)))[1:] == (CL.EMPTIES, False, False), "nothing small stands by itself"
    near = law(("degree_anchor", 2, 1.0))
    near["dynamics"]["locality"] = 0.98
    assert regions.region_of(near)[1:] == (CL.STRINGS, False, True) and regions.shown(regions.region_of(near))["near"], "nearly every move stays near by"
    assert regions.region_of(STRINGS)[1] == CL.STRINGS and regions.region_of(WEB)[1] == CL.WEB
    assert regions.region_of(law(("triangle_count", None, 1.0)))[1] == "no degree terms"
    assert regions.region_of(law(("degree_anchor", 2, 1.0), zero=False)) is None, "at a finite temperature nothing is locked for certain"


def test_a_law_leaves_its_region_where_its_formula_turns():
    found = CL.limits(LOCKS_FCC)["parameters"][0]
    edge = next(edge for edge in found["down"] if edge["start"] == "fcc")
    near = abs(edge["at"]) * 1e-6
    assert "fcc" in regions.region_of(with_weight(LOCKS_FCC, 0, edge["at"] + near))[0]
    assert "fcc" not in regions.region_of(with_weight(LOCKS_FCC, 0, edge["at"] - near))[0]


def test_each_class_says_how_much_of_it_one_region_holds_and_who_else_is_there():
    refused = dict(WORDS, bcc="refused")
    laws = [(1, WORDS, STRINGS)] * 3 + [(1, WORDS, WEB)] + [(2, WORDS, STRINGS)] + [(3, WORDS, LOCKS_FCC)] + [(4, refused, STRINGS)] + [(5, WORDS, law(("degree_anchor", 2, 1.0), zero=False))]
    rows, pages = regions.table(laws)
    assert [(row["ends"], row["laws"], row["classes"]) for row in rows] == [(CL.STRINGS, 4, [[1, 3], [2, 1]]), (CL.WEB, 1, [[1, 1]]), (CL.EMPTIES, 1, [[3, 1]])]
    assert pages[1]["inside"] == 3 and pages[1]["laws"] == 4 and pages[1]["regions"] == 2 and pages[1]["others"] == [[2, 1]]
    assert pages[3]["others_in_all"] == 0 and pages[3]["inside"] == pages[3]["laws"] == 1, "that region is that class"
    assert 4 not in pages and 5 not in pages, "a class with a start not read, and a law at a finite temperature, are in none"
