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

from graph_scale_dynamics.research import heat_bath

CONTRACT = "gsd-quiet-moves-1"
SOURCE = Path(__file__).with_suffix(".c")
LARGEST = 4096
LEFT_OUT = 1e-13
FLAGS = ("-O3", "-fPIC", "-shared", "-std=gnu11")
ENDED = ("target", "events", "mean_degree_cap", "seconds", "at_rest")
KINDS = ("added", "deleted", "swapped", "added_nearby", "deleted_nearby")
SAID = ("the engine's own law of motion with no refused move made: every move the graph can take is held with its chance of being asked for and taken, how many tries are refused before the next one is drawn "
        "from their sum, and one of them is then taken. After it only the moves near it are weighed again. It draws other random numbers than the engines, so its runs are no runs of theirs. A move whose chance "
        "of being taken once it is asked for is under one in ten trillion is left out")
_WHOLE, _REAL, _LONG = (np.ctypeslib.ndpointer(kind, flags="C") for kind in (np.int32, np.float64, np.int64))


def covers(spec: dict) -> bool:
    return heat_bath.covers(spec) and (spec.get("dynamics") or {}).get("kind", "equilibrium") == "equilibrium"


@functools.lru_cache(maxsize=None)
def _library() -> ctypes.CDLL:
    built = heat_bath.BUILT / f"libgsd_quiet_moves-{hashlib.sha256(SOURCE.read_bytes() + ' '.join(FLAGS).encode()).hexdigest()[:16]}.so"
    if not built.is_file():
        compiler = shutil.which(os.environ.get("CC") or "cc") or shutil.which("gcc")
        if compiler is None:
            raise RuntimeError("the quiet moves need a C compiler, and this machine has none")
        built.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=built.parent) as scratch:
            made = Path(scratch) / built.name
            done = subprocess.run([compiler, *FLAGS, "-o", str(made), str(SOURCE), "-lm"], capture_output=True, text=True)
            if done.returncode != 0:
                raise RuntimeError(f"the quiet moves did not compile: {done.stderr.strip()[:2000]}")
            made.replace(built)
    library, whole, real, at = ctypes.CDLL(str(built)), ctypes.c_int, ctypes.c_double, ctypes.POINTER
    graph = [whole, whole, _WHOLE, _REAL, _REAL, _REAL, real, whole, _REAL, real]
    library.gsd_quiet_moves.argtypes, library.gsd_quiet_moves.restype = [*graph, ctypes.c_long, _WHOLE, _REAL], ctypes.c_long
    library.gsd_quiet_run.argtypes = [*graph, ctypes.c_uint64, whole, real, ctypes.c_int64, whole, real, whole, _REAL, _REAL, _WHOLE, at(whole), at(real), at(real), at(ctypes.c_int64), at(real), at(real),
                                      _LONG, at(whole)]
    return library


def _given(spec: dict, n: int, edges) -> list:
    dynamics = spec["dynamics"]
    if not covers(spec):
        raise ValueError("this law has a term or a dynamics the quiet moves do not count")
    held = heat_bath._graph(spec, n, edges, LARGEST)
    held[2] = np.array([tuple(edge) for edge in edges] or [(0, 0)], dtype=np.int32).reshape(-1)
    mix = np.array([float(dynamics["move_mix"].get(kind) or 0.0) for kind in ("add", "delete", "swap")])
    return [*held, float(dynamics.get("beta") or 0.0), int(bool(dynamics.get("zero_temperature"))), mix / mix.sum(), float(dynamics.get("locality") or 0.0)]


def moves(spec: dict, n: int, edges, *, room: int = 1 << 16) -> list[dict]:
    given = _given(spec, n, edges)
    while True:
        who, what = np.zeros(5 * room, dtype=np.int32), np.zeros(2 * room)
        count = _library().gsd_quiet_moves(*given, room, who, what)
        if count <= room:
            break
        room = int(count)
    return [{"off": ((a, b), (c, d)), "on": ((a, c), (b, d)), "change": change, "chance": chance} if kind else {"toggle": (a, b), "change": change, "chance": chance}
            for (kind, a, b, c, d), (change, chance) in zip(who.reshape(-1, 5)[:count].tolist(), what.reshape(-1, 2)[:count].tolist(), strict=True)]


def run(spec: dict, n: int, edges, seed: int, *, moves_to: float, moves_from: float = 0.0, most: int = heat_bath.NO_LIMIT, cap: float | None = None, seconds: float = heat_bath.FOREVER, marks=(),
        check: bool = False) -> dict:
    asked = np.array([float(mark) for mark in marks] or [0.0])
    seen, out, kinds = np.full(2 * len(asked), np.nan), np.zeros(80 * n + 4, dtype=np.int32), np.zeros(len(KINDS), dtype=np.int64)
    count, why, events = ctypes.c_int(), ctypes.c_int(), ctypes.c_int64()
    at, change, last, left = (ctypes.c_double(value) for value in (float(moves_from), 0.0, 0.0, 0.0))
    _library().gsd_quiet_run(*_given(spec, n, edges), int(seed), int(check), float(moves_to), int(most), min(n * (n - 1) // 2, 40 * n if cap is None else int(float(cap) * n / 2)), float(seconds), len(marks), asked, seen, out,
                             *(ctypes.byref(one) for one in (count, at, change, events, last, left)), kinds, ctypes.byref(why))
    if why.value < 0:
        raise ArithmeticError("the moves weighed again near a change are not those of the whole graph")
    return {"contract": CONTRACT, "edges": [tuple(pair) for pair in out[:2 * count.value].reshape(-1, 2).tolist()], "moves": at.value, "energy_change": change.value, "events": events.value, "last_event": last.value,
            "chance_left": left.value, "taken": dict(zip(KINDS, kinds.tolist(), strict=True)), "ended": ENDED[why.value],
            "seen": [{"moves": mark, "edges": int(m), "energy_change": e} for mark, (m, e) in zip(asked.tolist(), seen.reshape(-1, 2).tolist(), strict=True) if len(marks) and m == m]}


__all__ = ["CONTRACT", "ENDED", "KINDS", "LARGEST", "LEFT_OUT", "SAID", "covers", "moves", "run"]
