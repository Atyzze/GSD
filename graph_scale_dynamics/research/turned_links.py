from __future__ import annotations

import ctypes
import functools
import platform
from pathlib import Path

import numpy as np

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import heat_bath, quiet_moves, shuttled

CONTRACT = "gsd-turned-links-1"
SOURCE = Path(__file__).with_suffix(".c")
LARGEST = 64
TURNS = 0.5
MOST_TRIES = 2 ** 62
FLAGS = (*quiet_moves.FLAGS, *(("-mpopcnt",) if platform.machine() in ("x86_64", "AMD64") else ()))
ENDED = ("target", "goal", "seconds", "stopped", "changes")
KINDS = ("added", "deleted", "swapped", "turned_across", "turned_round")
NO_FAULT, WAYS_BACK_LEFT_OUT, LINKS_LEFT_OUT = range(3)
SAID = ("the law's own moves, refused ones made too, and beside them two that turn a link: one out and one in as one move. Across: the link between two nodes goes to two of their common neighbours that are not linked. Round: one end of a link "
        "goes to a neighbour of that end. Each is taken with the chance that keeps the balance, the ways out and the ways back counted. With turns it keeps the same ends, each graph as often in the long run, and says nothing of how long a law "
        "takes. With none it is the law's own way of moving, try by try")
_WHOLE, _REAL, _LONG = (np.ctypeslib.ndpointer(kind, flags="C") for kind in (np.int32, np.float64, np.int64))


def covers(spec: dict) -> bool:
    dynamics = spec.get("dynamics") or {}
    return quiet_moves.covers(spec) and "degree_neighbor_gradient" not in {term["op"] for term in spec["terms"]} and not dynamics.get("zero_temperature") and not dynamics.get("locality") and float(dynamics.get("beta") or 0) > 0


@functools.lru_cache(maxsize=None)
def _library() -> ctypes.CDLL:
    library, whole, real, at = shuttled.built(SOURCE, flags=FLAGS), ctypes.c_int, ctypes.c_double, ctypes.POINTER
    library.gsd_turned_run.argtypes = [whole, whole, _WHOLE, _REAL, _REAL, real, _REAL, real, whole, ctypes.c_uint64, ctypes.c_int64, ctypes.c_int64, real, real, ctypes.c_char_p, ctypes.c_void_p, _WHOLE, at(whole), at(real), at(ctypes.c_int64), _LONG]
    library.gsd_turned_change.argtypes, library.gsd_turned_change.restype = [whole, whole, _WHOLE, _REAL, _REAL, whole, whole], real
    return library


def given(spec: dict, n: int, edges, swaps: float | None = None) -> tuple[list, float, np.ndarray]:
    if not covers(spec):
        raise ValueError("it runs laws at a temperature above nought, without a locality, whose terms the quiet moves count, the neighbour gradient left out")
    n, m, listed, coupling, degree_change, _size = heat_bath._graph(spec, n, edges, LARGEST)
    mix = np.array([float(spec["dynamics"]["move_mix"].get(kind) or 0.0) for kind in ("add", "delete", "swap")])
    if min(mix[:2]) <= 0:
        raise ValueError("a law that never adds or never takes out a link does not reach every graph")
    mix = mix / mix.sum() if swaps is None else np.array([*(mix[:2] / mix[:2].sum() * (1 - float(swaps))), float(swaps)])
    return [n, m, listed, coupling[:6].copy(), degree_change], float(spec["dynamics"]["beta"]), mix


def change(spec: dict, n: int, edges, a: int, b: int) -> float:
    return float(_library().gsd_turned_change(*given(spec, n, edges)[0], int(a), int(b)))


def run(spec: dict, n: int, edges, key: int, *, tries: int = MOST_TRIES, most: int = MOST_TRIES, goal: float = -np.inf, seconds: float = heat_bath.FOREVER, turns: float = TURNS, swaps: float | None = None, stop_file=None, tally: bool = False, fault: int = NO_FAULT) -> dict:
    if not 0 <= turns < 1 or not 0 <= (swaps or 0) < 1 or (tally and n > 6):
        raise ValueError("the share of turns and that of swaps lie in [0, 1), and each graph's tries are counted up to six nodes")
    graph, beta, mix = given(spec, n, edges, swaps)
    out, counts, held = np.zeros(n * (n - 1) + 2, dtype=np.int32), np.zeros(2 * len(KINDS), dtype=np.int64), np.zeros(1 << n * (n - 1) // 2) if tally else None
    count, rise, done = ctypes.c_int(), ctypes.c_double(), ctypes.c_int64()
    why = _library().gsd_turned_run(*graph, beta, mix, float(turns), int(fault), int(key), int(tries), int(most), float(goal), float(seconds), None if stop_file is None else str(stop_file).encode(), None if held is None else held.ctypes.data,
                                    out, ctypes.byref(count), ctypes.byref(rise), ctypes.byref(done), counts)
    return {"contract": CONTRACT, "edges": [tuple(pair) for pair in out[:2 * count.value].reshape(-1, 2).tolist()], "energy_change": rise.value, "tries": done.value, "ended": ENDED[why], "changes": int(counts[1::2].sum()),
            "tried": dict(zip(KINDS, counts[::2].tolist(), strict=True)), "taken": dict(zip(KINDS, counts[1::2].tolist(), strict=True)), **({} if held is None else {"tries_on": held})}


def way(spec: dict, n: int, seed: int, *, floor: float, seconds: float, turns: float = TURNS, swaps: float | None = None) -> dict:
    found = run(spec, n, [], seed, goal=floor - E.configuration_energy(spec, n, []) + 1e-6, seconds=seconds, turns=turns, swaps=swaps)
    return {"edges": found["edges"], "changes": found["changes"], "gone_through": found["changes"], "tries": found["tries"], "taken": found["taken"]}


def plainly(spec: dict, n: int, seed: int, *, floor: float, seconds: float) -> dict:
    return way(spec, n, seed, floor=floor, seconds=seconds, turns=0.0)


__all__ = ["CONTRACT", "ENDED", "KINDS", "LARGEST", "SAID", "TURNS", "change", "covers", "plainly", "run", "way"]
