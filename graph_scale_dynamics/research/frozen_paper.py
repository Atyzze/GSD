from __future__ import annotations

import json
import math
from collections import deque
from functools import lru_cache

CONTRACT = "gsd-frozen-on-paper-2"
TABLE = "moves_of_the_starts.json"
TABLE_CONTRACT = "gsd-moves-of-the-starts-1"
DEFAULT_N = 1024
NEAR_STEPS = 3
WORKED_OUT_TO = 4096
EDGE_OF_ZERO = 1e-9
EMPTY, RANDOM = "empty", "given"
DELETE, ADD, SWAP = "delete", "add", "swap"
KINDS = (DELETE, ADD, SWAP)
COUNTS = ("edge_count", "degree_square_sum", "wedge_count", "triangle_count", "triangle_edge_overlap", "square_count", "square_edge_overlap",
          "induced_square_count", "degree_neighbor_gradient")
CANNOT, TAKEN, ON_THE_EDGE, HEAT, UNLIKE, NO_COUNT, NO_SIZE = ("cannot move", "a move is taken", "on the edge of zero", "a finite temperature",
                                                                "its nodes differ", "a term with no count here", "a size with no list")
REASONS = {CANNOT: "every move raises the energy, and at zero temperature none that does is taken: the run ends as it began",
           TAKEN: "a move that does not raise the energy exists, and is taken when it is drawn",
           ON_THE_EDGE: "the least change is zero to rounding: the paper does not say on which side the engine's sum falls",
           HEAT: "a finite temperature: a move that raises the energy is taken at a rate, so no face bounds the start",
           UNLIKE: "the random start's nodes differ, so no short list of moves stands for all of them",
           NO_COUNT: "the law holds a term whose change this list does not count",
           NO_SIZE: "this start's moves are not listed or worked out at this size"}
NOT_AT_ZERO = REASONS[HEAT]


def an(kind: str) -> str:
    return f"{'an' if kind == ADD else 'a'} {kind}"


def zero_temperature(spec: dict | None) -> bool:
    return bool(((spec or {}).get("dynamics") or {}).get("zero_temperature"))


def swap_share(spec: dict | None) -> float:
    return float((((spec or {}).get("dynamics") or {}).get("move_mix") or {}).get("swap") or 0.0)


def edges_of(name: str, n: int) -> list[tuple[int, int]]:
    from graph_scale_dynamics.measurements import starts
    if name == EMPTY:
        return []
    start = starts.named(name)
    if start is None or start.kind != starts.LATTICE:
        raise ValueError(f"{name!r} is no lattice start")
    edges = start.edges(int(n))
    if edges is None:
        raise ValueError(f"the {name} start is not built at N={int(n):,}")
    return [(int(u), int(v)) for u, v in edges]


def state_of(edges: list[tuple[int, int]], n: int):
    from graph_scale_dynamics.engine import engine as E
    state = E.GraphState(int(n))
    state.require_ops(set(COUNTS))
    for u, v in edges:
        state.apply(u, v, True, state.op_deltas(u, v, True))
    return state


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


def toggles(state, origin: int = 0) -> dict[str, set[tuple[int, ...]]]:
    out: dict[str, set[tuple[int, ...]]] = {DELETE: set(), ADD: set()}
    for other in range(len(state.adj)):
        if other != origin:
            adding = other not in state.adj[origin]
            deltas = state.op_deltas(origin, other, adding)
            out[ADD if adding else DELETE].add(tuple(int(deltas[op]) for op in COUNTS))
    return out


def _swapped(state, e1, e2, n1, n2) -> tuple[int, ...]:
    total = [0] * len(COUNTS)
    for (u, v), adding in ((e1, False), (e2, False), (n1, True), (n2, True)):
        deltas = state.op_deltas(u, v, adding)
        state.apply(u, v, adding, deltas)
        total = [sum_ + int(deltas[op]) for sum_, op in zip(total, COUNTS, strict=True)]
    for (u, v), adding in ((n2, False), (n1, False), (e2, True), (e1, True)):
        state.apply(u, v, adding, state.op_deltas(u, v, adding))
    return tuple(total)


def swaps(state, origin: int = 0, near_steps: int | None = NEAR_STEPS) -> set[tuple[int, ...]]:
    adj = state.adj
    if near_steps is None:
        seconds = {(u, v) for u in range(len(adj)) for v in adj[u] if u < v}
    else:
        near = steps_from(adj, {origin} | set(adj[origin]), near_steps)
        far = farthest_from(adj, origin)
        seconds = {(min(c, d), max(c, d)) for c in near for d in adj[c] if d in near} | {(min(far, d), max(far, d)) for d in adj[far]}
    out = set()
    for b in sorted(adj[origin]):
        for c, d in sorted(seconds):
            if len({origin, b, c, d}) != 4:
                continue
            for n1, n2 in (((origin, c), (b, d)), ((origin, d), (b, c))):
                if n1[1] not in adj[n1[0]] and n2[1] not in adj[n2[0]]:
                    out.add(_swapped(state, (origin, b), (c, d), n1, n2))
    return out


def worked_out(name: str, n: int, *, near_steps: int | None = NEAR_STEPS) -> dict:
    state = state_of(edges_of(name, n), n)
    found = dict(toggles(state), **{SWAP: swaps(state, near_steps=near_steps) if state.adj[0] else set()})
    return {"degree": len(state.adj[0]), **{kind: [list(row) for row in sorted(found[kind])] for kind in KINDS}}


@lru_cache(maxsize=1)
def table() -> dict:
    from graph_scale_dynamics.resources import committed
    path = committed.path(TABLE)
    held = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    return held if held.get("contract") == TABLE_CONTRACT and tuple(held.get("counts") or ()) == COUNTS else {"starts": {}}


