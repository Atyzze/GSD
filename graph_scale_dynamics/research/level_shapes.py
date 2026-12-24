from __future__ import annotations

import time
from collections import deque

import numpy as np

from graph_scale_dynamics.research import quiet_moves as Q

CONTRACT = "gsd-level-shapes-1"
LARGEST = 1024
MOST, SECONDS = 2000, 60.0
ROUNDS = 4
SAME = 1e-9
SAID = ("a run at zero temperature that still takes moves, none of which changes its energy, is a run going round: from its graph every such move is made, and from what comes of it every such move again, a graph counted once for "
        "its shape, whichever node carries which name. Where every shape is seen and none has a move down, nothing the run is measured by can change any more but among those shapes: it is over. A shape is told by its links and by how many "
        "ways of two and three steps lead from each node to each other, refined four times; two graphs alike in all of that are taken to be one, which is no proof that they are")


def covers(spec: dict, n: int) -> bool:
    return bool((spec.get("dynamics") or {}).get("zero_temperature")) and int(n) <= LARGEST and Q.covers(spec)


def _mixed(x: np.ndarray) -> np.ndarray:
    x = (x ^ (x >> np.uint64(31))) * np.uint64(0x9E3779B97F4A7C15)
    return x ^ (x >> np.uint64(29))


def shape(n: int, edges) -> int:
    linked = np.zeros((int(n), int(n)))
    pairs = np.array(sorted(tuple(sorted(map(int, pair))) for pair in edges), dtype=np.int64).reshape(-1, 2)
    linked[pairs[:, 0], pairs[:, 1]] = linked[pairs[:, 1], pairs[:, 0]] = 1.0
    two = linked @ linked
    ways = [np.rint(held).astype(np.uint64) for held in (linked, two, two @ linked, np.eye(int(n)))]
    colour = np.zeros(int(n), dtype=np.uint64)
    with np.errstate(over="ignore"):
        between = _mixed(sum(held * np.uint64(prime) for held, prime in zip(ways, (1000003, 7919, 104729, 15485863), strict=True)))
        for _ in range(ROUNDS):
            colour = _mixed(_mixed(between + _mixed(colour)[None, :] * np.uint64(5)).sum(1) + colour * np.uint64(7))
        return int(_mixed(colour).sum())


def made(edges: frozenset, move: dict) -> frozenset:
    if "toggle" in move:
        return edges ^ {tuple(sorted(move["toggle"]))}
    return edges - {tuple(sorted(pair)) for pair in move["off"]} | {tuple(sorted(pair)) for pair in move["on"]}


def reached(spec: dict, n: int, edges, *, most: int = MOST, seconds: float = SECONDS) -> dict:
    if not covers(spec, n):
        raise ValueError(f"the shapes of one level are read at zero temperature, to N={LARGEST:,}, for the terms the quiet moves count")
    begun, start = time.monotonic(), frozenset(tuple(sorted(map(int, pair))) for pair in edges)
    seen, waiting, moves = {shape(n, start)}, deque([(start, 0)]), 0
    while waiting:
        held, steps = waiting.popleft()
        for move in Q.moves(spec, n, sorted(held)):
            moves += 1
            if move["change"] < -SAME:
                return {"contract": CONTRACT, "shapes": len(seen), "all_seen": False, "way_down": float(move["change"]), "steps": steps + 1, "moves": moves}
            after = made(held, move)
            name = shape(n, after)
            if name not in seen:
                seen.add(name)
                waiting.append((after, steps + 1))
            if len(seen) > most or time.monotonic() - begun > seconds:
                return {"contract": CONTRACT, "shapes": len(seen), "all_seen": False, "way_down": None, "steps": None, "moves": moves}
    return {"contract": CONTRACT, "shapes": len(seen), "all_seen": True, "way_down": None, "steps": None, "moves": moves}


def is_over(found: dict) -> bool:
    return bool(found["all_seen"]) and found["way_down"] is None


__all__ = ["CONTRACT", "LARGEST", "MOST", "SAID", "covers", "is_over", "made", "reached", "shape"]
