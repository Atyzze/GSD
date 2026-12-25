from __future__ import annotations

import argparse
import ctypes
import functools
import hashlib
import json
import math
import os
import platform
import random
import shutil
import signal
import statistics
import subprocess
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from concurrent.futures.process import BrokenProcessPool
from pathlib import Path

import numpy as np

CONTRACT = "gsd-fixed-links-race-1"
ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(__file__).with_suffix(".c")
READINGS = Path(__file__).resolve().parents[1] / "resources" / "readings"
CRITERION, CONTROLS, CONTROL = READINGS / "fixed_links_criterion.json", READINGS / "controls_criterion_2.json", "P2"
LINKS, LARGEST, SHUFFLES = 4, 128, 20
FIRST_LOOK, LOOKS_APART = 65_536, 1.1
FIXED, FREE_EMPTY, FREE_RANDOM = "fixed links, from random", "free links, from empty", "free links, from random"
ARMS = (FIXED, FREE_EMPTY, FREE_RANDOM)
ENGINES = ("vector", "c", "rust")


def _flags() -> list[str]:
    return ["-O3", "-fPIC", "-shared", "-std=gnu11", *(["-mpopcnt", "-mbmi"] if platform.machine() in ("x86_64", "AMD64") else [])]


def library_path() -> Path:
    built = ROOT / "var" / "engines" / f"libgsd_fixed_links-{hashlib.sha256(SOURCE.read_bytes() + ' '.join(_flags()).encode()).hexdigest()[:16]}.so"
    if built.is_file():
        return built
    compiler = shutil.which(os.environ.get("CC") or "cc") or shutil.which("gcc")
    if compiler is None:
        raise RuntimeError("the model of fixed links needs a C compiler, and this machine has none")
    built.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=built.parent) as scratch:
        made = Path(scratch) / built.name
        done = subprocess.run([compiler, *_flags(), "-o", str(made), str(SOURCE), "-lm"], capture_output=True, text=True)
        if done.returncode != 0:
            raise RuntimeError(f"the model of fixed links did not compile: {done.stderr.strip()[:2000]}")
        made.replace(built)
    return built


@functools.lru_cache(maxsize=None)
def _library() -> ctypes.CDLL:
    library = ctypes.CDLL(str(library_path()))
    held, whole, long = ctypes.c_void_p, ctypes.c_int32, ctypes.c_int64
    library.gsd_state_bytes.restype = library.gsd_run.restype = library.gsd_reach.restype = library.gsd_action.restype = long
    library.gsd_open.argtypes = [held, whole, held, held]
    library.gsd_weigh.argtypes = [held, whole, whole, ctypes.POINTER(long)]
    library.gsd_run.argtypes = library.gsd_reach.argtypes = [held, ctypes.c_double, long]
    library.gsd_action.argtypes = [held]
    library.gsd_edges.argtypes = [held, held]
    return library


class FixedLinks:
    def __init__(self, n: int, edges, seed):
        if n % 2 or not 2 * (LINKS + 1) <= n <= LARGEST:
            raise ValueError(f"the model of fixed links runs an even number of nodes to {LARGEST}, not {n}")
        self.n, self._made = n, _library()
        self._state = ctypes.create_string_buffer(self._made.gsd_state_bytes())
        whole = np.array([(min(e), max(e)) for e in edges], dtype=np.int32).ravel()
        words = np.random.SeedSequence(seed).generate_state(4, np.uint64)
        if len(whole) != LINKS * n or self._made.gsd_open(self._state, n, whole.ctypes.data, words.ctypes.data):
            raise ValueError("not a graph of two sides with four links a node")

    @property
    def action(self) -> int:
        return int(self._made.gsd_action(self._state))

    def run(self, beta: float, proposals: int) -> int:
        return int(self._made.gsd_run(self._state, float(beta), int(proposals)))

    def reach(self, beta: float, most: int) -> int:
        return int(self._made.gsd_reach(self._state, float(beta), int(most)))

    def weigh(self, i: int, j: int) -> int | None:
        change = ctypes.c_int64()
        return int(change.value) if self._made.gsd_weigh(self._state, i, j, ctypes.byref(change)) else None

    def edges(self) -> list[tuple[int, int]]:
        out = np.zeros(LINKS * self.n, dtype=np.int32)
        self._made.gsd_edges(self._state, out.ctypes.data)
        return [(int(u), int(v)) for u, v in out.reshape(-1, 2)]


def faults(sides: np.ndarray) -> int:
    left, right = sides @ sides.T, sides.T @ sides
    over = sum(int((np.triu(pairs, 1) > 2).sum()) for pairs in (left, right))
    squares = (left @ sides) - 2 * LINKS + 1
    return over + int(((squares > LINKS - 2) & (sides > 0)).sum())


