import collections
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.research import babe_moves, closed_sheets, sheet_moves
from graph_scale_dynamics.services.worker import engine_registry

WEIGHTS = {"degree_anchor": 5.0, "induced_square_count": -6.0, "square_edge_overlap": 1.0}
SPEC = dsl.normalize({
    "dsl_version": 1, "init": "empty",
    "terms": [{"op": op, "params": {"k": 4} if op == "degree_anchor" else {}, "coeff": {"c0": weight, "scale": "one"}} for op, weight in WEIGHTS.items()],
    "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "locality": 0.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}})
WARM_UP = 1000
LONG = 1e15


def pieces(nodes, links):
    near = [set() for _ in range(nodes)]
    for a, b in links:
        near[a].add(b)
        near[b].add(a)
    seen, out = set(), []
    for first in range(nodes):
        if first in seen:
            continue
        piece, todo = {first}, [first]
        while todo:
            fresh = near[todo.pop()] - piece
            piece |= fresh
            todo += fresh
        seen |= piece
        at = {node: i for i, node in enumerate(sorted(piece))}
        out.append((len(piece), [(at[a], at[b]) for a, b in links if a in piece]))
    return out


def shape(nodes, links):
    whole = closed_sheets.read(nodes, links)
    if whole:
        return f"{whole['name']} {whole['width']} x {whole['length']:.4g}"
    said = []
    for size, own in pieces(nodes, links):
        sheet = closed_sheets.read(size, own)
        said.append(f"{sheet['name']} of {size}" if sheet else f"no sheet of {size}")
    return " + ".join(sorted(said))


class Run:
    def __init__(self, nodes, seed):
        made = engine_registry.simulate_of("vector")(SPEC, nodes, seed, target_sweeps=WARM_UP, only="empty", mean_degree_cap=32.0)
        chain = made["sampling_checkpoint"]["chains"][0]
        self.engine = sheet_moves if nodes <= 128 else babe_moves
        self.nodes, self.key, self.lowest = nodes, seed + 10**6, -4.0 * nodes
        self.links, self.energy, self.at, self.changes = [tuple(one) for one in chain["edge_list"]], float(chain["energy"]), float(WARM_UP * nodes), 0

    def step(self, most, until=LONG):
        part = self.engine.run(SPEC, self.nodes, self.links, self.key, moves_to=until, last=self.at, most=most, log=True)
        return part, part["log"]

    def take(self, part, log):
        self.energy += sum(change for _, change, _ in log)
        self.links, self.at, self.changes = part["edges"], part["last"], self.changes + len(log)

    def lowest_reached(self):
        return self.energy < self.lowest + 1e-6

    def grow(self, seconds):
        stop, most = time.time() + seconds, 2000 if self.nodes <= 128 else 20000
        while not self.lowest_reached() and time.time() < stop:
            part, log = self.step(most)
            here = self.energy
            for i, (_, change, _) in enumerate(log, 1):
                here += change
                if here < self.lowest + 1e-6:
                    part, log = self.step(i) if i < len(log) else (part, log)
                    break
            self.take(part, log)

    def follow(self, sweeps):
        end, now, held, whole, path = self.at + sweeps * self.nodes, shape(self.nodes, self.links), collections.Counter(), 0.0, []
        path.append((self.at / self.nodes, now))
        began, highest = self.at, 0.0
        while self.at < end:
            part, log = self.step(1, end)
            then = log[0][0] if log else end
            if self.lowest_reached():
                held[now] += (then - self.at) / self.nodes
                whole += then - self.at
            if not log:
                break
            self.take(part, log)
            highest = max(highest, self.energy - self.lowest)
            if self.lowest_reached():
                found = shape(self.nodes, self.links)
                if found != now:
                    path.append((self.at / self.nodes, found))
                now = found
        return {"by": dict(held), "steps": len(path) - 1, "low": whole / (end - began), "high": highest, "path": path}


if __name__ == "__main__":
    nodes, first, runs, followed, seconds = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
    for seed in range(first, first + runs):
        run = Run(nodes, seed)
        run.grow(seconds)
        row = {"n": nodes, "seed": seed, "there": run.lowest_reached(), "sweeps": run.at / nodes, "changes": run.changes, "energy": run.energy, "shape": shape(nodes, run.links)}
        if row["there"] and followed:
            row.update(run.follow(followed))
        print(json.dumps(row), flush=True)
