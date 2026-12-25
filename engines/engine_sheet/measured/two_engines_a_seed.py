from __future__ import annotations

import itertools
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from quiet_engine_today import LAWS

from graph_scale_dynamics.research import babe_draws as D
from graph_scale_dynamics.research import sheet_moves as S
from graph_scale_dynamics.services.worker import engine_registry as R

LAW = LAWS["a283415b"]
SHEET = -4.0
READ = ("energy", "links", "squares", "triangles", "nodes with 4 links", "pieces")


def near_of(n: int, edges) -> list[set]:
    near: list[set] = [set() for _ in range(n)]
    for a, b in edges:
        near[a].add(b)
        near[b].add(a)
    return near


def energy_of(n: int, edges) -> int:
    near, shared = near_of(n, edges), {}
    for links in near:
        for pair in itertools.combinations(sorted(links), 2):
            shared[pair] = shared.get(pair, 0) + 1
    whole = 5 * sum((len(links) - 4) ** 2 for links in near)
    for (a, c), count in shared.items():
        if count > 1 and c not in near[a]:
            whole -= 3 * sum(y not in near[x] for x, y in itertools.combinations(near[a] & near[c], 2))
    for a, b in edges:
        squares = sum(len(near[u] & near[b]) - (a in near[u]) for u in near[a] if u != b)
        whole += squares * (squares - 1) // 2
    return whole


