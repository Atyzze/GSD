from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

from graph_scale_dynamics.services.worker import random_sources

CONTRACT = "gsd-engine-trial-1"
AT_MOST_SECONDS = 180.0
SIZES, CAP = ((64, 200), (256, 60), (1024, 20), (4096, 10)), 32.0
SAID = ("before a fleet runs on an engine other than Rust, the two make the same runs here, one after the other, in a process of its own: every term, at zero temperature and above it, "
        "with moves over the whole graph and near by, from empty and from a random graph; every chain must be the same, or the fleet runs on Rust. Rust draws from the Mersenne Twister alone, so where a study "
        "draws from another source the engine is also set beside the Python reference on that source, and the reference makes the runs where they differ")


def laws() -> list[dict]:
    from graph_scale_dynamics.dsl.dsl import OPERATORS
    found = []
    for at, op in enumerate(sorted(OPERATORS)):
        anchored = "k" in OPERATORS[op]["params"]
        terms = [{"op": op, "params": {"k": 6} if anchored else {}, "coeff": {"c0": 0.4 if anchored else (-0.03, 0.02)[at % 2], "scale": "one"}}]
        if not anchored:
            terms.append({"op": "degree_anchor", "params": {"k": 7}, "coeff": {"c0": 0.5, "scale": "one"}})
        found.append({"dsl_version": 1, "init": "empty", "terms": terms,
                      "dynamics": {"kind": "equilibrium", "zero_temperature": bool(at % 2), "beta": 1.5, "locality": (0.0, 0.6)[at // 2 % 2], "move_mix": {"add": 0.3, "delete": 0.3, "swap": 0.4}, "sweeps": 60}})
    return found


def beside(name: str, known: str, source: str = random_sources.TWISTER) -> dict:
    from graph_scale_dynamics.services.worker.engine_race import digest_of
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    began, runs, apart = time.monotonic(), 0, []
    for spec in laws():
        for seed, (n, sweeps) in enumerate(SIZES if source == random_sources.TWISTER else SIZES[:2], random_sources.first_seed(source)):
            made = [digest_of(simulate_of(engine)(spec, n, seed, target_sweeps=sweeps, mean_degree_cap=CAP)) for engine in (known, name)]
            runs += 1
            if made[0] != made[1]:
                apart.append(f"{spec['terms'][0]['op']} at N={n}")
    return {"contract": CONTRACT, "engine": name, "beside": known, random_sources.KEY_IN_RECORDS: source, "runs": runs, "same": not apart, "apart": apart, "seconds": round(time.monotonic() - began, 1)}


def tried(name: str, known: str, source: str = random_sources.TWISTER, *, root: Path | None = None, at_most: float = AT_MOST_SECONDS) -> dict:
    root = root or Path(__file__).resolve().parents[3]
    try:
        done = subprocess.run([sys.executable, "-m", "graph_scale_dynamics.services.worker.engine_trial", name, known, source], cwd=root, capture_output=True, text=True, timeout=at_most)
    except subprocess.TimeoutExpired:
        return {"contract": CONTRACT, "engine": name, "beside": known, "same": False, "why": f"it had not ended after {at_most:.0f} s"}
    if done.returncode != 0:
        return {"contract": CONTRACT, "engine": name, "beside": known, "same": False, "why": f"its process ended with {done.returncode}: {done.stderr.strip()[-300:]}"}
    return json.loads(done.stdout.splitlines()[-1])


if __name__ == "__main__":
    print(json.dumps(beside(*sys.argv[1:4])))


__all__ = ["AT_MOST_SECONDS", "CONTRACT", "SAID", "SIZES", "beside", "laws", "tried"]
