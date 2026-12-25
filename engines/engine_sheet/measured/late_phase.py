from __future__ import annotations

import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np
from quiet_engine_today import LAWS

from graph_scale_dynamics.research import babe_course as C
from graph_scale_dynamics.research import babe_draws as D
from graph_scale_dynamics.research import babe_late as L

ENGINES = {"draws": D, "late": L}


def law_at(beta: float) -> dict:
    law = LAWS["a283415b"]
    return {**law, "dynamics": {**law["dynamics"], "beta": float(beta)}}


def seconds_of(engine, law: dict, n: int, edges, key: int, **given) -> tuple[dict, float]:
    engine.run(law, n, edges, key, moves_to=1e18, most=1, known=True)
    engine.let_go()
    begun = time.process_time()
    return engine.run(law, n, edges, key, known=True, **given), time.process_time() - begun


def whole(beta: str, n: str, seeds: str, *sweeps: str) -> None:
    law, size, spent = law_at(float(beta)), int(n), {}
    for name, engine in ENGINES.items():
        for seed in range(1, int(seeds) + 1):
            edges, last, seconds, said = np.empty((0, 2), dtype=np.int32), 0.0, 0.0, []
            for until in sweeps:
                begun = time.process_time()
                made = engine.run(law, size, edges, seed, moves_to=float(until) * size, last=last, known=True)
                seconds += time.process_time() - begun
                edges, last = made["edges"], made["last"]
                spent.setdefault((name, until), []).append(seconds)
                said.append(f"{float(until):.0e}: {seconds:.2f} s, {made['events']:,} changes since the last")
            print(f"{name}, {size:,} nodes at beta {beta}, seed {seed}: {'; '.join(said)}", flush=True)
    for until in sweeps:
        one, other = (np.array(spent[name, until]) for name in ENGINES)
        print(f"to {float(until):.0e} sweeps, {seeds} seeds: draws {one.mean():.2f} s, late {other.mean():.2f} s, {one.mean() / other.mean():.2f} times")


def settled(beta: str, n: str, seed: str, sweeps: str, changes: str = "20000", keys: str = "4") -> None:
    law, size = law_at(float(beta)), int(n)
    edges = L.run(law, size, [], int(seed), moves_to=float(sweeps) * size)["edges"]
    links = np.bincount(edges.reshape(-1), minlength=size)
    for name, engine in ENGINES.items():
        told = []
        for key in range(1, int(keys) + 1):
            made = [seconds_of(engine, law, size, edges, key, moves_to=1e300, most=int(changes)) for _again in range(3)]
            told.append((min(seconds for _made, seconds in made) / made[0][0]["events"], sum(made[0][0]["drawn"].values()) / made[0][0]["events"]))
        seconds, draws = np.array(told).mean(axis=0)
        print(f"{size:,} nodes at beta {beta} after {float(sweeps):.0e} sweeps, seed {seed}, {int((links > 4).sum())} nodes with more than 4 links, {name}: {seconds * 1e6:.1f} microseconds and {draws:,.0f} draws a change", flush=True)


def chances(beta: str, n: str, seed: str, sweeps: str) -> None:
    law, size = law_at(float(beta)), int(n)
    edges = D.run(law, size, [], int(seed), moves_to=float(sweeps) * size)["edges"]
    known, told = (engine.told(law, size, edges) for engine in (D, L))
    one, other = ({name: value for name, value in found["moves"].items() if value[1] > 1e-22} for found in (known, told))
    both, chance = set(one) & set(other), math.fsum(value[1] for value in one.values())
    print(f"{size:,} nodes at beta {beta} after {float(sweeps):.0e} sweeps, seed {seed}, the new way {'draws' if told['late'] else 'is not in use'}: {len(one):,} moves, {len(other):,} here, {len(both):,} in both, prices apart {sum(one[name][0] != other[name][0] for name in both)}, "
          f"largest relative difference of a chance {max(abs(one[name][1] / other[name][1] - 1) for name in both):.1e}; moves drawn a change {known['most_chance'] / chance:,.0f} and {told['most_chance'] / chance:,.0f}", flush=True)


def read(job: tuple) -> tuple:
    name, beta, n, sweeps, seed = job
    made = ENGINES[name].run(law_at(beta), n, [], seed, moves_to=float(sweeps) * n)
    [row], [degrees] = C.told(n, made["edges"])
    found = dict(zip(C.TOLD, row.tolist(), strict=True))
    return made["energy_change"], made["events"], len(made["edges"]), C.most_of(degrees), found["components"], found["largest_component"], found["triangle_count"], *(term["observable"] for term in C.terms_of(law_at(beta), n, found, degrees))


def alike(beta: str, n: str, sweeps: str, seeds: str) -> None:
    said = ("energy", "changes", "links", "most links", "pieces", "largest piece", "triangles", "anchor", "squares", "overlap")
    with Pool(os.cpu_count()) as pool:
        one, other = (np.array(pool.map(read, [(name, float(beta), int(n), float(sweeps), seed + place * 10**6) for seed in range(int(seeds))], chunksize=4), dtype=float) for place, name in enumerate(ENGINES))
    for place, name in enumerate(said):
        a, b = one[:, place], other[:, place]
        error = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
        print(f"{name}: {a.mean():.4f} drawn, {b.mean():.4f} late, {(b.mean() - a.mean()) / error if error else 0.0:+.1f} sigma")


if __name__ == "__main__":
    {"whole": whole, "settled": settled, "chances": chances, "alike": alike}[sys.argv[1]](*sys.argv[2:])
