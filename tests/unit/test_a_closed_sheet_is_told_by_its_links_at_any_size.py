from __future__ import annotations

import random

import pytest

from graph_scale_dynamics.research import closed_sheets as C


def _sheet(a: int, b: int, shift: int = 0, *, turned: bool = False, slant: bool = False):
    def at(x: int, y: int) -> int:
        round_, y = divmod(y, b)
        return (-x if turned and round_ % 2 else x - shift * round_) % a + a * y
    steps = ((1, 0), (0, 1), (1, 1)) if slant else ((1, 0), (0, 1))
    return a * b, sorted({tuple(sorted((at(x, y), at(x + dx, y + dy)))) for x in range(a) for y in range(b) for dx, dy in steps})


def _shuffled(n, edges, seed):
    draw = random.Random(seed)
    names = draw.sample(range(n), n)
    return n, [tuple(draw.sample((names[u], names[v]), 2)) for u, v in draw.sample(edges, len(edges))]


@pytest.mark.parametrize("a, b, shift, width", [(8, 8, 0, 8), (16, 4, 6, 10), (32, 2, 9, 11), (22, 5, 0, 5), (16, 16, 0, 16), (12, 7, 5, 12)])
def test_a_torus_is_named_with_its_shortest_way_round_however_it_is_slanted(a, b, shift, width):
    for seed in range(3):
        found = C.read(*_shuffled(*_sheet(a, b, shift), seed))
        lattice = min(abs(i * a + j * shift) + abs(j * b) for i in range(-9, 10) for j in range(-9, 10) if i or j)
        assert (found["name"], found["dimension"], found["euler"], found["flat"]) == ("torus", 2, 0, True) and found["width"] == lattice == width and found["length"] == pytest.approx(a * b / width, abs=0.01)
    assert C.words(found).startswith("a closed sheet of squares: a torus, ")


def test_a_klein_bottle_is_told_from_a_torus():
    found = C.read(*_shuffled(*_sheet(8, 8, turned=True), 1))
    assert (found["name"], found["left_stays_left"], found["euler"], found["width"]) == ("Klein bottle", False, 0, 8)


def test_a_sheet_of_triangles_and_one_that_is_round_are_told_too():
    found = C.read(*_shuffled(*_sheet(8, 8, slant=True), 2))
    assert (found["faces"], found["name"], found["flat"], found["width"]) == (C.TRIANGLES, "torus", True, None)
    octahedron = [(u, v) for u in range(6) for v in range(u + 1, 6) if u // 2 != v // 2]
    assert C.read(6, octahedron)["name"] == "sphere"
    cube = [(u, u ^ bit) for u in range(8) for bit in (1, 2, 4) if u < u ^ bit]
    assert C.read(8, cube)["name"] == "sphere" and C.read(8, cube)["flat"] is False


def test_what_is_no_closed_sheet_is_called_none():
    n, edges = _sheet(8, 8)
    assert C.read(n, edges[1:]) is None, "a link short"
    (a, b), (c, d) = edges[0], edges[50]
    assert C.read(n, sorted({*edges, (min(a, c), max(a, c)), (min(b, d), max(b, d))} - {edges[0], edges[50]})) is None, "one swap off"
    assert C.read(2 * n, [*edges, *((u + n, v + n) for u, v in edges)]) is None, "two of them"
    assert C.read(*_sheet(16, 4)) is None, "so narrow that a way round is a square"
    cubic = sorted({tuple(sorted((x + 5 * y + 25 * z, (x + dx) % 5 + 5 * ((y + dy) % 5) + 25 * ((z + dz) % 5)))) for x in range(5) for y in range(5) for z in range(5) for dx, dy, dz in ((1, 0, 0), (0, 1, 0), (0, 0, 1))})
    assert C.read(125, cubic) is None and C.read(5, [(u, (u + 1) % 5) for u in range(5)]) is None


def test_a_graph_of_more_pieces_is_told_piece_by_piece():
    (n, edges), (m, more) = _sheet(43, 1, 12), _sheet(21, 1, 8)
    found = C.pieces(n + m + 1, [*edges, *((u + n, v + n) for u, v in more)])
    assert [(one["nodes"], (one["sheet"] or {}).get("name")) for one in found] == [(43, "torus"), (21, "torus"), (1, None)]