def random_start(n: int, rng: random.Random) -> list[tuple[int, int]]:
    half = n // 2
    links = [(a, (a + k) % half) for a in range(half) for k in range(LINKS)]
    sides = np.zeros((half, half), dtype=np.int64)
    for a, b in links:
        sides[a, b] = 1

    def switched():
        i, j = rng.randrange(len(links)), rng.randrange(len(links))
        (a, b), (c, d) = links[i], links[j]
        if a == c or b == d or sides[a, d] or sides[c, b]:
            return None
        sides[a, b] = sides[c, d] = 0
        sides[a, d] = sides[c, b] = 1
        links[i], links[j] = (a, d), (c, b)
        return i, j, (a, b), (c, d)

    for _ in range(SHUFFLES * len(links)):
        switched()
    here = faults(sides)
    while here:
        move = switched()
        if move is None:
            continue
        there = faults(sides)
        if there <= here:
            here = there
            continue
        i, j, (a, b), (c, d) = move
        sides[a, d] = sides[c, b] = 0
        sides[a, b] = sides[c, d] = 1
        links[i], links[j] = (a, b), (c, d)
    return [(a, b + half) for a, b in links]


def looks(most: int) -> list[int]:
    out, at = [], float(FIRST_LOOK)
    while at < most:
        out.append(int(at))
        at *= LOOKS_APART
    return [*out, int(most)]


def pieces(n: int, edges) -> int:
    near = [[] for _ in range(n)]
    for u, v in edges:
        near[u].append(v)
        near[v].append(u)
    seen, count = set(), 0
    for root in range(n):
        if root in seen:
            continue
        count += 1
        seen.add(root)
        stack = [root]
        while stack:
            for other in near[stack.pop()]:
                if other not in seen:
                    seen.add(other)
                    stack.append(other)
    return count


def flat(n: int, edges) -> bool:
    near = [set() for _ in range(n)]
    for u, v in edges:
        near[u].add(v)
        near[v].add(u)
    if any(len(links) != LINKS for links in near):
        return False
    for u, v in edges:
        across = [(x, y) for x in near[v] - {u} for y in (near[u] & near[x]) - {v}]
        if len(across) != 2 or any(x in near[u] or y in near[v] for x, y in across):
            return False
    return True


def fixed_run(n: int, seed: int, beta: float, most: int) -> dict:
    graph = FixedLinks(n, random_start(n, random.Random(seed)), [seed, n])
    began = graph.action
    used = graph.reach(beta, most)
    edges = graph.edges()
    return {"began": began / n, "ended": graph.action / n, "proposals": used, "flat": flat(n, edges), "pieces": pieces(n, edges), "edges": edges, "engine": "fixed_links.c"}


def lattice_law() -> dict:
    return next(law["spec"] for law in json.loads(CONTROLS.read_text(encoding="utf-8"))["laws"] if law["label"] == CONTROL)


