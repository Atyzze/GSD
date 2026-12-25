from __future__ import annotations

import pytest

from graph_scale_dynamics.research import closed_sheets
from graph_scale_dynamics.research import shape_so_far as S


def _sheet(wide: int, long: int, *, turned: bool = False) -> set[tuple[int, int]]:
    def at(x: int, y: int) -> int:
        if y == long:
            x, y = (-x if turned else x), 0
        return (x % wide) * long + y
    return {tuple(sorted((at(x, y), at(x + dx, y + dy)))) for x in range(wide) for y in range(long) for dx, dy in ((0, 1), (1, 0))}


@pytest.mark.parametrize("turned, name", [(False, "torus"), (True, "Klein bottle")])
def test_a_closed_sheet_is_named_as_the_sheet_reader_names_it_and_one_with_a_hole_is_torn(turned, name):
    links = _sheet(9, 10, turned=turned)
    whole = S.read(90, links, 4)
    [piece] = closed_sheets.pieces(90, sorted(links))
    assert (whole["looks"], whole["right"], whole["pieces"]) == (name, 1.0, 1) and name in closed_sheets.words(piece["sheet"])
    torn = S.read(90, links - {min(links)}, 4)
    assert torn["looks"] == f"torn {name}" and 0.8 < torn["right"] < 1.0


def test_a_tube_open_at_both_ends_is_no_torus_and_a_loose_graph_has_no_shape():
    tube = {(a, b) for a, b in _sheet(8, 12) if not (min(a % 12, b % 12) == 0 and max(a % 12, b % 12) == 11)}
    assert S.read(96, tube, 4)["looks"] == "sheet or tube"
    assert S.read(96, set(), 4) == {"looks": S.OPEN, "right": 0.0, "pieces": 96}
    assert S.read(64, {(node, (node + 1) % 64) for node in range(64)}, 4) == {"looks": S.OPEN, "right": 0.0, "pieces": 1}


def test_pieces_are_named_together_and_only_when_each_has_a_name():
    one, two = _sheet(8, 8), {(a + 64, b + 64) for a, b in _sheet(8, 8)}
    klein = {(a + 64, b + 64) for a, b in _sheet(8, 9, turned=True)}
    assert S.read(128, one | two, 4)["looks"] == "2 tori" and S.read(136, one | klein, 4)["looks"] == "Klein bottle + torus"
    assert S.read(129, one | two, 4) == {"looks": S.OPEN, "right": round(128 / 129, 4), "pieces": 3}


def test_the_number_of_links_a_law_asks_for_is_read_from_its_anchor():
    anchor = {"op": "degree_anchor", "params": {"k": 4}}
    assert S.degree_of({"terms": [{"op": "edge_count", "params": {}}, anchor]}) == 4 and S.degree_of({"terms": [dict(anchor, op="degree_anchor_abs", params={"k": 25})]}) == 25
    assert S.degree_of({"terms": [{"op": "edge_count"}]}) is None and S.degree_of(None) is None
    assert S.read(64, _sheet(8, 8), None) == {"looks": S.OPEN, "right": 0.0, "pieces": 1}
