import math
from itertools import combinations

from graph_scale_dynamics.classes import links


def spec(**weights):
    return {"terms": [{"op": op, "coeff": {"c0": weight}} for op, weight in weights.items()]}


def test_a_term_is_named_with_the_side_its_weight_puts_it_on():
    assert links.set_of(spec(triangle_count=-2.0, wedge_count=0.5, edge_count=0.0)) == {"triangle_count pays", "wedge_count costs"}


def test_the_odds_are_those_of_a_blind_draw():
    more, fewer = links.odds(3, 10, 4, 5)
    exact = {x: math.comb(4, x) * math.comb(6, 5 - x) / math.comb(10, 5) for x in range(5)}
    assert math.isclose(more, exact[3] + exact[4]) and math.isclose(fewer, sum(exact[x] for x in range(4)))


def sets(maker, breaker, count):
    others = list(combinations("abcdefgh", 3))
    return [(1, {"given": "full"}, frozenset({maker, *others[i]})) for i in range(count)] + [(2, {"given": "dark"}, frozenset({breaker, *others[i]})) for i in range(count)]


def test_what_makes_a_class_is_told_beyond_chance_and_what_was_never_seen_in_it():
    laws = sets("m costs", "b pays", 30)
    found = links.of_classes([(number, one) for number, _words, one in laws])
    assert found[1]["always"] == ["m costs"] and [told["term"] for told in found[1]["more"]] == ["m costs"]
    assert [told["term"] for told in found[1]["never"]] == ["b pays"] and found[1]["never"][0]["blind"] == 15.0 and found[1]["absent"] == []
    assert [told["term"] for told in found[2]["never"]] == ["m costs"]


def test_near_copies_count_once():
    laws = [(number, one) for number, _words, one in sets("m costs", "b pays", 3)]
    many = links.of_classes(laws * 40)
    assert many[1]["sets"] == 3 and not many[1]["more"] and not many[1]["never"] and many[1]["absent"] == ["b pays"]


def test_a_start_that_was_not_read_is_no_end():
    laws = [({"given": "refused", "bcc": "kept"}, one) for _number, _words, one in sets("m costs", "b pays", 30)]
    assert not links.of_ends(laws)


def test_each_term_says_the_ends_it_makes_and_never_made():
    laws = sets("m costs", "b pays", 30)
    ends = links.of_ends([(words, one) for _number, words, one in laws])
    rows = {row["term"]: row for row in links.by_term(laws, ends)}
    assert [(end["start"], end["word"], end["sets"], end["of"]) for end in rows["m costs"]["more"]] == [("given", "full", 30, 30)]
    assert [(end["word"], end["sets"]) for end in rows["m costs"]["never"]] == [("dark", 0)]
    assert rows["m costs"]["classes"] == 1 and rows["a"]["classes"] == 2 and not rows["a"]["more"]
