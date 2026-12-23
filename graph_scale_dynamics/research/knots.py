from __future__ import annotations

import itertools
from functools import lru_cache

from graph_scale_dynamics.research import class_limits as CL
from graph_scale_dynamics.research import frozen_paper as FP

CONTRACT = "gsd-knots-1"
LINKS, NODES = 4, 12
NONE, SMALL, LARGER = "none", "small", "larger"
SAID = ("a knot is a small graph of its own among nodes with no link. It stands where, at zero temperature, taking away any one of its links costs energy: then no single move of the law undoes it. "
        f"Every knot of up to {LINKS} links is tried, and cliques and pairs of sides of up to {NODES} nodes")


def _alike(edges: tuple[tuple[int, int], ...]) -> tuple:
    nodes = sorted({node for edge in edges for node in edge})
    best = None
    for order in itertools.permutations(range(len(nodes))):
        to = dict(zip(nodes, order, strict=True))
        found = tuple(sorted((min(to[u], to[v]), max(to[u], to[v])) for u, v in edges))
        best = found if best is None or found < best else best
    return best


@lru_cache(maxsize=1)
def small() -> tuple[tuple[tuple[int, int], ...], ...]:
    held, out = {((0, 1),)}, [((0, 1),)]
    for _more in range(LINKS - 1):
        grown = set()
        for edges in held:
            count = 1 + max(node for edge in edges for node in edge)
            for u in range(count):
                for v in range(u + 1, count + 1):
                    if (u, v) not in edges:
                        grown.add(_alike((*edges, (u, v))))
        held = grown
        out += sorted(grown)
    return tuple(out)


@lru_cache(maxsize=1)
def large() -> dict[str, tuple[tuple[int, int], ...]]:
    out = {f"a clique of {m}": tuple(itertools.combinations(range(m), 2)) for m in range(4, NODES + 1)}
    for a in range(2, NODES // 2 + 1):
        for b in range(max(a, 3), NODES - a + 1):
            out[f"sides of {a} and {b}"] = tuple((i, a + j) for i in range(a) for j in range(b))
    out.update({f"a star of {m}": tuple((0, i) for i in range(1, m + 1)) for m in range(5, NODES)})
    out.update({f"a ring of {m}": tuple((i, (i + 1) % m) for i in range(m)) for m in (5, 6)})
    return out


def name_of(edges: tuple[tuple[int, int], ...]) -> str:
    degree: dict[int, int] = {}
    for edge in edges:
        for node in edge:
            degree[node] = degree.get(node, 0) + 1
    shape = tuple(sorted(degree.values()))
    return {(1, 1): "a link", (1, 1, 2): "a path of two links", (2, 2, 2): "a triangle", (1, 1, 1, 3): "a star of three", (1, 1, 2, 2): "a path of three links", (2, 2, 2, 2): "a ring of four",
            (1, 1, 1, 1, 4): "a star of four", (1, 1, 2, 2, 2): "a path of four links", (1, 1, 1, 2, 3): "a fork", (1, 2, 2, 3): "a triangle with a tail"}[shape]


@lru_cache(maxsize=256)
def losses(edges: tuple[tuple[int, int], ...]) -> tuple[tuple[tuple[float, ...], int, int], ...]:
    count = 1 + max(node for edge in edges for node in edge)
    state = FP.state_of(list(edges), count)
    out = set()
    for u, v in edges:
        found = state.op_deltas(u, v, False)
        out.add((tuple(float(found[op]) for op in FP.COUNTS), *sorted((len(state.adj[u]), len(state.adj[v])))))
    return tuple(sorted(out))


def rows(spec: dict, edges: tuple[tuple[int, int], ...]) -> list[tuple[float, ...]] | None:
    from graph_scale_dynamics.engine.engine import _NODE_FUNCTIONALS as AT_A_NODE
    terms = [(term["op"], int((term.get("params") or {}).get("k") or 0)) for term in spec["terms"]]
    if any(op not in AT_A_NODE and op not in FP.COUNTS for op, _k in terms):
        return None
    out = []
    for counts, one, two in losses(edges):
        held = dict(zip(FP.COUNTS, counts, strict=True))
        out.append(tuple(float(sum(AT_A_NODE[op](degree - 1, k) - AT_A_NODE[op](degree, k) for degree in (one, two))) if op in AT_A_NODE else held[op] for op, k in terms))
    return out


def stands(spec: dict, edges: tuple[tuple[int, int], ...], held: list[float] | None = None) -> bool:
    found, held = rows(spec, edges), CL.weights(spec) if held is None else held
    return found is not None and all(CL.worth(held, counts) > FP.EDGE_OF_ZERO * sum(abs(weight * count) for weight, count in zip(held, counts, strict=True)) for counts in found)


def smallest(spec: dict) -> dict | None:
    held = CL.weights(spec)
    for edges in small():
        if stands(spec, edges, held):
            return {"size": SMALL, "knot": name_of(edges), "while": [CL.in_words(spec, counts) for counts in rows(spec, edges) or []]}
    for name, edges in large().items():
        if stands(spec, edges, held):
            return {"size": LARGER, "knot": name, "while": [CL.in_words(spec, counts) for counts in rows(spec, edges) or []]}
    return None


def size_of(spec: dict) -> str:
    found = smallest(spec)
    return NONE if found is None else str(found["size"])


__all__ = ["CONTRACT", "LARGER", "LINKS", "NODES", "NONE", "SAID", "SMALL", "large", "losses", "name_of", "rows", "size_of", "small", "smallest", "stands"]
