from __future__ import annotations

import argparse
import contextlib
import functools
import itertools
import json
import math
import types

from graph_scale_dynamics.dsl.dsl import coefficient
from graph_scale_dynamics.engine import engine as E

CONTRACT = "gsd-exact-moves-1"
LARGEST = 6
COLD = 1e4
WITHIN = 1e-9
RAREST = 700.0
MIX = {"p_add": 0.425, "p_del": 0.425, "p_swap": 0.15}
MOVES = {
    "global": {"locality": 0.0, **MIX},
    "global, a lopsided mix": {"locality": 0.0, "p_add": 0.6, "p_del": 0.1, "p_swap": 0.3},
    "half local": {"locality": 0.5, **MIX},
    "local walk": {"locality": 0.0, "local_walk": True, **MIX},
}
FAULTS = ("the ratio of the proposals left out", "every rise taken twice as often")
TRIES, TRIES_OF_A_NODE = 16, 64


class _TriedAgain(Exception):
    pass


class _Uniform:

    def __init__(self, branches):
        self.branches, self.low, self.high = branches, 0.0, 1.0

    def __add__(self, _least):
        return self

    def __lt__(self, bar):
        if bar <= self.low:
            return False
        if bar >= self.high:
            return True
        below = (bar - self.low) / (self.high - self.low)
        if self.branches.choose([below, 1.0 - below]) == 0:
            self.high = bar
            return True
        self.low = bar
        return False


class _LogUniform:

    def __init__(self, uniform, doubled):
        self.uniform, self.doubled = uniform, doubled

    def __lt__(self, bar):
        if self.doubled and bar < 0:
            bar += math.log(2.0)
        return True if bar >= 0 else self.uniform < math.exp(bar)


class _Branches:

    def __init__(self, taken):
        self.taken, self.trail, self.chance = taken, [], 1.0

    def choose(self, chances):
        at = len(self.trail)
        choice = self.taken[at] if at < len(self.taken) else 0
        self.trail.append((choice, len(chances)))
        self.chance *= chances[choice]
        return choice

    def randrange(self, count):
        return self.choose([1.0 / count] * count)

    def random(self):
        return _Uniform(self)


def every_branch(run):
    taken: list[int] = []
    while True:
        branches = _Branches(taken)
        ended = run(branches)
        yield branches.chance, ended
        trail = list(branches.trail)
        while trail and trail[-1][0] == trail[-1][1] - 1:
            trail.pop()
        if not trail:
            return
        taken = [choice for choice, _count in trail[:-1]] + [trail[-1][0] + 1]


class _Scripted:

    def __init__(self, first, branches, free):
        self.first, self.branches, self.free = list(first), branches, free

    def randrange(self, count):
        if self.first:
            return self.first.pop(0)
        if self.free == 0:
            raise _TriedAgain
        self.free -= 1
        return self.branches.randrange(count)


def _one_try(sample, state, first, free):
    found, missed = {}, 0.0

    def attempt(branches):
        try:
            return sample(state, _Scripted(first, branches, free))
        except _TriedAgain:
            return None
    for chance, edge in every_branch(attempt):
        if edge is None:
            missed += chance
        else:
            found[edge] = found.get(edge, 0.0) + chance
    return found, missed


def chances_of_a_missing_edge(sample, state) -> dict:
    found, missed = _one_try(sample, state, [], 2)
    total = {edge: chance * (1 - missed ** TRIES) / (1 - missed) for edge, chance in found.items()}
    if missed == 0:
        return total
    a, b = state.edge_list[0]
    failing = [a, b - 1 if b > a else b] * TRIES
    tree = state._non_degree_tree
    for order in range(tree.total()):
        node = tree.find_by_order(order)
        near, missed_near = _one_try(sample, state, [*failing, order], 1)
        last, missed_last = _one_try(sample, state, [*failing, order, *[node] * TRIES_OF_A_NODE], 1)
        if missed_last:
            raise RuntimeError("the last way to a missing edge missed one")
        for listed, share in ((near, (1 - missed_near ** TRIES_OF_A_NODE) / (1 - missed_near)), (last, missed_near ** TRIES_OF_A_NODE)):
            for edge, chance in listed.items():
                total[edge] = total.get(edge, 0.0) + missed ** TRIES / tree.total() * chance * share
    return total


