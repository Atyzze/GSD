from __future__ import annotations

from collections import deque

CONTRACT = "gsd-closed-sheets-1"
SQUARES, TRIANGLES = "squares", "triangles"
FLAT_DEGREE = {SQUARES: 4, TRIANGLES: 6}
NAMES = {(2, True): "sphere", (1, False): "projective plane", (0, True): "torus", (0, False): "Klein bottle"}
LONG_FROM = 4.0
SAID = ("a graph is a closed sheet of squares (or of triangles) where every link lies in exactly two of them and the faces round every node close into one ring: it then has two dimensions at every node, with no edge and no branch, "
        "whatever its size. Its nodes less its links plus its faces, and whether left stays left all the way round, say which closed sheet it is. A flat one, four links a node (six for triangles), is unrolled onto the plane: "
        "the shortest way round it, in steps, is its width, and its nodes over that its length. It says nothing of a graph that is nearly one, and refuses one so narrow that a way round it is itself a square")


def _faces(adj: list[set[int]], kind: str) -> list[tuple[int, ...]] | None:
    found = set()
    for u, near in enumerate(adj):
        for v in near:
            if u >= v:
                continue
            on = [(u, v, w) for w in near & adj[v]] if kind == TRIANGLES else [
                (u, v, w, x) for w in adj[v] - {u} if w not in near for x in (adj[w] & near) - {v} if x not in adj[v]]
            if len(on) != 2:
                return None
            for face in on:
                at = face.index(min(face))
                turned = face[at:] + face[:at]
                found.add(turned if turned[1] < turned[-1] else (turned[0], *turned[:0:-1]))
    return sorted(found)


def _rings(n: int, adj: list[set[int]], faces: list[tuple[int, ...]]) -> list[dict[int, list[int]]] | None:
    beside: list[dict[int, list[int]]] = [{} for _ in range(n)]
    for face in faces:
        for at, node in enumerate(face):
            before, after = face[at - 1], face[(at + 1) % len(face)]
            beside[node].setdefault(before, []).append(after)
            beside[node].setdefault(after, []).append(before)
    for node, ring in enumerate(beside):
        if set(ring) != adj[node] or any(len(pair) != 2 for pair in ring.values()):
            return None
        begin = next(iter(ring))
        before, at, passed = begin, ring[begin][0], 1
        while at != begin:
            before, at, passed = at, ring[at][0] if ring[at][0] != before else ring[at][1], passed + 1
            if passed > len(ring):
                return None
        if passed != len(ring):
            return None
    return beside


def _left_stays_left(faces: list[tuple[int, ...]]) -> bool:
    on: dict[tuple[int, int], list[tuple[int, bool]]] = {}
    for at, face in enumerate(faces):
        for u, v in zip(face, (*face[1:], face[0]), strict=True):
            on.setdefault((min(u, v), max(u, v)), []).append((at, u < v))
    beside: list[list[tuple[int, bool]]] = [[] for _ in faces]
    for (one, way), (other, its_way) in on.values():
        beside[one].append((other, way == its_way))
        beside[other].append((one, way == its_way))
    turned = {0: False}
    waiting = deque([0])
    while waiting:
        at = waiting.popleft()
        for other, unlike in beside[at]:
            wanted = turned[at] ^ unlike
            if other not in turned:
                turned[other] = wanted
                waiting.append(other)
            elif turned[other] != wanted:
                return False
    return True


def _whole(adj: list[set[int]]) -> bool:
    seen, waiting = {0}, [0]
    while waiting:
        new = adj[waiting.pop()] - seen
        seen |= new
        waiting += new
    return len(seen) == len(adj)


def _way_round(adj: list[set[int]], beside: list[dict[int, list[int]]], alike: bool) -> int:
    def across(node: int, one: int) -> int:
        return next(iter(adj[node] - {one, *beside[node][one]}))

    def corner(node: int, one: int, other: int) -> int:
        return next(iter((adj[one] & adj[other]) - {node} & {w for w in adj[one] if node in beside[one] and w in beside[one][node]}))

    best = len(adj)
    for begin in range(1 if alike else len(adj)):
        right = next(iter(adj[begin]))
        up = beside[begin][right][0]
        seen = {(0, 0)}
        waiting = deque([(0, 0, begin, right, up, 0)])
        while waiting:
            x, y, node, right, up, steps = waiting.popleft()
            if steps + 1 >= best:
                break
            left, down = across(node, right), across(node, up)
            for dx, dy, to, ahead_right, ahead_up in ((1, 0, right, None, corner(node, right, up)), (-1, 0, left, node, corner(node, left, up)), (0, 1, up, corner(node, up, right), None), (0, -1, down, corner(node, down, right), node)):
                if (x + dx, y + dy) in seen:
                    continue
                seen.add((x + dx, y + dy))
                ahead_right = across(to, node) if ahead_right is None else ahead_right
                ahead_up = across(to, node) if ahead_up is None else ahead_up
                waiting.append((x + dx, y + dy, to, ahead_right, ahead_up, steps + 1))
                if to == begin:
                    best = min(best, steps + 1)
    return best


def read(n: int, edges) -> dict | None:
    adj: list[set[int]] = [set() for _ in range(int(n))]
    for u, v in edges:
        adj[int(u)].add(int(v))
        adj[int(v)].add(int(u))
    degrees = {len(near) for near in adj}
    if n < 4 or min(degrees) < 3 or not _whole(adj):
        return None
    for kind in (SQUARES, TRIANGLES):
        faces = _faces(adj, kind)
        beside = _rings(int(n), adj, faces) if faces else None
        if beside is None:
            continue
        links = sum(len(near) for near in adj) // 2
        euler, same = int(n) - links + len(faces), _left_stays_left(faces)
        flat = degrees == {FLAT_DEGREE[kind]}
        width = _way_round(adj, beside, same) if flat and kind == SQUARES else None
        length = None if width is None else n / width
        return {"contract": CONTRACT, "dimension": 2, "faces": kind, "euler": euler, "left_stays_left": same, "name": NAMES.get((euler, same), f"closed sheet of Euler number {euler}"), "flat": flat,
                "width": width, "length": None if length is None else round(length, 2), "long": None if length is None else bool(length / width > LONG_FROM)}
    return None


def pieces(n: int, edges) -> list[dict]:
    adj: list[set[int]] = [set() for _ in range(int(n))]
    for u, v in edges:
        adj[int(u)].add(int(v))
        adj[int(v)].add(int(u))
    seen: set[int] = set()
    out = []
    for begin in range(int(n)):
        if begin in seen:
            continue
        piece, waiting = [begin], [begin]
        seen.add(begin)
        while waiting:
            new = adj[waiting.pop()] - seen
            seen |= new
            piece += sorted(new)
            waiting += new
        name = {node: at for at, node in enumerate(piece)}
        out.append({"nodes": len(piece), "sheet": read(len(piece), [(name[u], name[v]) for u in piece for v in adj[u] if u < v])})
    return sorted(out, key=lambda one: -one["nodes"])


def words(found: dict | None) -> str:
    if found is None:
        return "no closed sheet"
    size = "" if found["width"] is None else f", {found['width']} steps round and {found['length']:g} long"
    return f"a closed sheet of {found['faces']}: a {found['name']}{size}"


__all__ = ["CONTRACT", "FLAT_DEGREE", "LONG_FROM", "NAMES", "SAID", "SQUARES", "TRIANGLES", "pieces", "read", "words"]
