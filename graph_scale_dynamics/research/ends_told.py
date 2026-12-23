from __future__ import annotations

import collections
import math

from graph_scale_dynamics.observability.conditions import ORDER
from graph_scale_dynamics.research import class_limits as CL
from graph_scale_dynamics.research import degree_screen as DS
from graph_scale_dynamics.research import frozen_paper as FP
from graph_scale_dynamics.research import knots

CONTRACT = "gsd-ends-told-2"
NEAREST, SOFT, SURE = 9, 0.5, 0.9
STAYS, STAYS_EMPTY = "kept", "empty"
SIGN = 1e-9
RANK = {CL.EMPTIES: 0, CL.PIECES: 1, CL.STRINGS: 2, CL.WEB: 3, CL.AT_CAP: 4}
SHAPES = ("triangle_count", "square_count", "induced_square_count", "triangle_edge_overlap", "square_edge_overlap", "degree_neighbor_gradient", "wedge_count")
STEPS, BESIDE, MOVES = (1.0, 2.0), (0.5, 1.0), (2.0, 2.0)
OF_RANK, OF_LEAST, OF_COLD, OF_HEAT, OF_SHAPE, OF_KNOT = 2.0, 2.0, 6.0, 2.8, 1.0, 2.0
FIRST_MOVES = (FP.ADD, FP.DELETE, FP.SWAP)
SAID = (f"told from the law alone, before it runs. At zero temperature a start every single move of which costs energy stays as it is. For every other start the "
        f"{NEAREST} classed laws nearest to it on paper are looked up, by what one link more or less costs a node, by the cheapest move from that start, by the "
        "temperature, by which shapes its terms cost or pay for and by whether a small knot of links stands by itself, and the word most of them ended as is told, with their share. It decides nothing")


def signed(value: float, sign: float, size: float) -> list[float]:
    return [math.copysign(sign, value) if abs(value) > SIGN else 0.0, size * max(-1.0, min(1.0, value))]


def on_paper(spec: dict) -> dict:
    held, by_degree = CL.weights(spec), CL._by_degree(spec)
    energy = [CL.worth(held, [row[d] for row in by_degree]) for d in range(CL.CAP + 1)]
    table = {name: CL.rows_of(spec, name) for name in CL.starts()}
    costs = {name: [(kind, CL.worth(held, counts)) for kind, counts in rows] for name, rows in table.items() if not isinstance(rows, str)}
    cheapest = {name: {kind: min(cost for other, cost in found if other == kind) for kind in {kind for kind, _cost in found}} for name, found in costs.items()}
    scale = max(abs(b - a) for a, b in zip(energy[:12], energy[1:13], strict=True)) or max(
        (abs(cost) for found in cheapest.values() for cost in found.values()), default=0.0) or 1.0
    least = CL.least_degree(spec) if DS.node_terms(spec) else None
    at, cold = least or 0, FP.zero_temperature(spec)
    beta = float((spec.get("dynamics") or {}).get("beta") or 0.0)
    shared = [part for d in (0, 1, 2) for part in signed((energy[d + 1] - energy[d]) / scale, *STEPS)]
    for d in (at - 1, at + 1):
        shared += signed((energy[d] - energy[at]) / scale if 0 <= d <= CL.CAP else 1.0, *BESIDE)
    shared += [OF_RANK * (RANK[CL.ends_at(least)] if least is not None else 0), OF_LEAST * math.log1p(at), OF_COLD * cold, 0.0 if cold else OF_HEAT * math.log1p(beta * scale)]
    signs: dict[str, float] = collections.defaultdict(float)
    for term, weight in zip(spec["terms"], held, strict=True):
        signs[term["op"]] += weight
    shared += [OF_SHAPE * ((signs[op] > 0) - (signs[op] < 0)) for op in SHAPES]
    shared.append(OF_KNOT * (knots.size_of(spec) == knots.SMALL))
    return {"locked": CL.locked(held, table) if cold else [], "of_law": [round(part, 3) for part in shared],
            "of_start": {name: [round(part, 3) for kind in FIRST_MOVES for part in signed(costs.get(kind, 0.0) / scale, *MOVES)] for name, costs in sorted(cheapest.items())}}