@contextlib.contextmanager
def every_branch_open(fault: str | None = None):
    if fault is not None and fault not in FAULTS:
        raise ValueError(f"the faults are {FAULTS}, not {fault!r}")
    known_math, sample, seen = E.math, E.GraphState.sample_non_edge, {}
    opened = types.SimpleNamespace(**{name: getattr(math, name) for name in dir(math) if not name.startswith("_")})

    def log(value):
        if isinstance(value, _Uniform):
            return _LogUniform(value, fault == FAULTS[1])
        return 0.0 if fault == FAULTS[0] else math.log(value)

    def chosen(state, branches):
        key = (state.n, frozenset(state.edges), state.edge_list[0] if state.edge_list else None)
        if key not in seen:
            seen[key] = list(chances_of_a_missing_edge(sample, state).items())
        return seen[key][branches.choose([chance for _edge, chance in seen[key]])][0]
    opened.log = log
    E.math, E.GraphState.sample_non_edge = opened, chosen
    try:
        yield seen
    finally:
        E.math, E.GraphState.sample_non_edge = known_math, sample


def counted(n: int, edges, op: str, k: int = 0) -> float:
    near = [set() for _ in range(n)]
    for a, b in edges:
        near[a].add(b)
        near[b].add(a)
    degree, edges = [len(listed) for listed in near], [tuple(sorted(edge)) for edge in edges]
    if op == "edge_count":
        return len(edges)
    if op == "degree_neighbor_gradient":
        return sum((degree[a] - degree[b]) ** 2 for a, b in edges)
    of_a_node = {"degree_square_sum": lambda d: d * d, "wedge_count": lambda d: d * (d - 1) / 2, "degree_cube_sum": lambda d: d ** 3,
                 "degree_fourth_sum": lambda d: d ** 4, "degree_anchor": lambda d: (d - k) ** 2, "degree_anchor_abs": lambda d: abs(d - k)}
    if op in of_a_node:
        return sum(map(of_a_node[op], degree))

    def rings(length):
        found = []
        for nodes in itertools.combinations(range(n), length):
            for rest in itertools.permutations(nodes[1:]):
                ring = (nodes[0], *rest)
                if rest[0] < rest[-1] and all(ring[(i + 1) % length] in near[ring[i]] for i in range(length)):
                    found.append(ring)
        return found

    def on_an_edge(found):
        sides = [{tuple(sorted((ring[i], ring[i - 1]))) for i in range(len(ring))} for ring in found]
        return {edge: sum(edge in side for side in sides) for edge in edges}
    if op == "triangle_count":
        return len(rings(3))
    if op == "square_count":
        return len(rings(4))
    if op == "induced_square_count":
        return sum(a not in near[c] and b not in near[d] for a, b, c, d in rings(4))
    if op in ("triangle_edge_overlap", "square_edge_overlap"):
        return sum(held * (held - 1) / 2 for held in on_an_edge(rings(3 if op == "triangle_edge_overlap" else 4)).values())
    if op != "ollivier_curvature":
        raise ValueError(f"no definition here for {op}")
    threes, fours, fives = (on_an_edge(rings(length)) for length in (3, 4, 5))
    total = 0.0
    for a, b in edges:
        low, high, edge = *sorted((degree[a], degree[b])), (a, b)
        shared, squares = threes[edge], 1 + threes[edge] + fours[edge]
        total += low * high * (shared / low - max(0.0, 1 - squares / high - 1 / low)
                               - max(shared / low - shared / high, 1 - (squares + fives[edge]) / high - 1 / low))
    return total


def energy_by_definition(spec: dict, n: int, edges) -> float:
    return sum(coefficient(term, n) * counted(n, edges, term["op"], int((term.get("params") or {}).get("k", 0))) for term in spec["terms"])


class Graphs:

    def __init__(self, n: int):
        if not 2 <= int(n) <= LARGEST:
            raise ValueError(f"every graph is listed for 2 to {LARGEST} nodes, not {n}")
        self.n, self.pairs = int(n), list(itertools.combinations(range(n), 2))
        place = {pair: at for at, pair in enumerate(self.pairs)}
        self.relabelled = [[place[tuple(sorted((order[a], order[b])))] for a, b in self.pairs] for order in itertools.permutations(range(n))]
        self.first, self.through, self.kinds = [-1] * (1 << len(self.pairs)), [0] * (1 << len(self.pairs)), []
        for graph in range(1 << len(self.pairs)):
            if self.first[graph] >= 0:
                continue
            self.kinds.append(graph)
            for number, moved in enumerate(self.relabelled):
                other = sum(1 << moved[at] for at in range(len(self.pairs)) if graph >> at & 1)
                if self.first[other] < 0:
                    self.first[other], self.through[other] = graph, number

    def edges(self, graph: int) -> list[tuple[int, int]]:
        return [pair for at, pair in enumerate(self.pairs) if graph >> at & 1]

    def graph(self, edges) -> int:
        held = {tuple(sorted(edge)) for edge in edges}
        return sum(1 << at for at, pair in enumerate(self.pairs) if pair in held)

    def seen_from_the_kind(self, graph: int, of: int) -> int:
        moved = self.relabelled[self.through[of]]
        return sum(1 << at for at in range(len(self.pairs)) if graph >> moved[at] & 1)


