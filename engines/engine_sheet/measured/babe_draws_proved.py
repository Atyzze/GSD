from __future__ import annotations

import math
import os
import sys
import time
from pathlib import Path

import numpy as np
from quiet_engine_today import LAWS

from graph_scale_dynamics.research import babe_draws as D
from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.services.worker import engine_registry as R

LAW = LAWS["a283415b"]
READ = ("links", "anchor", "squares", "triangles", "nodes with 4 links")


def name_of(a: int, b: int, c: int, d: int) -> tuple:
    return min((a, b, c, d), (b, a, d, c), (c, d, a, b), (d, c, b, a))


def of_the_quiet_engine(n: int, edges: list) -> dict:
    linked, found = {tuple(sorted(pair)) for pair in edges}, {}
    for move in Q.moves(LAW, n, edges):
        if move["chance"] <= 0:
            continue
        if "toggle" in move:
            pair = tuple(sorted(move["toggle"]))
            found[("deleted" if pair in linked else "added", *pair)] = (move["change"], move["chance"])
            continue
        (a, b), (c, d) = move["off"]
        if {tuple(sorted(pair)) for pair in move["on"]} != {tuple(sorted((a, c))), tuple(sorted((b, d)))}:
            c, d = d, c
        found[("swapped", *name_of(a, b, c, d))] = (move["change"], move["chance"])
    return found


def chances(n: int, sweeps: int, seeds: int) -> None:
    for seed in range(1, seeds + 1):
        edges = [tuple(pair) for pair in D.run(LAW, n, [], seed, moves_to=float(n) * sweeps)["edges"].tolist()]
        known, told = of_the_quiet_engine(n, edges), D.told(LAW, n, edges)
        held = {name: value for name, value in told["moves"].items() if value[1] > 0}
        both = set(held) & set(known)
        print(f"{n} nodes after {sweeps:,} sweeps, seed {seed}: {len(known):,} moves in the quiet engine, {len(held):,} here, {len(both):,} in both; prices apart {sum(held[name][0] != known[name][0] for name in both)}; "
              f"largest relative difference of a chance {max(abs(held[name][1] / known[name][1] - 1) for name in both):.1e}; chance of a move {math.fsum(value[1] for value in known.values()):.6g}, of a candidate {told['most_chance']:.6g}", flush=True)


def first(n: int, sweeps: int, times: int) -> None:
    edges = D.run(LAW, n, [], 1, moves_to=float(n) * sweeps)["edges"]
    moves = D.told(LAW, n, edges)["moves"]
    whole, counts, waits = math.fsum(chance for _price, chance in moves.values()), dict.fromkeys(moves, 0), []
    for key in range(times):
        ((when, _change, (kind, a, b, c, d)),) = D.run(LAW, n, edges, key * 0x9E3779B97F4A7C15, moves_to=1e18, most=1, log=True)["log"]
        counts[(D.KINDS[kind], *(name_of(a, b, c, d) if D.KINDS[kind] == "swapped" else sorted((a, b))))] += 1
        waits.append(when)
    pairs = [(times * chance / whole, counts[name]) for name, (_price, chance) in moves.items()]
    often = [pair for pair in pairs if pair[0] >= 10]
    apart = sum((got - due) ** 2 / due for due, got in often)
    print(f"{n} nodes after {sweeps:,} sweeps: {times:,} first changes; {len(often)} moves expected ten times or more, chi-square {apart:.1f}, {(apart - len(often)) / math.sqrt(2 * len(often)):+.2f} sigma; the rest expected "
          f"{sum(due for due, _got in pairs if due < 10):.1f} times, came {sum(got for due, got in pairs if due < 10)}; mean wait {np.mean(waits) * whole:.4f} of what it should be, {(np.mean(waits) * whole - 1) * math.sqrt(times):+.2f} sigma", flush=True)


def read(n: int, edges) -> list[float]:
    near = [set() for _ in range(n)]
    for a, b in edges:
        near[a].add(b)
        near[b].add(a)
    shared: dict = {}
    for links in near:
        ends = sorted(links)
        for place, end in enumerate(ends):
            for other in ends[:place]:
                shared[(other, end)] = shared.get((other, end), 0) + 1
    return [len(edges), sum((len(links) - 4) ** 2 for links in near), sum(count * (count - 1) // 2 for count in shared.values()) / 2, sum(shared.get((min(a, b), max(a, b)), 0) for a, b in edges) / 3, sum(len(links) == 4 for links in near)]


def runs(n: int, sweeps: int, times: int, many: int) -> None:
    name = next(name for name in ("vector", "c", "rust", "python") if R.available_engines().get(name, {}).get("available"))
    study, took, told = R.simulate_of(name), [0.0, 0.0], ([], [])
    for seed in range(1, times + 1):
        began = time.process_time()
        made = study(LAW, n, seed, target_sweeps=sweeps, resume_checkpoint=None, mean_degree_cap=32.0, only="empty")
        took[0] += time.process_time() - began
        told[0].append(read(n, [tuple(pair) for pair in made["sampling_checkpoint"]["chains"][0]["edge_list"]]))
    for seed in range(1, many + 1):
        began = time.process_time()
        ended = D.run(LAW, n, [], seed, moves_to=float(n) * sweeps)
        took[1] += time.process_time() - began
        told[1].append(read(n, ended["edges"].tolist()))
    one, other = (np.array(rows, dtype=float) for rows in told)
    print(f"{n} nodes from the empty graph to {sweeps:,} sweeps: {times:,} runs of the {name} engine, {took[0] / times:.4f} s each; {many:,} of this one, {took[1] / many:.4f} s each")
    for place, what in enumerate(READ):
        spread = math.sqrt(one[:, place].var() / times + other[:, place].var() / many)
        print(f"    {what}: {one[:, place].mean():.3f} and {other[:, place].mean():.3f}, {(one[:, place].mean() - other[:, place].mean()) / spread if spread else 0.0:+.2f} sigma", flush=True)


if __name__ == "__main__":
    processor = next(line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines() if line.startswith("model name"))
    print(f"{processor}; load {os.getloadavg()[0]:.2f}; the law a283415b")
    {"chances": chances, "first": first, "runs": runs}[sys.argv[1]](*(int(value) for value in sys.argv[2:]))
