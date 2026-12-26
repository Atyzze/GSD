from __future__ import annotations

from collections import defaultdict
from itertools import combinations

CONTRACT = "gsd-shape-so-far-1"
OPEN = "no shape yet"
ENOUGH, PINCHED_FROM = 0.5, 0.1
RING, PINCH = "ring", "pinched"
SAID = ("what a graph on its way to a closed sheet looks like now, which is not what it will become. A node is right where it has the number of links its law asks for and its links and squares close around it in one ring (a point of a surface) or in more (a pinch). "
        "The squares whose four nodes are right are glued along every link that lies in exactly two of them; each hole that is left is thought closed by a disc, and the Euler number and the side of the largest patch name the shape, torn as long as a node of it is not right. "
        f"A piece has no name before {ENOUGH:.0%} of its nodes are right")
MANY = {"torus": "tori", "sheet or tube": "sheets or tubes"}


class Joined:
    def __init__(self, count: int):
        self.up = list(range(count))

    def top(self, one: int) -> int:
        up = self.up
        while up[one] != one:
            up[one] = up[up[one]]
            one = up[one]
        return one

    def join(self, a: int, b: int) -> None:
        self.up[self.top(a)] = self.top(b)


def degree_of(spec: dict | None) -> int | None:
    return next((int(term["params"]["k"]) for term in (spec or {}).get("terms") or [] if str(term["op"]).startswith("degree_anchor") and (term.get("params") or {}).get("k") is not None), None)


def beside(n: int, edges) -> list[set]:
    near: list[set] = [set() for _ in range(int(n))]
    for u, v in edges:
        near[u].add(v)
        near[v].add(u)
    return near


def squares_of(near: list[set]) -> list[tuple]:
    out = []
    for a, own in enumerate(near):
        shared = defaultdict(list)
        for b in own:
            for c in near[b]:
                if c > a and c not in own:
                    shared[c].append(b)
        for c, both in shared.items():
            out += [(a, b, c, d) for b, d in combinations(both, 2) if a < min(b, d) and d not in near[b]]
    return out


def piece_of_each(n: int, edges) -> list[int]:
    held, names = Joined(int(n)), {}
    for u, v in edges:
        held.join(u, v)
    return [names.setdefault(held.top(node), len(names)) for node in range(int(n))]


def around(near: set, pairs: list[tuple], degree: int) -> str | None:
    if len(near) != degree or len(pairs) != degree:
        return None
    next_to = defaultdict(list)
    for a, b in pairs:
        next_to[a].append(b)
        next_to[b].append(a)
    if len(next_to) != degree or any(len(two) != 2 for two in next_to.values()):
        return None
    begin = before = pairs[0][0]
    here, steps = next_to[begin][0], 1
    while here != begin and steps <= degree:
        one, two = next_to[here]
        before, here = here, two if one == before else one
        steps += 1
    return RING if steps == degree else PINCH


def figures(near: list[set], squares: list[tuple], degree: int) -> list[str | None]:
    pairs = defaultdict(list)
    for square in squares:
        for at in range(4):
            pairs[square[at]].append((square[at - 1], square[(at + 1) % 4]))
    return [around(own, pairs[node], degree) if node in pairs else None for node, own in enumerate(near)]


def patches(squares: list[tuple]) -> list[dict]:
    count, sides = len(squares), defaultdict(list)
    for at, square in enumerate(squares):
        for place in range(4):
            a, b = square[place], square[(place + 1) % 4]
            sides[(a, b) if a < b else (b, a)].append((at, place, a < b))
    corners, whole, rim = Joined(4 * count), Joined(count), Joined(4 * count)
    turned, glued, links = defaultdict(list), [False] * (4 * count), [0] * count
    for held in sides.values():
        if len(held) != 2 or held[0][0] == held[1][0]:
            continue
        (one, p, up), (two, q, high) = held
        same = up == high
        glued[4 * one + p] = glued[4 * two + q] = True
        links[one] += 1
        whole.join(one, two)
        first, second = (4 * one + p, 4 * one + (p + 1) % 4), (4 * two + q, 4 * two + (q + 1) % 4)
        corners.join(first[0], second[0 if same else 1])
        corners.join(first[1], second[1 if same else 0])
        turned[one].append((two, same))
        turned[two].append((one, same))
    for side in range(4 * count):
        if not glued[side]:
            rim.join(corners.top(side), corners.top(4 * (side // 4) + (side + 1) % 4))
    members = defaultdict(list)
    for at in range(count):
        members[whole.top(at)].append(at)
    out = []
    for own in members.values():
        open_sides = [4 * at + place for at in own for place in range(4) if not glued[4 * at + place]]
        holes = len({rim.top(corners.top(side)) for side in open_sides})
        lines = 4 * len(own) - sum(links[at] for at in own)
        points = len({corners.top(4 * at + place) for at in own for place in range(4)})
        out.append({"squares": own, "closed": points - lines + len(own) + holes, "two_sided": keeps_its_side(own[0], turned)})
    return sorted(out, key=lambda patch: -len(patch["squares"]))


def keeps_its_side(first: int, turned: dict) -> bool:
    way, left = {first: False}, [first]
    while left:
        here = left.pop()
        for other, same in turned[here]:
            wanted = way[here] != same
            if other not in way:
                way[other] = wanted
                left.append(other)
            elif way[other] != wanted:
                return False
    return True


def named(patch: dict, degree: int, whole: bool, pinched: bool) -> str:
    torn, closed, two = "" if whole else "torn ", patch["closed"], patch["two_sided"]
    if pinched:
        return f"{torn}pinched sheet"
    if two and closed == 2:
        return "sheet or tube"
    if degree != 4:
        return f"{torn}{'two' if two else 'one'}-sided surface"
    return f"{torn}{'torus' if two else 'Klein bottle'}" if closed == 0 else f"{'two' if two else 'one'}-sided tangle"


def joined(names: list[str | None]) -> str:
    if not names or None in names:
        return OPEN
    counts = {name: names.count(name) for name in sorted(set(names))}
    several = {name: next((name[:-len(one)] + many for one, many in MANY.items() if name.endswith(one)), f"{name}s") for name in counts}
    return " + ".join(name if count == 1 else f"{count} {several[name]}" for name, count in counts.items())


def read(n: int, edges, degree: int | None) -> dict:
    of = piece_of_each(n, edges)
    size = [0] * (max(of) + 1 if of else 0)
    for piece in of:
        size[piece] += 1
    if degree is None or degree < 3:
        return {"looks": OPEN, "right": 0.0, "pieces": len(size)}
    near = beside(n, edges)
    squares = squares_of(near)
    figure = figures(near, squares, degree)
    right, pinches = [0] * len(size), [0] * len(size)
    for node, found in enumerate(figure):
        right[of[node]] += found is not None
        pinches[of[node]] += found == PINCH
    core = [square for square in squares if all(figure[node] is not None for node in square)]
    largest: dict[int, dict] = {}
    for patch in patches(core):
        largest.setdefault(of[core[patch["squares"][0]][0]], patch)
    names = [None if size[piece] < 3 * degree or piece not in largest or right[piece] < ENOUGH * size[piece] else
             named(largest[piece], degree, right[piece] == size[piece], pinches[piece] > PINCHED_FROM * right[piece]) for piece in range(len(size))]
    return {"looks": joined(names), "right": round(sum(right) / max(1, int(n)), 4), "pieces": len(size)}


__all__ = ["CONTRACT", "OPEN", "SAID", "beside", "degree_of", "figures", "joined", "patches", "read", "squares_of"]
