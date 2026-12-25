from __future__ import annotations

import copy
import itertools
import random
import sys
import time

from quiet_engine_today import LAWS

from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.research import sheet_moves as S

OF_A_LINK = ["triangle_count", "triangle_edge_overlap", "square_count", "square_edge_overlap", "induced_square_count"]
OF_A_NODE = [("degree_anchor", {"k": 4}), ("degree_anchor", {"k": 5}), ("degree_anchor_abs", {"k": 4}), ("degree_square_sum", {}), ("wedge_count", {}), ("degree_cube_sum", {}), ("degree_fourth_sum", {}), ("edge_count", {})]
WEIGHTS = ("as they are", "whole", "halves and quarters", "decimal", "random")


def near_one(draw) -> tuple[str, str, dict]:
    name, kind = draw.choice(sorted(LAWS)), draw.choice(WEIGHTS)
    law = copy.deepcopy(LAWS[name])
    if kind == "as they are":
        return name, kind, law
    for term in law["terms"]:
        held = term["coeff"]["c0"]
        term["coeff"]["c0"] = float({"whole": held + draw.choice([-1, 0, 0, 1]), "halves and quarters": held + draw.choice([-0.5, 0.25, 0.5, 0]), "decimal": round(held * draw.uniform(0.6, 1.4), draw.choice([1, 2, 3])),
                                     "random": round(draw.uniform(-1, 1), 3)}[kind] or 1.0)
    if draw.random() < 0.4:
        law["terms"].append({"op": draw.choice([op for op in OF_A_LINK if op not in {term["op"] for term in law["terms"]}]), "params": {}, "coeff": {"c0": round(draw.uniform(-1, 1), draw.choice([1, 2])) or 1.0, "scale": "one"}})
    if draw.random() < 0.3:
        op, params = draw.choice(OF_A_NODE)
        law["terms"].append({"op": op, "params": params, "coeff": {"c0": round(draw.uniform(0.05, 0.3), 2), "scale": "one"}})
    law["dynamics"].update(beta=draw.choice([4.0, 4.0, 2.5, 1.0, 0.7, 8.0]), zero_temperature=draw.random() < 0.15, locality=draw.choice([0.0, 0.0, 0.0, 0.3, 0.7]))
    if draw.random() < 0.3:
        law["dynamics"]["move_mix"] = dict(zip(("add", "delete", "swap"), draw.choice([(0.3, 0.3, 0.4), (0.5, 0.4, 0.05), (0.5, 0.5, 0.0), (0.0, 0.5, 0.5), (0.5, 0.0, 0.5)]), strict=True))
    return name, kind, law


def differs(one: dict, other: dict) -> list[str]:
    links = [sorted(tuple(sorted(pair)) for pair in found["edges"]) for found in (one, other)]
    return [key for key in one if key not in ("contract", "weighed", "edges") and one[key] != other[key]] + ([] if links[0] == links[1] else ["edges"])


def main(count: int = 300, sizes: str = "5,9,16,24,40,64,64,64", most: int = 200, first: int = 0) -> int:
    told, changes, weighed, handed, late = {}, 0, 0, 0, 0
    began = time.time()
    for trial in range(first, first + count):
        draw = random.Random(trial)
        name, kind, law = near_one(draw)
        n = draw.choice([int(size) for size in sizes.split(",")])
        edges, last = [pair for pair in itertools.combinations(range(n), 2) if draw.random() < draw.choice([0, 2, 4, 5]) / n], 0.0
        if kind == "as they are" and trial % 2:
            grown = Q.run(law, n, [], trial, moves_to=1e18, most=1500)
            edges, last, late = grown["edges"], grown["last"], late + 1
        given = {"moves_to": draw.choice([1e18, 1e18, last + 1e5 * n]), "last": last, "most": most, "log": True, **draw.choice([{}, {}, {"cap": draw.choice([4.5, 6, 10])}, {"marks": sorted(last + draw.uniform(0, 1e5 * n) for _ in range(20))}])}
        S.let_go()
        Q.let_go()
        old, new = Q.run(law, n, edges, trial, **given), S.run(law, n, edges, trial, **given)
        wrong, held = differs(old, new), S.told(n)
        changes, weighed, handed = changes + old["events"], weighed + held["weighed"], handed + held["handed_back"]
        row = told.setdefault((name, kind), [0, 0])
        row[bool(wrong)] += 1
        if wrong:
            print("differs in", wrong, "trial", trial, "nodes", n, law, flush=True)
    for (name, kind), (same, other) in sorted(told.items()):
        print(f"{name:9} weights {kind:20} equal {same:3} not equal {other}")
    print(f"{sum(row[0] for row in told.values())} of {count} runs equal in log, last, chance left, links and all else told; {changes:,} changes; {weighed:,} graphs weighed, {handed:,} of them by the quiet engine as too dense; "
          f"{late} begun late from a grown graph; {time.time() - began:.0f} s")
    return int(any(row[1] for row in told.values()))


if __name__ == "__main__":
    sys.exit(main(*(int(value) if value.isdigit() else value for value in sys.argv[1:])))