def free_run(n: int, seed: int, start: str, most: int) -> dict:
    from graph_scale_dynamics.dsl.dsl import fingerprint
    from graph_scale_dynamics.engine.engine import configuration_energy
    from graph_scale_dynamics.measurements import random_starts
    from graph_scale_dynamics.research import film
    from graph_scale_dynamics.research.class_limits import CAP
    from graph_scale_dynamics.services.worker import engine_registry
    spec = lattice_law()
    engine = next(name for name in ENGINES if name in engine_registry.available_engines() and engine_registry.covers(name, {term["op"] for term in spec["terms"]}))
    simulate = engine_registry.simulate_of(engine)
    label = None if start == film.EMPTY else random_starts.drawn_family(fingerprint(spec), start, float(CAP))
    given = {**film.starts_for(start, label, n, seed), **film.work_of(n), "work_budget": 2 ** 62, "only": start, "mean_degree_cap": float(CAP)}
    checkpoint, edges, energy, at = None, [], 0.0, 0
    for at in looks(most):
        made = simulate(spec, n, seed, target_sweeps=max(1, at // n), resume_checkpoint=checkpoint, **given)
        checkpoint = made["sampling_checkpoint"]
        chain = next(chain for chain in checkpoint["chains"] if chain.get("start") == start)
        edges = sorted((min(int(u), int(v)), max(int(u), int(v))) for u, v in chain["edge_list"])
        energy = float(configuration_energy(spec, n, edges)) / n
        if flat(n, edges):
            break
    return {"ended": round(energy, 6), "proposals": at // n * n, "flat": flat(n, edges), "pieces": pieces(n, edges), "edges": edges, "engine": engine}


def one(task: dict) -> dict:
    began = time.monotonic()
    arm, n, seed, most = task["arm"], int(task["n"]), int(task["seed"]), int(task["most"])
    made = (fixed_run(n, seed, task["beta"], most) if arm == FIXED
            else free_run(n, seed, "empty" if arm == FREE_EMPTY else "random", most))
    return {**task, **made, "seconds": round(time.monotonic() - began, 1)}


def middle(rows: list[dict]) -> float | None:
    found = statistics.median(row["proposals"] / row["n"] if row["flat"] else math.inf for row in rows)
    return None if math.isinf(found) else round(found)


def summed(rows: list[dict]) -> list[dict]:
    out = []
    for n in sorted({row["n"] for row in rows}):
        for arm in ARMS:
            here = [row for row in rows if row["arm"] == arm and row["n"] == n]
            if here:
                ended = [row for row in here if row["flat"]]
                whole = sum(row["pieces"] == 1 for row in ended)
                out.append({"arm": arm, "n": n, "runs": len(here), "flat": len(ended), "share": round(len(ended) / len(here), 4),
                            "whole": whole, "one_piece": round(whole / len(ended), 4) if ended else None, "middle": middle(here)})
    return out


def judged(cells: list[dict], criterion: dict) -> list[dict]:
    by = {(cell["arm"], cell["n"]): cell for cell in cells}
    out = []
    for said in criterion["predictions"]:
        cell = by.get((said["arm"], said["n"]), {})
        value = cell.get(said["reading"])
        if said.get("over"):
            other = by.get((said["over"], said["n"]), {}).get(said["reading"])
            value = None if not value or not other else round(value / other, 3)
        low, high = said["between"]
        held = None if value is None else low <= value <= high
        out.append({"id": said["id"], "claim": said["claim"], "value": value, "between": [low, high], "held": held})
    return out


def shown(cells: list[dict], verdicts: list[dict]) -> str:
    lines = [f"{'':28} {'nodes':>5} {'runs':>5} {'finished':>8} {'in one piece':>12} {'middle, proposals a node':>25}"]
    for cell in cells:
        lines.append(f"{cell['arm']:28} {cell['n']:>5} {cell['runs']:>5} {cell['flat']:>8} {cell['whole']:>12} {format(cell['middle'], ',') if cell['middle'] else 'not reached':>25}")
    words = {True: "held", False: "missed", None: "not read"}
    return "\n".join([*lines, *(f"{said['id']}  {words[said['held']]:8} {said['claim']}  (read {said['value']}, said {said['between'][0]} to {said['between'][1]})" for said in verdicts)])


def stops_at_once():
    signal.signal(signal.SIGINT, signal.SIG_DFL)


def tasks_of(design: dict) -> list[dict]:
    return [{"arm": arm, "n": size["n"], "seed": seed, "most": size["proposals_a_node"] * size["n"], "beta": design["beta"]}
            for size in design["sizes"] for seed in range(design["first_seed"], design["first_seed"] + size["seeds"]) for arm in ARMS]


def unfinished(folder: Path, criterion: dict) -> tuple[Path, dict] | None:
    for path in sorted(folder.glob("fixed_links_*.json"), reverse=True):
        held = json.loads(path.read_text(encoding="utf-8"))
        if held.get("contract") == CONTRACT and held.get("criterion") == criterion["committed_utc"] and len(held["rows"]) < held["of"]:
            return path, held
    return None


def run(criterion: dict, folder: Path, workers: int) -> tuple[Path, list[dict], bool]:
    library_path()
    folder.mkdir(parents=True, exist_ok=True)
    tasks, before = tasks_of(criterion["design"]), unfinished(folder, criterion)
    began = time.strftime("%Y-%m-%dT%H-%M-%SZ", time.gmtime())
    out, held = before or (folder / f"fixed_links_{began}.json", {"contract": CONTRACT, "began_utc": began, "of": len(tasks), "criterion": criterion["committed_utc"], "rows": []})
    rows = held["rows"]
    done = {(row["arm"], row["n"], row["seed"]) for row in rows}
    left = [task for task in tasks if (task["arm"], task["n"], task["seed"]) not in done]
    print(f"{len(left)} runs to do, {len(rows)} already done, {workers} at a time", flush=True)
    pool = ProcessPoolExecutor(max_workers=workers, initializer=stops_at_once)
    try:
        for ended in as_completed([pool.submit(one, task) for task in left]):
            last = ended.result()
            rows.append(last)
            rows.sort(key=lambda row: (row["n"], row["arm"], row["seed"]))
            out.with_suffix(".partial").write_text(json.dumps(held), encoding="utf-8")
            out.with_suffix(".partial").replace(out)
            print(f"{len(rows)} of {len(tasks)}: {last['arm']}, seed {last['seed']}: {'finished' if last['flat'] else 'not finished'} after {last['proposals'] / last['n']:,.0f} proposals a node, {last['seconds']:,.0f} s", flush=True)
    except (KeyboardInterrupt, BrokenProcessPool):
        pool.shutdown(wait=False, cancel_futures=True)
        return out, rows, False
    pool.shutdown()
    return out, rows, True


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m graph_scale_dynamics.research.fixed_links")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    parser.add_argument("--read", type=Path)
    args = parser.parse_args(argv)
    criterion = json.loads(CRITERION.read_text(encoding="utf-8"))
    if args.read:
        rows = json.loads(args.read.read_text(encoding="utf-8"))["rows"]
    else:
        out, rows, whole = run(criterion, ROOT / "var" / "readings", args.workers)
        if not whole:
            print(f"stopped with {len(rows)} runs kept; the same command does the rest")
            return 130
        print(f"written: {out}")
    cells = summed(rows)
    print(shown(cells, judged(cells, criterion)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