def read(n: int, edges) -> tuple:
    near, shared = near_of(n, edges), {}
    for links in near:
        for pair in itertools.combinations(sorted(links), 2):
            shared[pair] = shared.get(pair, 0) + 1
    left, pieces = set(range(n)), 0
    while left:
        front, pieces = [left.pop()], pieces + 1
        while front:
            more = near[front.pop()] & left
            left -= more
            front.extend(more)
    return (energy_of(n, edges), len(edges), sum(count * (count - 1) // 2 for count in shared.values()) / 2, sum(shared.get((min(a, b), max(a, b)), 0) for a, b in edges) / 3, sum(len(links) == 4 for links in near), pieces)


def both(job: tuple) -> tuple:
    n, sweeps, seed = job
    began = time.process_time()
    made = R.simulate_of("vector")(LAW, n, seed, target_sweeps=sweeps, resume_checkpoint=None, mean_degree_cap=32.0, only="empty")
    middle = time.process_time()
    drawn = D.run(LAW, n, [], seed, moves_to=float(n) * sweeps)
    ended = time.process_time()
    one, other = [tuple(sorted(pair)) for pair in made["sampling_checkpoint"]["chains"][0]["edge_list"]], [tuple(sorted(pair)) for pair in drawn["edges"].tolist()]
    return read(n, one), read(n, other), len(set(one) & set(other)) / max(1, len(one)), middle - began, ended - middle


def pairs(n: int, sweeps: int, seeds: int) -> None:
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        rows = list(pool.map(both, [(n, sweeps, seed) for seed in range(1, seeds + 1)]))
    old, new = (np.array([row[side] for row in rows], dtype=float) for side in (0, 1))
    print(f"{n} nodes to {sweeps:,} sweeps, {seeds} seeds on each engine: {np.mean([row[3] for row in rows]):.2f} s and {np.mean([row[4] for row in rows]):.3f} s a run")
    print(f"    the two runs of a seed share {100 * np.mean([row[2] for row in rows]):.1f}% of their links by name")
    for place, what in enumerate(READ):
        a, b = old[:, place], new[:, place]
        across = np.concatenate([np.abs(a - np.roll(a, shift)) for shift in range(1, seeds)])
        spread = math.sqrt((a.var(ddof=1) + b.var(ddof=1)) / seeds)
        print(f"    {what}: vector {a.mean():.3f} (spread {a.std(ddof=1):.3f}), drawn {b.mean():.3f} (spread {b.std(ddof=1):.3f}), {(a.mean() - b.mean()) / spread if spread else 0.0:+.2f} sigma; "
              f"one seed on two engines lies {np.abs(a - b).mean():.3f} apart, two seeds on the vector engine {across.mean():.3f}")
    low = min(old[:, 0].min(), new[:, 0].min())
    print(f"    ended at {SHEET * n:g}, the sheet's energy: {int((old[:, 0] == SHEET * n).sum())} and {int((new[:, 0] == SHEET * n).sum())}; lowest of all {low:g}: {int((old[:, 0] == low).sum())} and {int((new[:, 0] == low).sum())}", flush=True)


def ended_by(job: tuple) -> tuple:
    name, n, sweeps, seed = job
    if name == "vector":
        [chain] = R.simulate_of("vector")(LAW, n, seed, target_sweeps=sweeps, resume_checkpoint=None, mean_degree_cap=32.0, only="empty")["sampling_checkpoint"]["chains"]
        return read(n, [tuple(pair) for pair in chain["edge_list"]])
    engine = {"sheet": S, "drawn": D}[name]
    engine.let_go()
    return read(n, [tuple(pair) for pair in np.asarray(engine.run(LAW, n, [], seed, moves_to=float(n) * sweeps)["edges"]).tolist()])


def late(names: str, n: int, sweeps: int, first: int, many: int, more: int) -> None:
    told = {}
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        for name, count in zip(names.split(","), (many, more), strict=True):
            told[name] = np.array(list(pool.map(ended_by, [(name, n, sweeps, seed) for seed in range(first, first + count)], chunksize=4)), dtype=float)
    (one, a), (other, b) = told.items()
    print(f"{n} nodes to {sweeps:,} sweeps, seeds from {first}: {many:,} runs of the {one} engine, {more:,} of the {other}")
    for place, what in enumerate(READ[:5]):
        spread = math.sqrt(a[:, place].var(ddof=1) / many + b[:, place].var(ddof=1) / more)
        print(f"    {what}: {a[:, place].mean():.3f} and {b[:, place].mean():.3f}, {(a[:, place].mean() - b[:, place].mean()) / spread if spread else 0.0:+.2f} sigma")
    print(f"    ended at the sheet's energy, {SHEET * n:g}: {100 * (a[:, 0] == SHEET * n).mean():.1f}% and {100 * (b[:, 0] == SHEET * n).mean():.1f}%", flush=True)


def counted(job: tuple) -> dict:
    n, first, until = job
    every, levels = list(itertools.combinations(range(n), 2)), {}
    for name in range(first, until):
        edges = [pair for place, pair in enumerate(every) if name >> place & 1]
        key = (energy_of(n, edges), len(edges))
        levels[key] = levels.get(key, 0) + 1
    return levels


def ends(job: tuple) -> tuple:
    n, sweeps, seed = job
    drawn = D.run(LAW, n, [], seed, moves_to=float(n) * sweeps)["edges"].tolist()
    [chain] = R.simulate_of("vector")(LAW, n, seed, target_sweeps=sweeps, resume_checkpoint=None, mean_degree_cap=32.0, only="empty")["sampling_checkpoint"]["chains"]
    return tuple((energy_of(n, edges), len(edges)) for edges in (chain["edge_list"], drawn))


def exact(n: int, sweeps: int, seeds: int) -> None:
    graphs, levels = 1 << n * (n - 1) // 2, {}
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        for part in pool.map(counted, [(n, at, min(graphs, at + 32768)) for at in range(0, graphs, 32768)]):
            for key, count in part.items():
                levels[key] = levels.get(key, 0) + count
        rows = list(pool.map(ends, [(n, sweeps, seed) for seed in range(1, seeds + 1)], chunksize=16))
    beta, floor = float(LAW["dynamics"]["beta"]), min(energy for energy, _links in levels)
    weight = {key: count * math.exp(-beta * (key[0] - floor)) for key, count in levels.items()}
    whole = math.fsum(weight.values())
    print(f"{n} nodes: all {sum(levels.values()):,} graphs counted; {seeds:,} seeds on each engine, read after {sweeps:,} sweeps")
    for key in sorted(weight, key=weight.get, reverse=True)[:4]:
        due, said = weight[key] / whole, []
        for side, name in enumerate(("vector", "drawn")):
            got = sum(row[side] == key for row in rows) / seeds
            said.append(f"{name} {got:.4f} ({(got - due) / math.sqrt(due * (1 - due) / seeds):+.2f} sigma)")
        print(f"    energy {key[0]}, {key[1]} links, {levels[key]:,} graphs: the law asks {due:.4f}; {', '.join(said)}", flush=True)


if __name__ == "__main__":
    processor = next(line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines() if line.startswith("model name"))
    print(f"{processor}; load {os.getloadavg()[0]:.2f}; the law a283415b")
    {"pairs": pairs, "exact": exact, "late": late}[sys.argv[1]](*(int(value) if value.isdigit() else value for value in sys.argv[2:]))
