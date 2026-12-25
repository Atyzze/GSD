from __future__ import annotations

import ctypes
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from graph_scale_dynamics.research import quiet_moves as Q  # noqa: E402

TOLD = ("toggles", "swaps", "different_changes", "most_squares_on_a_link", "most_triangles_on_a_link", "most_links_on_a_node", "swaps_to_weigh")


def law(terms, beta=4.0, mix=(0.425, 0.425, 0.15)) -> dict:
    return {"dsl_version": 1, "init": "empty", "terms": [{"op": op, "params": params, "coeff": {"c0": weight, "scale": "one"}} for op, params, weight in terms],
            "dynamics": {"kind": "equilibrium", "beta": beta, "sweeps": 250, "locality": 0.0, "move_mix": dict(zip(("add", "delete", "swap"), mix, strict=True))}}


LAWS = {"a283415b": law([("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0), ("square_edge_overlap", {}, 1.0)]),
        "ad81c988": law([("degree_anchor", {"k": 5}, 1.0), ("induced_square_count", {}, 1.0), ("square_count", {}, -1.0), ("triangle_count", {}, -9.0), ("triangle_edge_overlap", {}, 3.0)])}


def held(library, spec: dict, n: int, edges) -> dict:
    told = np.zeros(len(TOLD), dtype=np.int64)
    library.gsd_what_is_held(*Q._given(spec, n, edges), told)
    return dict(zip(TOLD, told.tolist(), strict=True))


def main(n: int, parts: int, most: int, seed: int = 5) -> None:
    whole, real = (np.ctypeslib.ndpointer(kind, flags="C") for kind in (np.int32, np.float64))
    with tempfile.TemporaryDirectory() as scratch:
        built = Path(scratch) / "what_is_held.so"
        subprocess.run(["cc", *Q.FLAGS, f"-I{Q.SOURCE.parent}", "-o", str(built), str(HERE / "what_is_held.c"), "-lm"], check=True)
        library = ctypes.CDLL(str(built))
        library.gsd_what_is_held.argtypes = [ctypes.c_int, ctypes.c_int, whole, real, real, real, ctypes.c_double, ctypes.c_int, real, ctypes.c_double, np.ctypeslib.ndpointer(np.int64, flags="C")]
        library.gsd_what_is_held.restype = None
        for name, spec in LAWS.items():
            edges, last = [], 0.0
            for _part in range(parts):
                began = time.process_time()
                made = Q.run(spec, n, edges, seed, moves_to=1e18, last=last, most=most)
                took = 1e6 * (time.process_time() - began)
                edges, last = made["edges"], made["last"]
                print(name, n, f"links {len(edges)} sweeps {last / n:.3g} changes {made['events']} weighed {made['weighed']} us a change {took / max(1, made['events']):.0f} us a weighing {took / max(1, made['weighed']):.0f}",
                      made["ended"], held(library, spec, n, edges), flush=True)


if __name__ == "__main__":
    main(*(int(value) for value in sys.argv[1:]))
