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


def test_the_betti_numbers_of_a_sheet_are_those_of_its_faces():
    octahedron = [(u, v) for u in range(6) for v in range(u + 1, 6) if u // 2 != v // 2]
    for (n, edges), kind, known in (((64, _sheet(8, 8)[1]), C.SQUARES, [1, 2, 1]), (_sheet(9, 7, turned=True), C.SQUARES, [1, 1, 0]), (_sheet(8, 8, slant=True), C.TRIANGLES, [1, 2, 1]), ((6, octahedron), C.TRIANGLES, [1, 0, 1])):
        n, edges = _shuffled(n, edges, 3)
        assert C.read(n, edges)["betti"] == known == C.how_far(n, edges)["betti"] and C.how_far(n, edges)["faces"] == kind
    (n, edges), (m, more) = _sheet(8, 8), _sheet(7, 7)
    assert C.how_far(n + m, [*edges, *((u + n, v + n) for u, v in more)])["betti"] == [2, 4, 2]
    cubic = sorted({tuple(sorted((x + 5 * y + 25 * z, (x + dx) % 5 + 5 * ((y + dy) % 5) + 25 * ((z + dz) % 5)))) for x in range(5) for y in range(5) for z in range(5) for dx, dy, dz in ((1, 0, 0), (0, 1, 0), (0, 0, 1))})
    assert C.how_far(125, cubic)["betti"] == [1, 3, 127], "three ways round, and a room shut in by each cube but one, with three planes across"


def test_an_ending_says_its_sheets_and_how_far_from_one_a_graph_is():
    n, edges = _shuffled(*_sheet(8, 8), 4)
    whole, short = C.ending(n, edges), C.ending(n, edges[1:])
    assert whole["closed"] is True and whole["pieces"] == 1 and "off" not in whole
    assert {key: whole["sheets"][0][key] for key in ("nodes", "name", "width", "length", "betti")} == {"nodes": 64, "name": "torus", "width": 8, "length": 8.0, "betti": [1, 2, 1]}
    assert short["closed"] is False and short["off"] == {"faces": C.SQUARES, "count": 62, "links_off": 6, "nodes_off": 6, "links": 127, "betti": [1, 2, 0]}, "two squares are gone: their other six links lie in one, and a hole of six nodes is open"
    (m, more), both = _sheet(7, 7), None
    both = C.ending(n + m, [*edges, *((u + n, v + n) for u, v in more)])
    assert both["closed"] is True and [one["nodes"] for one in both["sheets"]] == [64, 49] and both["words"].startswith("2 closed sheets apart: squares: a torus")
    assert C.ending(64, [])["closed"] is False and C.ending(64, [])["pieces"] == 64 and len(C.ending(64, [])["sheets"]) == C.PIECES_NAMED
    dense = [(u, v) for u in range(64) for v in range(u + 1, 64)]
    assert C.ending(64, dense)["closed"] is None, "not read, and said so"


def _by_every_way(n: int, edges) -> int:
    adj = C._near(n, edges)
    beside, best = C._rings(n, adj, C._faces(adj, C.SQUARES)), n
    for begin in range(n):
        first = min(adj[begin])
        for turn in (0, 1):
            seen, edge, steps = {(0, 0)}, [((0, 0), begin, first, beside[begin][first][turn])], 0
            while edge and (steps := steps + 1) < best:
                further = []
                for (x, y), node, right, up in edge:
                    left, down = next(other for other in adj[node] if other not in (right, *beside[node][right])), next(other for other in beside[node][right] if other != up)
                    for (dx, dy), to, side, sideways in (((1, 0), right, up, True), ((-1, 0), left, up, True), ((0, 1), up, right, False), ((0, -1), down, right, False)):
                        if (x + dx, y + dy) in seen:
                            continue
                        seen.add((x + dx, y + dy))
                        corner = next(other for other in beside[to][node] if other in adj[side])
                        on = next(other for other in adj[to] if other != node and other not in beside[to][node])
                        further.append(((x + dx, y + dy), to, (on if dx > 0 else node) if sideways else corner, corner if sideways else (on if dy > 0 else node)))
                        if to == begin:
                            best = steps
                edge = further
    return best


def _on_a_slant(a: int, b: int, c: int):
    reach = 3 * (abs(a) + abs(b) + c)
    part = {(x, y): (x, y) for x in range(-reach, reach + 1) for y in range(-reach, reach + 1)}

    def of(at):
        while part[at] != at:
            part[at] = part[part[at]]
            at = part[at]
        return at
    for x, y in list(part):
        for to in ((y + a, x + b), (x + c, y - c)):
            if to in part:
                part[of((x, y))] = of(to)
    inside = [(x, y) for x, y in part if max(abs(x), abs(y)) <= reach // 3]
    names = {one: at for at, one in enumerate(sorted({of(at) for at in inside}))}
    links = {tuple(sorted((names[of((x, y))], names[of(to)]))) for x, y in inside for to in ((x + 1, y), (x, y + 1)) if of(to) in names and of(to) != of((x, y))}
    return len(names), sorted(links)


def test_one_pass_over_a_sheet_tells_the_shortest_way_round_that_every_node_would():
    told = {"torus": 0, "Klein bottle": 0}
    rolled = [_sheet(a, b, shift, turned=turned) for a in (5, 6, 7, 9, 12) for b in (3, 5, 6, 8) for shift in (0, 1, 3) for turned in (False, True) if a * b <= 72]
    for at, (n, edges) in enumerate([*rolled, *(_on_a_slant(a, b, c) for a in (-3, 0, 2, 5) for b in (4, 5, 7) for c in (5, 6))]):
        found = C.read(*_shuffled(n, edges, at))
        if found is not None and found["flat"] and found["faces"] == C.SQUARES:
            told[found["name"]] += 1
            assert found["width"] == _by_every_way(n, edges), (at, n, found["name"])
            assert found["left_stays_left"] == C._left_stays_left(C._faces(C._near(n, edges), C.SQUARES))
    assert min(told.values()) >= 20, told


@pytest.mark.parametrize("turned", [False, True])
def test_a_large_sheet_is_read_too_whether_or_not_it_is_a_klein_bottle(turned):
    n, edges = _sheet(181, 181, turned=turned)
    found = C.ending(n, edges)
    assert found["closed"] is True and found["words"] == f"a closed sheet of squares: a {'Klein bottle' if turned else 'torus'}, 181 steps round and 181 long"