@functools.lru_cache(maxsize=None)
def graphs(n: int) -> Graphs:
    return Graphs(n)


def chances(spec: dict, n: int, graph: int, moves: dict, beta: float, zero_temperature: bool = False) -> tuple[dict, dict]:
    G, ops = graphs(n), {term["op"] for term in spec["terms"]}
    node_terms, _empty, apply_edge = E._energy_model(spec, n)
    ctx = E.ChainContext(**{"n": n, "total_moves": 1, "mean_degree_cap": None, "proposal_locality": 0.0, "apply_edge": apply_edge, "local_walk": False,
                            "zero_temperature": zero_temperature, "beta": beta, "max_edges": len(G.pairs), "cooling_from_beta": None,
                            "cooling_moves": None, "candidate_spec": spec, "spec_ops": ops, "node_terms": node_terms, **moves})
    reached, change = {}, {}

    def one_move(branches):
        state = E.GraphState(n)
        state.require_ops(ops)
        for u, v in G.edges(graph):
            deltas, _rise = apply_edge(state, u, v, True, 0.0)
            state.apply(u, v, True, deltas)
        ended = E.run_chain(ctx, branches, state, 0.0, 1)
        return G.graph(ended[0].edges), ended[1]
    for chance, (other, rise) in every_branch(one_move):
        reached[other] = reached.get(other, 0.0) + chance
        change[other] = rise
    return reached, change


def balance(spec: dict, n: int, moves: dict, *, fault: str | None = None) -> dict:
    G, beta = graphs(n), float(spec["dynamics"]["beta"])
    energy = {kind: energy_by_definition(spec, n, G.edges(kind)) for kind in G.kinds}
    with every_branch_open(fault) as missing:
        rows = {kind: chances(spec, n, kind, moves, beta) for kind in G.kinds}
        uneven = max((abs(chance * len(listed) - 1) for listed in map(dict, missing.values()) for chance in listed.values()), default=0.0)
    checked, one_way, too_rare, apart, energy_apart, short = 0, 0, 0, 0.0, 0.0, 0.0
    for kind, (reached, change) in rows.items():
        short = max(short, abs(sum(reached.values()) - 1))
        for other, chance in reached.items():
            energy_apart = max(energy_apart, abs(change[other] - (energy[G.first[other]] - energy[kind])))
            if other == kind:
                continue
            checked += 1
            back = rows[G.first[other]][0].get(G.seen_from_the_kind(kind, other), 0.0)
            fall = energy[kind] - energy[G.first[other]]
            if back == 0 and beta * fall > RAREST:
                too_rare += 1
            elif back == 0:
                one_way += 1
            else:
                apart = max(apart, abs(math.log(chance) - math.log(back) - beta * fall))
    return {"contract": CONTRACT, "nodes": n, "moves_checked": checked, "one_way": one_way, "return_too_rare_to_hold": too_rare, "out_of_balance": apart, "energy_apart": energy_apart,
            "chances_short_of_one": short, "missing_edge_uneven": uneven,
            "holds": one_way == 0 and max(apart, energy_apart, short, uneven) < WITHIN}


def zero_temperature_beside_the_cold_limit(spec: dict, n: int, moves: dict) -> dict:
    G, level, other_moves = graphs(n), 0, 0
    with every_branch_open():
        for kind in G.kinds:
            at_zero, change = chances(spec, n, kind, moves, 1.0, zero_temperature=True)
            cold, _change = chances(spec, n, kind, moves, COLD)
            for other in set(at_zero) - {kind} | set(cold) - {kind}:
                if abs(at_zero.get(other, 0.0) - cold.get(other, 0.0)) > WITHIN:
                    if change.get(other) == 0:
                        level += 1
                    else:
                        other_moves += 1
    return {"contract": CONTRACT, "nodes": n, "level_moves_apart": level, "other_moves_apart": other_moves}


def main() -> None:
    from graph_scale_dynamics.research.heat_bath_beside import drawn
    asked = argparse.ArgumentParser(prog="python3 -m graph_scale_dynamics.research.exact_moves")
    asked.add_argument("--nodes", type=int, default=5)
    asked.add_argument("--laws", type=int, default=4)
    asked.add_argument("--seed", type=int, default=1)
    args = asked.parse_args()
    for law in drawn(args.laws, args.seed, zero_temperature=False):
        for name, moves in MOVES.items():
            print(json.dumps({"law": law, "moves": name, **balance(law, args.nodes, moves)}), flush=True)


if __name__ == "__main__":
    main()


__all__ = ["CONTRACT", "FAULTS", "LARGEST", "MOVES", "balance", "energy_by_definition", "graphs", "zero_temperature_beside_the_cold_limit"]