def place(one: dict, name: str) -> list[float]:
    return list(one["of_law"]) + (list(one["of_start"].get(name) or []) or [0.0] * (2 * len(FIRST_MOVES)))


def terms_named(spec: dict) -> tuple[str, ...]:
    return tuple(sorted({str(term["op"]) for term in spec.get("terms") or []}))


def row(law: str, spec: dict, words: dict) -> dict:
    return {"law": str(law), "terms": list(terms_named(spec)), "words": dict(words), **on_paper(spec)}


def index(rows: list[dict]) -> dict:
    import numpy as np
    out = {"laws": [one["law"] for one in rows], "terms": np.array(["+".join(one["terms"]) for one in rows]), "starts": {}}
    for name in ORDER:
        free = np.array([name not in one["locked"] and bool(one["words"].get(name)) for one in rows], dtype=bool)
        out["starts"][name] = (np.array([place(one, name) for one in rows], dtype=float), [one["words"].get(name) for one in rows], free)
    return out


def told(one: dict, held: dict, *, other_terms: bool = False) -> dict[str, dict]:
    import numpy as np
    out = {}
    mine = np.array([law == one["law"] for law in held["laws"]], dtype=bool)
    if other_terms:
        mine = mine | (held["terms"] == "+".join(one["terms"]))
    for name in ORDER:
        if name in one["locked"]:
            out[name] = {"word": STAYS_EMPTY if name == FP.EMPTY else STAYS, "share": 1.0, "certain": True}
            continue
        at, words, free = held["starts"][name]
        use = np.flatnonzero(free & ~mine)
        if len(use) < NEAREST:
            continue
        far = np.sqrt(((at[use] - np.array(place(one, name))) ** 2).sum(axis=1))
        near = np.argsort(far, kind="stable")[:NEAREST]
        votes: dict[str, float] = collections.defaultdict(float)
        for i in near:
            votes[words[use[i]]] += 1.0 / (float(far[i]) + SOFT)
        word = min(votes, key=lambda said: (-votes[said], said))
        out[name] = {"word": word, "share": round(votes[word] / sum(votes.values()), 3), "certain": False,
                     "laws": [[held["laws"][use[i]], words[use[i]]] for i in near]}
    return out


def tally() -> dict:
    return {"laws": 0, "all": 0, "starts": {name: {"told": 0, "right": 0, "certain": 0, "certain_right": 0, "sure": 0, "sure_right": 0} for name in ORDER}}


def judge(count: dict, said: dict[str, dict], words: dict) -> list[str]:
    wrong = []
    for name, found in said.items():
        if not words.get(name):
            continue
        cell, right = count["starts"][name], found["word"] == words[name]
        cell["told"] += 1
        cell["right"] += right
        for key, holds in (("certain", found["certain"]), ("sure", not found["certain"] and found["share"] >= SURE)):
            if holds:
                cell[key] += 1
                cell[f"{key}_right"] += right
        if not right:
            wrong.append(name)
    count["laws"] += 1
    count["all"] += not wrong and all(name in said for name in words)
    return wrong


def commonest(rows: list[dict]) -> dict[str, dict]:
    out = {}
    for name in ORDER:
        words = collections.Counter(one["words"][name] for one in rows if one["words"].get(name))
        if words:
            word, count = min(words.items(), key=lambda found: (-found[1], found[0]))
            out[name] = {"word": word, "share": round(count / sum(words.values()), 3)}
    return out


def tested(rows: list[dict], held: dict, most: int = 1000) -> dict:
    count, asked = tally(), rows if len(rows) <= most else [rows[i * len(rows) // most] for i in range(most)]
    for one in asked:
        judge(count, told(one, held, other_terms=True), one["words"])
    return dict(count, commonest=commonest(rows))


__all__ = ["CONTRACT", "NEAREST", "SAID", "SURE", "commonest", "index", "judge", "on_paper", "place", "row", "tally", "terms_named", "tested", "told"]
