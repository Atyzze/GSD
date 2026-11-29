from __future__ import annotations

from collections import deque

CONTRACT = "gsd-frozen-on-paper-1"
DEFAULT_N = 1024
NEAR_STEPS = 4
DELETE, ADD, SWAP = "delete", "add", "swap"
KINDS = (DELETE, ADD, SWAP)
NOT_AT_ZERO = "a finite temperature: a move that raises the energy is taken at a rate, so no face bounds the lattice"


def zero_temperature(spec: dict | None) -> bool:
    return bool(((spec or {}).get("dynamics") or {}).get("zero_temperature"))


def swap_share(spec: dict | None) -> float:
    return float((((spec or {}).get("dynamics") or {}).get("move_mix") or {}).get("swap") or 0.0)


def lattice_edges(name: str, n: int) -> list[tuple[int, int]]:
    from graph_scale_dynamics.measurements import starts
    start = starts.named(name)
    if start is None or start.kind != starts.LATTICE:
        raise ValueError(f"{name!r} is no lattice start")
    edges = start.edges(int(n))
    if edges is None:
        raise ValueError(f"the {name} start is not built at N={int(n):,}")
    return [(int(u), int(v)) for u, v in edges]


def lattice_state(spec: dict, edges: list[tuple[int, int]], n: int):
    from graph_scale_dynamics.engine import engine as E
    _node_terms, energy, apply_edge = E._energy_model(spec, int(n))
    state = E.GraphState(int(n))
    state.require_ops({term["op"] for term in spec["terms"]})
    for u, v in edges:
        deltas, delta_h = apply_edge(state, u, v, True, energy)
        state.apply(u, v, True, deltas)
        energy += delta_h
    return state, apply_edge


def steps_from(adj, sources, most: int) -> dict[int, int]:
    found = {int(s): 0 for s in sources}
    queue = deque(found)
    while queue:
        node = queue.popleft()
        if found[node] >= most:
            continue
        for other in adj[node]:
            if other not in found:
                found[other] = found[node] + 1
                queue.append(other)
    return found


def farthest_from(adj, source: int) -> int:
    found = steps_from(adj, [source], len(adj))
    return max(found, key=lambda node: (found[node], node))


def toggles(state, apply_edge, origin: int = 0) -> dict[str, list[float]]:
    out: dict[str, list[float]] = {DELETE: [], ADD: []}
    near = set(state.adj[origin])
    for other in range(len(state.adj)):
        if other == origin:
            continue
        adding = other not in near
        _deltas, delta_h = apply_edge(state, origin, other, adding, 0.0)
        out[ADD if adding else DELETE].append(float(delta_h))
    return out


def _swap_change(state, apply_edge, terms: list, e1, e2, n1, n2) -> float:
    from graph_scale_dynamics.engine import engine as E
    moved = []
    for (u, v), adding in ((e1, False), (e2, False), (n1, True), (n2, True)):
        deltas, _delta_h = apply_edge(state, u, v, adding, 0.0)
        state.apply(u, v, adding, deltas)
        moved.append(deltas)
    change = E.swap_change(terms, moved)
    for (u, v), adding in ((n2, False), (n1, False), (e2, True), (e1, True)):
        deltas, _delta_h = apply_edge(state, u, v, adding, 0.0)
        state.apply(u, v, adding, deltas)
    return float(change)


def swaps(spec: dict, state, apply_edge, n: int, origin: int = 0, near_steps: int = NEAR_STEPS) -> list[float]:
    from graph_scale_dynamics.dsl.dsl import coefficient
    from graph_scale_dynamics.engine.engine import NODE_OPS
    terms = [(term["op"], coefficient(term, int(n))) for term in spec["terms"] if term["op"] not in NODE_OPS]
    firsts = [(origin, b) for b in sorted(state.adj[origin])]
    ends = {origin} | set(state.adj[origin])
    near = steps_from(state.adj, ends, near_steps)
    seconds = {(min(c, d), max(c, d)) for c in near for d in state.adj[c] if d in near}
    far = farthest_from(state.adj, origin)
    seconds.add((min(far, min(state.adj[far])), max(far, min(state.adj[far]))))
    out = []
    for a, b in firsts:
        for c, d in sorted(seconds):
            if len({a, b, c, d}) != 4:
                continue
            for n1, n2 in (((a, c), (b, d)), ((a, d), (b, c))):
                if n1[1] in state.adj[n1[0]] or n2[1] in state.adj[n2[0]]:
                    continue
                out.append(_swap_change(state, apply_edge, terms, (a, b), (c, d), n1, n2))
    return out


def _told(changes: list[float]) -> dict:
    return {"moves": len(changes), "least": min(changes) if changes else None,
            "not_rising": sum(1 for change in changes if change <= 0.0)}


def reading(spec: dict, name: str, n: int = DEFAULT_N, *, origin: int = 0, edges: list | None = None,
            whole: bool = True) -> dict:
    edges = lattice_edges(name, n) if edges is None else edges
    state, apply_edge = lattice_state(spec, edges, n)
    found = toggles(state, apply_edge, origin)
    moves = {DELETE: _told(found[DELETE]), ADD: _told(found[ADD])}
    taken = any(entry["not_rising"] for entry in moves.values())
    if swap_share(spec) > 0.0 and (whole or not taken):
        moves[SWAP] = _told(swaps(spec, state, apply_edge, n, origin))
    least = min(entry["least"] for entry in moves.values() if entry["least"] is not None)
    first = min((kind for kind in KINDS if kind in moves and moves[kind]["least"] is not None),
                key=lambda kind: (moves[kind]["least"], KINDS.index(kind)))
    cold = zero_temperature(spec)
    return {"contract": CONTRACT, "start": name, "n": int(n), "zero_temperature": cold, "moves": moves, "least": least,
            "by": first, "untouched": bool(least > 0.0) if cold else None,
            "why": (NOT_AT_ZERO if not cold else
                    f"every single move raises the energy, the least by {least:.4g} (a {first})" if least > 0.0 else
                    f"a {first} does not raise the energy ({least:.4g}): it is taken")}


def untouched(spec: dict, name: str, n: int = DEFAULT_N) -> bool | None:
    return reading(spec, name, n, whole=False)["untouched"]


def stepped(spec: dict, path: tuple, share: float) -> dict:
    from copy import deepcopy
    from graph_scale_dynamics.research import perturb as P
    child = deepcopy(spec)
    P._set(child, path, float(f"{P.value_of(spec, path) * (1.0 + float(share)):.12g}"))
    return child


__all__ = ["ADD", "CONTRACT", "DEFAULT_N", "DELETE", "KINDS", "NEAR_STEPS", "NOT_AT_ZERO", "SWAP", "farthest_from",
           "lattice_edges", "lattice_state", "reading", "stepped", "steps_from", "swap_share", "swaps", "toggles",
           "untouched", "zero_temperature"]
