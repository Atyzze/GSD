from __future__ import annotations

import ctypes
import functools
import hashlib
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import heat_bath, quiet_moves

CONTRACT = "gsd-shuttled-1"
SOURCE = Path(__file__).with_suffix(".c")
REMEMBERED, ROOM = 256, 256 << 20
ENDED = (*quiet_moves.ENDED, "goal")
SAID = ("the quiet engine's own moves and chances, with the graphs a run goes back and forth among worked out in one: the last few hundred graphs are held with the chance of each to go to each, and when and by which of them the run leaves "
        "them is drawn at once, together with how often it stood on each. It keeps the same way: a graph not seen before is reached as often, after as many changes and as many tries, as by the quiet engine, though by other random "
        "numbers, so its runs are no runs of the quiet engine's. A run asked to stop after a number of tries goes its last stretch step by step. Its random numbers are not tied to a run's place, so a run cut and taken up is another run of the same law")
_WHOLE, _REAL, _LONG = (np.ctypeslib.ndpointer(kind, flags="C") for kind in (np.int32, np.float64, np.int64))
covers = quiet_moves.covers


def built(source: Path, *beside: Path, flags=quiet_moves.FLAGS) -> ctypes.CDLL:
    named = hashlib.sha256(b"".join(path.read_bytes() for path in (source, *beside)) + " ".join(flags).encode()).hexdigest()[:16]
    library = heat_bath.BUILT / f"libgsd_{source.stem}-{named}.so"
    if not library.is_file():
        compiler = shutil.which(os.environ.get("CC") or "cc") or shutil.which("gcc")
        if compiler is None:
            raise RuntimeError(f"{source.name} needs a C compiler, and this machine has none")
        library.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=library.parent) as scratch:
            made = Path(scratch) / library.name
            done = subprocess.run([compiler, *flags, "-o", str(made), str(source), "-lm"], capture_output=True, text=True)
            if done.returncode != 0:
                raise RuntimeError(f"{source.name} did not compile: {done.stderr.strip()[:2000]}")
            made.replace(library)
    return ctypes.CDLL(str(library))


@functools.lru_cache(maxsize=None)
def _library() -> ctypes.CDLL:
    library, whole, real, at = built(SOURCE, quiet_moves.SOURCE), ctypes.c_int, ctypes.c_double, ctypes.POINTER
    graph = [whole, whole, _WHOLE, _REAL, _REAL, _REAL, real, whole, _REAL, real]
    library.gsd_shuttled_run.argtypes = [*graph, ctypes.c_uint64, whole, ctypes.c_int64, real, real, ctypes.c_int64, whole, real, ctypes.c_char_p, ctypes.c_void_p, _WHOLE, at(whole), at(real), at(real), at(ctypes.c_int64), at(real),
                                         _LONG, at(whole)]
    library.gsd_shuttled_draws.argtypes, library.gsd_shuttled_draws.restype = [ctypes.c_uint64, whole, real, real, real, ctypes.c_long, _REAL], None
    return library


def draws(kind: str, count: int, key: int, one: float, two: float = 0.0, three: float = 0.0) -> np.ndarray:
    out = np.zeros(int(count))
    _library().gsd_shuttled_draws(int(key), ("binomial", "poisson", "misses").index(kind), float(one), float(two), float(three), len(out), out)
    return out


def run(spec: dict, n: int, edges, key: int, *, moves_to: float, last: float = 0.0, most: int = heat_bath.NO_LIMIT, goal: float = -np.inf, cap: float | None = None, seconds: float = heat_bath.FOREVER, stop_file=None,
        remembered: int = REMEMBERED, room: int = ROOM, tally: bool = False) -> dict:
    if remembered < 4 or (tally and n > 6):
        raise ValueError("it remembers four graphs or more, and counts how often each graph was passed up to six nodes")
    out, told, held = np.zeros(80 * n + 4, dtype=np.int32), np.zeros(3, dtype=np.int64), np.zeros((1 << n * (n - 1) // 2, 2)) if tally else None
    count, why, exits = ctypes.c_int(), ctypes.c_int(), ctypes.c_int64()
    at, change, gone = (ctypes.c_double(value) for value in (float(last), 0.0, 0.0))
    held_links = min(n * (n - 1) // 2, 40 * n if cap is None else int(float(cap) * n / 2))
    _library().gsd_shuttled_run(*quiet_moves._given(spec, n, edges), int(key), int(remembered), int(room), float(moves_to), float(goal), int(most), held_links, float(seconds),
                                None if stop_file is None else os.fsencode(str(stop_file)), None if held is None else held.ctypes.data, out, *(ctypes.byref(one) for one in (count, at, change, exits, gone)), told, ctypes.byref(why))
    if why.value < 0:
        raise ArithmeticError("the run left the graphs it remembers for one of them" if why.value == -2 else "no way out of the graphs it remembers was found where there is one")
    return {"contract": CONTRACT, "edges": [tuple(pair) for pair in out[:2 * count.value].reshape(-1, 2).tolist()], "last": at.value, "energy_change": change.value, "events": exits.value, "gone_through": gone.value,
            "weighed": int(told[0]) + 1, "thinned": int(told[1]), "stretches_drawn_again": int(told[2]), "ended": ENDED[why.value], **({} if held is None else {"passed": held[:, 0], "tries_on": held[:, 1]})}


def way(spec: dict, n: int, seed: int, *, floor: float, seconds: float, remembered: int = REMEMBERED) -> dict:
    empty = E.configuration_energy(spec, n, [])
    found = run(spec, n, [], seed, moves_to=heat_bath.FOREVER, goal=floor - empty + 1e-6, seconds=seconds, remembered=remembered)
    return {"edges": found["edges"], "changes": found["events"], "gone_through": found["gone_through"], "tries": found["last"], "weighed": found["weighed"]}


__all__ = ["CONTRACT", "ENDED", "REMEMBERED", "SAID", "built", "covers", "draws", "run", "way"]
