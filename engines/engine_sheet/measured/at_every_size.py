from __future__ import annotations

import collections
import itertools
import math
import os
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from quiet_engine_today import LAWS

from graph_scale_dynamics.research import babe_course as C
from graph_scale_dynamics.services.worker import drawn_at_every_size as A
from graph_scale_dynamics.services.worker import engine_registry as R
from graph_scale_dynamics.services.worker import quiet_phase as P

LAW = LAWS["a283415b"]
MAKERS = {"engine": lambda: R.simulate_of("vector"), "phase 2": lambda: P.over("vector", P.SOONER), "phase 3": lambda: P.over("vector", P.DRAWN), "phase 4": lambda: A.over("vector")}
READ = ("energy", "edges", "square_count", "triangle_count", "components")


def made(name: str, n: int, seed: int, sweeps: int) -> tuple[dict, float]:
    begun = time.process_time()
    envelope = MAKERS[name]()(LAW, n, seed, target_sweeps=sweeps, resume_checkpoint=None, mean_degree_cap=32.0, only="empty")
    return envelope["sampling_checkpoint"]["chains"][0], time.process_time() - begun


def read(job: tuple) -> tuple:
    name, n, seed, sweeps = job
    chain, _spent = made(name, n, seed, sweeps)
    [row], _degrees = C.told(n, chain["edge_list"])
    found = dict(zip(C.TOLD, row.tolist(), strict=True))
    return (chain["energy"], *(found[key] for key in READ[1:]))


def times(*jobs: str) -> None:
    for name in MAKERS:
        made(name, 64, 0, 1_100)
        made(name, 300, 0, 1_100)
    print("| nodes | sweeps | " + " | ".join(MAKERS) + " |\n|" + "---|" * (len(MAKERS) + 2))
    for job in jobs:
        n, sweeps, *names = job.split(":")
        told = {name: made(name, int(n), 1, int(float(sweeps)))[1] for name in ([list(MAKERS)[int(at) - 1] for at in names[0]] if names else MAKERS)}
        print(f"| {int(n):,} | {int(float(sweeps)):,} | " + " | ".join(f"{told[name]:.2f} s" if name in told else "" for name in MAKERS) + " |", flush=True)


def alike(one: str, n: str, sweeps: str, seeds: str, first: str = "1") -> None:
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        a, b = (np.array(list(pool.map(read, [(name, int(n), seed, int(sweeps)) for seed in range(int(first), int(first) + int(seeds))], chunksize=4)), dtype=float) for name in (list(MAKERS)[int(one) - 1], "phase 4"))
    print(f"{int(n):,} nodes to {int(sweeps):,} sweeps, {int(seeds):,} seeds from {first}: {list(MAKERS)[int(one) - 1]} and phase 4")
    for place, name in enumerate(READ):
        spread = math.sqrt((a[:, place].var(ddof=1) + b[:, place].var(ddof=1)) / int(seeds))
        print(f"    {name}: {a[:, place].mean():.3f} and {b[:, place].mean():.3f}, {(a[:, place].mean() - b[:, place].mean()) / spread if spread else 0.0:+.2f} sigma")


def weighed(job: tuple) -> dict:
    n, begin, end = job
    every, rises = list(itertools.combinations(range(n), 2)), {op: weight for (op, _k), weight in WEIGHTS.items()}
    found: dict = collections.Counter()
    for graph in range(begin, end):
        edges = [pair for place, pair in enumerate(every) if graph >> place & 1]
        near = [0] * n
        for a, b in edges:
            near[a] |= 1 << b
            near[b] |= 1 << a
        squares = on = 0
        beside = [0] * (n * n)
        for a, c in every:
            shared = near[a] & near[c]
            held = [x for x in range(n) if shared >> x & 1]
            for b, d in itertools.combinations(held, 2):
                squares += not near[a] >> c & 1 and not near[b] >> d & 1
                for x, y in ((a, b), (b, c), (c, d), (d, a)):
                    beside[min(x, y) * n + max(x, y)] += 1
        for count in beside:
            on += (count // 2) * (count // 2 - 1) // 2
        found[(int(5 * sum((one.bit_count() - 4) ** 2 for one in near) + rises["induced_square_count"] * squares // 2 + on), len(edges))] += 1
    return found


WEIGHTS = {("induced_square_count", 0): -6, ("square_edge_overlap", 0): 1}


def exact(n: str, sweeps: str, seeds: str) -> None:
    n, whole = int(n), 1 << int(n) * (int(n) - 1) // 2
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        states: collections.Counter = collections.Counter()
        for part in pool.map(weighed, [(n, at, min(whole, at + (1 << 14))) for at in range(0, whole, 1 << 14)]):
            states.update(part)
        ended = collections.Counter((int(energy), int(links)) for energy, links, *_rest in pool.map(read, [("phase 4", n, seed, int(sweeps)) for seed in range(1, int(seeds) + 1)], chunksize=16))
    lowest, beta = min(energy for energy, _links in states), float(LAW["dynamics"]["beta"])
    share = {state: count * math.exp(-beta * (state[0] - lowest)) for state, count in states.items()}
    total = sum(share.values())
    print(f"{n} nodes, all {whole:,} graphs; {int(seeds):,} seeds of phase 4 to {int(sweeps):,} sweeps")
    for state, weight in sorted(share.items(), key=lambda one: -one[1])[:4]:
        asked, got = weight / total, ended[state] / int(seeds)
        print(f"    energy {state[0]}, {state[1]} links: the law asks {asked:.4f}, phase 4 {got:.4f}, {(got - asked) / math.sqrt(asked * (1 - asked) / int(seeds)):+.2f} sigma")


if __name__ == "__main__":
    cpu = next((line.split(":")[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name")), platform.processor())
    print(f"{cpu}; load {os.getloadavg()[0]:.2f}; the law a283415b")
    {"times": times, "alike": alike, "exact": exact}[sys.argv[1]](*sys.argv[2:])
