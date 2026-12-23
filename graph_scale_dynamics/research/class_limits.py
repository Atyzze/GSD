from __future__ import annotations

import math
from functools import lru_cache

from graph_scale_dynamics.research import degree_screen as DS
from graph_scale_dynamics.research import frozen_paper as FP
from graph_scale_dynamics.research import lattice_locks as LL

CONTRACT = "gsd-class-limits-1"
AT_N = 4096
CAP = 32
MOVES = 10 ** 8
LEAVES, ENTERS = "is taken apart", "is locked"
EMPTIES, PIECES, STRINGS, WEB, AT_CAP = "empties", "ends in pieces", "ends in strings", "ends as a web", "hits the cap"
RULE = ("a start is locked where every single move from it raises the energy, and each move's rise is a sum of the weights, so the edge of a lock in one weight is "
        "where the first of those sums is zero: worked out, not run. What a free start comes to is told from the degree at which a node's energy is least")


@lru_cache(maxsize=4096)
def _alone(op: str, k: int, name: str, n: int) -> tuple | str:
    found = FP.changes(dict(LL.ALONE, terms=[LL._term(op, k or None)]), name, n)
    return found if isinstance(found, str) else tuple((kind, tuple(change for change, _size in rows)) for kind, rows in sorted(found.items()))


def starts() -> tuple[str, ...]:
    return (FP.EMPTY, *LL.lattices())


def rows_of(spec: dict, name: str, n: int = AT_N) -> list[tuple[str, tuple[float, ...]]] | str:
    alone = [_alone(term["op"], int((term.get("params") or {}).get("k") or 0), name, int(n)) for term in spec["terms"]]
    refused = next((found for found in alone if isinstance(found, str)), None)
    if refused is not None:
        return refused
    swaps = FP.swap_share(spec) > 0.0
    out: dict = {}
    for i, (kind, first) in enumerate(alone[0]):
        if kind == FP.SWAP and not swaps:
            continue
        for m in range(len(first)):
            out.setdefault((kind, tuple(found[i][1][m] for found in alone)), None)
    return list(out)


def weights(spec: dict, n: int = AT_N) -> list[float]:
    from graph_scale_dynamics.dsl.dsl import coefficient
    return [float(coefficient(term, int(n))) for term in spec["terms"]]


def worth(held: list[float], counts) -> float:
    return math.fsum(c * count for c, count in zip(held, counts, strict=True))


def locked(held: list[float], table: dict) -> list[str]:
    return [name for name in starts() if not isinstance(table[name], str) and all(worth(held, counts) > 0 for _kind, counts in table[name])]


def end_told(spec: dict, n: int = AT_N) -> str:
    least = least_degree(spec, n)
    return DS.NO_DEGREE if least is None else ends_at(least)


def between(rows, held: list[float], i: int) -> tuple | None:
    low, high = (-math.inf, None), (math.inf, None)
    for row in rows:
        counts = row[1]
        rest, slope = math.fsum(c * r for j, (c, r) in enumerate(zip(held, counts, strict=True)) if j != i), counts[i]
        if slope == 0:
            if rest <= 0:
                return None
            continue
        at = -rest / slope
        if slope > 0 and at > low[0]:
            low = (at, row)
        if slope < 0 and at < high[0]:
            high = (at, row)
    return (low, high) if low[0] < high[0] else None


def ends_at(degree: int) -> str:
    return EMPTIES if degree == 0 else PIECES if degree == 1 else STRINGS if degree == 2 else AT_CAP if degree >= CAP else WEB


def _by_degree(spec: dict) -> list[list[float]]:
    out = []
    for term in spec["terms"]:
        energy, k = DS.PER_NODE.get(term["op"]), int((term.get("params") or {}).get("k") or 0)
        out.append([0.0] * (CAP + 1) if energy is None else [energy(d, k) for d in range(CAP + 1)])
    return out


def least_degree(spec: dict, n: int = AT_N) -> int | None:
    held, table = weights(spec, n), _by_degree(spec)
    if not DS.node_terms(spec):
        return None
    at = [math.fsum(c * row[d] for c, row in zip(held, table, strict=True)) for d in range(CAP + 1)]
    return min(range(CAP + 1), key=lambda d: (at[d], d))


def _free_end(spec: dict, i: int, n: int) -> dict:
    best = least_degree(spec, n)
    if best is None:
        return {}
    held, table = weights(spec, n), _by_degree(spec)
    rest = [math.fsum(c * row[d] for j, (c, row) in enumerate(zip(held, table, strict=True)) if j != i) for d in range(CAP + 1)]
    slope, now, out = table[i], ends_at(best), {}
    inside = [d for d in range(CAP + 1) if ends_at(d) == now]
    for side in (-1, 1):
        nearest = None
        for d in inside:
            for other in range(CAP + 1):
                if ends_at(other) == now or slope[d] == slope[other]:
                    continue
                at = (rest[other] - rest[d]) / (slope[d] - slope[other])
                if (at - held[i]) * side <= 0 or (nearest is not None and abs(at - held[i]) >= abs(nearest[0] - held[i])):
                    continue
                worth, floor = rest[d] + at * slope[d], min(rest[q] + at * slope[q] for q in range(CAP + 1))
                if worth <= floor + 1e-9 * max(1.0, abs(floor)):
                    nearest = (at, other)
        if nearest:
            out["down" if side < 0 else "up"] = {"at": nearest[0], "from": now, "to": ends_at(nearest[1])}
    return out


