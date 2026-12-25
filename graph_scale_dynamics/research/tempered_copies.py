from __future__ import annotations

import ctypes
import functools
from pathlib import Path

import numpy as np

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import heat_bath, shuttled, turned_links

CONTRACT = "gsd-tempered-copies-1"
SOURCE = Path(__file__).with_suffix(".c")
COPIES, HOTTEST, BETWEEN, SWAPS = 6, 0.6, 2000, 0.5
A_WRONG_TRADE = 3
SAID = ("copies of one run at several temperatures, the coldest the law as drawn, each going by the law's own moves; every so many tries two neighbours in temperature trade graphs with the chance that keeps the balance of both. "
        "The coldest copy keeps the same ends, each graph as often in the long run, and says nothing of how long the law takes. Half its tries are swaps, whatever share the law has: that changes the way and not the ends")
_WHOLE, _REAL, _LONG = (np.ctypeslib.ndpointer(kind, flags="C") for kind in (np.int32, np.float64, np.int64))
covers = turned_links.covers


@functools.lru_cache(maxsize=None)
def _library() -> ctypes.CDLL:
    library, whole, real, at, long = shuttled.built(SOURCE, turned_links.SOURCE, flags=turned_links.FLAGS), ctypes.c_int, ctypes.c_double, ctypes.POINTER, ctypes.c_int64
    library.gsd_tempered_run.argtypes = [whole, whole, _WHOLE, _REAL, _REAL, whole, _REAL, _REAL, real, whole, ctypes.c_uint64, long, long, real, real, ctypes.c_char_p, ctypes.c_void_p, _WHOLE, at(whole), at(real), at(long), _LONG, _LONG, _LONG, _REAL]
    return library


def ladder(beta: float, copies: int = COPIES, hottest: float = HOTTEST) -> np.ndarray:
    return beta * np.geomspace(1.0, hottest, copies)


def run(spec: dict, n: int, edges, key: int, *, betas, rounds: int = turned_links.MOST_TRIES, between: int = BETWEEN, goal: float = -np.inf, seconds: float = heat_bath.FOREVER, turns: float = 0.0, swaps: float | None = None, stop_file=None, tally: bool = False,
        fault: int = turned_links.NO_FAULT) -> dict:
    betas = np.array(betas, dtype=float)
    if len(betas) < 2 or (np.diff(betas) >= 0).any() or betas[-1] <= 0 or (tally and n > 6):
        raise ValueError("two copies or more, each warmer than the one before it; each graph's tries are counted up to six nodes")
    graph, beta, mix = turned_links.given(spec, n, edges, swaps)
    if abs(betas[0] - beta) > 1e-12 * beta:
        raise ValueError("the coldest copy is the law as drawn")
    kinds = turned_links.KINDS
    out, counts, asked, traded, mean = np.zeros(n * (n - 1) + 2, dtype=np.int32), *(np.zeros(size, dtype=np.int64) for size in (2 * len(kinds), len(betas), len(betas))), np.zeros(len(betas))
    held = np.zeros((len(betas), 1 << n * (n - 1) // 2)) if tally else None
    count, rise, done = ctypes.c_int(), ctypes.c_double(), ctypes.c_int64()
    why = _library().gsd_tempered_run(*graph, len(betas), betas, mix, float(turns), int(fault), int(key), int(between), int(rounds), float(goal), float(seconds), None if stop_file is None else str(stop_file).encode(),
                                      None if held is None else held.ctypes.data, out, ctypes.byref(count), ctypes.byref(rise), ctypes.byref(done), counts, asked, traded, mean)
    return {"contract": CONTRACT, "edges": [tuple(pair) for pair in out[:2 * count.value].reshape(-1, 2).tolist()], "energy_change": rise.value, "rounds": done.value, "ended": turned_links.ENDED[why], "changes": int(counts[1::2].sum()),
            "tries": int(counts[::2].sum()), "taken": dict(zip(kinds, counts[1::2].tolist(), strict=True)), "betas": betas.tolist(), "traded": (traded[:-1] / np.maximum(asked[:-1], 1)).round(4).tolist(), "mean_energy_change": mean.tolist(),
            **({} if held is None else {"tries_on": held})}


def way(spec: dict, n: int, seed: int, *, floor: float, seconds: float, copies: int = COPIES, hottest: float = HOTTEST, between: int = BETWEEN, turns: float = 0.0, swaps: float | None = SWAPS) -> dict:
    found = run(spec, n, [], seed, betas=ladder(float(spec["dynamics"]["beta"]), copies, hottest), between=between, goal=floor - E.configuration_energy(spec, n, []) + 1e-6, seconds=seconds, turns=turns, swaps=swaps)
    return {"edges": found["edges"], "changes": found["changes"], "gone_through": found["changes"], "tries": found["tries"], "traded": found["traded"]}


def turned_way(spec: dict, n: int, seed: int, *, floor: float, seconds: float) -> dict:
    return way(spec, n, seed, floor=floor, seconds=seconds, turns=turned_links.TURNS, swaps=None)


__all__ = ["BETWEEN", "CONTRACT", "COPIES", "HOTTEST", "SAID", "SWAPS", "covers", "ladder", "run", "turned_way", "way"]