@lru_cache(maxsize=256)
def moves_of(name: str, n: int) -> dict | None:
    listed = (table()["starts"].get(name) or {}).get("sizes") or {}
    if str(int(n)) in listed:
        return listed[str(int(n))]
    settled = (table()["starts"].get(name) or {}).get("settled_from")
    if settled is not None and int(n) >= int(settled):
        return listed[str(settled)]
    return worked_out(name, int(n)) if int(n) <= WORKED_OUT_TO else None


def changes(spec: dict, name: str, n: int, *, swapping: bool = True) -> dict[str, list[tuple[float, float]]] | str:
    from graph_scale_dynamics.dsl.dsl import coefficient
    from graph_scale_dynamics.engine.engine import _NODE_FUNCTIONALS as AT_A_NODE
    held = moves_of(name, n)
    if held is None:
        return NO_SIZE
    terms = [(term["op"], coefficient(term, int(n)), int((term.get("params") or {}).get("k") or 0)) for term in spec["terms"]]
    if any(op not in AT_A_NODE and op not in COUNTS for op, _c, _k in terms):
        return NO_COUNT
    degree, step = int(held["degree"]), {DELETE: -1, ADD: 1, SWAP: 0}
    out = {}
    for kind in KINDS if swapping and swap_share(spec) > 0.0 else (DELETE, ADD):
        rows = []
        for row in held[kind]:
            counted = dict(zip(COUNTS, row, strict=True))
            parts = [c * (2 * (AT_A_NODE[op](degree + step[kind], k) - AT_A_NODE[op](degree, k)) if op in AT_A_NODE else counted[op]) for op, c, k in terms]
            rows.append((math.fsum(parts), math.fsum(abs(part) for part in parts)))
        if rows:
            out[kind] = rows
    return out


def side_of_zero(change: float, size: float) -> int:
    from graph_scale_dynamics.engine.engine import EXACT_ZERO_SHARE
    return -1 if change <= EXACT_ZERO_SHARE * size else 1 if change > EDGE_OF_ZERO * size else 0


def _told(rows: list[tuple[float, float]]) -> dict:
    return {"moves": len(rows), "least": min(change for change, _size in rows), "not_rising": sum(1 for row in rows if side_of_zero(*row) < 0)}


def reading(spec: dict, name: str, n: int = DEFAULT_N) -> dict:
    out = {"contract": CONTRACT, "start": name, "n": int(n), "zero_temperature": zero_temperature(spec), "moves": {}, "least": None, "by": None, "untouched": None}
    found = UNLIKE if name == RANDOM else changes(spec, name, int(n))
    if isinstance(found, str):
        return dict(out, reason=found, why=REASONS[found])
    moves = {kind: _told(rows) for kind, rows in found.items()}
    by = min(moves, key=lambda kind: (moves[kind]["least"], KINDS.index(kind)))
    out.update(moves=moves, least=moves[by]["least"], by=by)
    if not out["zero_temperature"]:
        return dict(out, reason=HEAT, why=REASONS[HEAT])
    sides = {side_of_zero(*row) for rows in found.values() for row in rows}
    if -1 in sides:
        return dict(out, untouched=False, reason=TAKEN, why=f"{an(by)} does not raise the energy ({out['least']:.4g}): it is taken")
    if 0 in sides:
        return dict(out, reason=ON_THE_EDGE, why=REASONS[ON_THE_EDGE])
    return dict(out, untouched=True, reason=CANNOT, why=f"every single move raises the energy, the least by {out['least']:.4g} ({an(by)})")


def untouched(spec: dict, name: str, n: int = DEFAULT_N) -> bool | None:
    return reading(spec, name, n)["untouched"]


def odds(spec: dict, name: str, n: int, moves: int) -> float | None:
    found = UNLIKE if name == RANDOM else changes(spec, name, int(n))
    dynamics = spec.get("dynamics") or {}
    if isinstance(found, str) or zero_temperature(spec) or dynamics.get("cooling"):
        return None
    beta, mix, edges = float(dynamics["beta"]), dynamics.get("move_mix") or {}, int(n) * int(moves_of(name, n)["degree"]) // 2
    pairs, add, delete = int(n) * (int(n) - 1) // 2, float(mix.get("add") or 0.0), float(mix.get("delete") or 0.0)
    more = {ADD: math.log(max(1.0, delete * (pairs - edges) / (add * (edges + 1)))) if add > 0 else 0.0,
            DELETE: math.log(max(1.0, add * edges / (delete * (pairs - edges + 1)))) if delete > 0 else 0.0, SWAP: 0.0}
    most = max(more[kind] - beta * min(change for change, _size in rows) for kind, rows in found.items())
    return min(0.0, (math.log(max(1, int(moves))) + most) / math.log(10.0))


def stepped(spec: dict, path: tuple, share: float) -> dict:
    from copy import deepcopy
    from graph_scale_dynamics.research import perturb as P
    child = deepcopy(spec)
    P._set(child, path, float(f"{P.value_of(spec, path) * (1.0 + float(share)):.12g}"))
    return child


__all__ = ["ADD", "CANNOT", "CONTRACT", "COUNTS", "DEFAULT_N", "DELETE", "EMPTY", "HEAT", "KINDS", "NEAR_STEPS", "NOT_AT_ZERO", "NO_COUNT", "NO_SIZE", "ON_THE_EDGE",
           "RANDOM", "REASONS", "SWAP", "TABLE", "TABLE_CONTRACT", "TAKEN", "UNLIKE", "changes", "edges_of", "farthest_from", "moves_of", "odds", "reading", "side_of_zero",
           "state_of", "stepped", "steps_from", "swap_share", "swaps", "toggles", "untouched", "worked_out", "zero_temperature"]