def limits(spec: dict, n: int = AT_N) -> dict:
    held, zero = weights(spec, n), FP.zero_temperature(spec)
    table = {name: rows_of(spec, name, n) for name in starts()}
    unread = {name: found for name, found in table.items() if isinstance(found, str)}
    stay = locked(held, table)
    out = {"contract": CONTRACT, "n": int(n), "zero_temperature": zero, "locked": stay, "least_degree": least_degree(spec, n), "parameters": []}
    if unread:
        out["unread"] = unread
    if not zero:
        return dict(out, why=FP.REASONS[FP.HEAT])
    for i, term in enumerate(spec["terms"]):
        edges: dict = {"down": [], "up": []}
        for name in starts():
            if name in unread:
                continue
            found = between(table[name], held, i)
            if found is None:
                continue
            (low, by_low), (high, by_high) = found
            if name in stay:
                sides = (("down", low, by_low, LEAVES), ("up", high, by_high, LEAVES))
            else:
                sides = (("up", low, by_low, ENTERS),) if low >= held[i] else (("down", high, by_high, ENTERS),)
            for side, at, row, does in sides:
                if math.isfinite(at) and row is not None:
                    edges[side].append({"at": at, "start": name, "does": does, "by": row[0], "counts": list(row[1])})
        free = _free_end(spec, i, n)
        for side, found in free.items():
            edges[side].append(dict(found, start=FP.RANDOM, does="ends"))
        for side in edges:
            edges[side].sort(key=lambda edge: abs(edge["at"] - held[i]))
        out["parameters"].append({"term": i, "op": term["op"], "k": (term.get("params") or {}).get("k"), "value": held[i],
                                  "down": edges["down"], "up": edges["up"]})
    return out


def heat(spec: dict, name: str, n: int = AT_N, moves: int = MOVES) -> float | None:
    found = FP.changes(spec, name, n)
    if isinstance(found, str):
        return None
    mix, edges = (spec.get("dynamics") or {}).get("move_mix") or {}, int(n) * int(FP.moves_of(name, n)["degree"]) // 2
    pairs, add, delete = int(n) * (int(n) - 1) // 2, float(mix.get("add") or 0.0), float(mix.get("delete") or 0.0)
    more = {FP.ADD: math.log(max(1.0, delete * (pairs - edges) / (add * (edges + 1)))) if add > 0 else 0.0,
            FP.DELETE: math.log(max(1.0, add * edges / (delete * (pairs - edges + 1)))) if delete > 0 else 0.0, FP.SWAP: 0.0}
    return min(min(change for change, _size in rows) / (math.log(moves) + more[kind]) for kind, rows in found.items())


def in_words(spec: dict, counts) -> str:
    whole = [int(c) if float(c).is_integer() else c for c in counts]
    share = math.gcd(*whole) if all(isinstance(c, int) for c in whole) else 1
    parts = [(c // share if share > 1 else c, term) for c, term in zip(whole, spec["terms"], strict=True) if c]
    out = ""
    for c, term in parts:
        size = "" if abs(c) == 1 else f"{abs(c):g} "
        out += (" + " if c > 0 else " - ") if out else ("" if c > 0 else "-")
        out += f"{size}w({name_of(term)})"
    return f"{out} > 0"


def name_of(term: dict) -> str:
    k = (term.get("params") or {}).get("k")
    return str(term["op"]) + ("" if k is None else f" {k}")


def _edge(spec: dict, edge: dict) -> dict:
    out = {"at": edge["at"] + 0.0, "start": edge["start"], "does": edge["does"]}
    return dict(out, by=edge["by"], held_while=in_words(spec, edge["counts"])) if "counts" in edge else dict(out, **{key: edge[key] for key in ("from", "to")})


def page(spec: dict, n: int = AT_N) -> dict:
    found = limits(spec, n)
    out = {key: found[key] for key in ("contract", "n", "zero_temperature", "locked", "least_degree")}
    out["rule"] = RULE
    if not found["zero_temperature"]:
        return dict(out, why=found["why"], weights=[])
    out["weights"] = [{"term": name_of(term), "value": row["value"], **{side: [_edge(spec, edge) for edge in row[side]] for side in ("down", "up")}}
                      for term, row in zip(spec["terms"], found["parameters"], strict=True)]
    if end_told(spec, n) == EMPTIES:
        from graph_scale_dynamics.research import knots
        out["knot"], out["knot_rule"] = knots.smallest(spec), knots.SAID
    out["heat"] = {name: heat(spec, name, n) for name in found["locked"]}
    told: dict[str, list[str]] = {}
    for row in out["weights"]:
        for edge in (*row["down"], *row["up"]):
            if edge["does"] == LEAVES and edge["held_while"] not in told.setdefault(edge["start"], []):
                told[edge["start"]].append(edge["held_while"])
    out["formulas"] = {name: told[name] for name in found["locked"] if name in told}
    return out


__all__ = ["AT_CAP", "AT_N", "CAP", "CONTRACT", "EMPTIES", "ENTERS", "LEAVES", "MOVES", "PIECES", "RULE", "STRINGS", "WEB", "between", "end_told", "ends_at", "heat", "in_words",
           "least_degree", "limits", "locked", "name_of", "page", "rows_of", "starts", "weights", "worth"]
