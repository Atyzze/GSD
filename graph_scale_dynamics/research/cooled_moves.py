from __future__ import annotations

import ctypes
import functools
import math
import os
import time
from copy import deepcopy
from pathlib import Path

import numpy as np

from graph_scale_dynamics.research import babe_draws as D
from graph_scale_dynamics.research import babe_moves as B
from graph_scale_dynamics.research import heat_bath, shuttled
from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.research import sheet_moves as S

CONTRACT = "gsd-cooled-moves-1"
SOURCE = Path(__file__).with_suffix(".c")
REMEMBERED = 1 << 15
ENDED = (*Q.ENDED, "room", "held", "busy")
HELD, ROOM, AT_REST, TARGET, EVENTS, BUSY, DEAR = "held", "room", "at_rest", "target", "events", "busy", "dear"
MEMORY, DRAWS, ENGINES = "memory", "draws", "engines"
WORTH, LOOKED_AGAIN, STAYS = 3000, 1 << 11, 1 << 15
NEVER_BUSY = 1 << 62
AS_COLD_AS, SWAPS_TO = 4.0, 8
ONE_BY_ONE, FEWEST, AT_A_TIME, SAME = 32, 64, 1 << 14, 1e-6
BY_THE_ENGINES_TO = 128
SAID = ("the law's own moves with none of the refused ones made, at a temperature that may change along the run: a list of stages, each a temperature and the sweep it lasts to. How long the next change takes is drawn afresh where a stage ends, which changes nothing, since a wait has no memory. "
        "For a283415b and laws that differ from it in what a node's links cost only, the babe engine weighs each graph the first time it is met and the graphs passed are remembered, each with its chance to change and a few changes drawn ahead, so that coming back to one costs next to nothing; while nearly every graph is new the engine that draws its moves makes the run instead (research/babe_draws.py), whose chances are the same move by move; "
        f"to {BY_THE_ENGINES_TO} nodes, and every other law, is run by the engines of services/worker/quiet_engines.py, stage by stage. It says when the lowest energy is first reached, and of the time after that how much is spent on it. Its random numbers are its own, so its runs are no runs of the fleet's")
_WHOLE, _REAL, _LONG = (np.ctypeslib.ndpointer(kind, flags="C") for kind in (np.int32, np.float64, np.int64))


def at_beta(spec: dict, beta: float) -> dict:
    new = deepcopy(spec)
    new["dynamics"]["beta"] = float(beta)
    new["dynamics"].pop("cooling", None)
    return new


def remembers(spec: dict, n: int) -> bool:
    return not bool(spec["dynamics"].get("zero_temperature")) and B.covers(at_beta(spec, AS_COLD_AS), n)


def covers(spec: dict, n: int) -> bool:
    return not bool(spec["dynamics"].get("zero_temperature")) and (remembers(spec, n) or (int(n) <= Q.LARGEST and Q.covers(spec)))


@functools.lru_cache(maxsize=None)
def _library() -> ctypes.CDLL:
    if S.lacking():
        raise RuntimeError(f"this engine needs a processor with {', '.join(S.lacking())}, which this one has not")
    library, whole, real, at, long = shuttled.built(SOURCE, B.SOURCE, B.CORE, Q.SOURCE, flags=B.FLAGS), ctypes.c_int, ctypes.c_double, ctypes.POINTER, ctypes.c_int64
    library.gsd_cooled_run.argtypes = [whole, whole, _WHOLE, _REAL, _REAL, _REAL, _REAL, ctypes.c_uint64, whole, _REAL, _REAL, real, real, real, real, whole, real, ctypes.c_char_p, whole, whole, long, long, at(real), at(real), at(real), _REAL, at(long),
                                       _REAL, _WHOLE, at(whole), _WHOLE, at(whole), _LONG, at(whole)]
    return library


def _stages(stages) -> tuple[np.ndarray, np.ndarray]:
    until, beta = np.array([math.inf if to is None else float(to) for to, _beta in stages]), np.array([float(beta) for _to, beta in stages])
    if not len(until) or (np.diff(until) <= 0).any() or until[0] <= 0 or not (np.isfinite(beta) & (beta > 0)).all():
        raise ValueError("a profile is one stage or more, each to a later sweep than the one before it, at a temperature above nought")
    until[-1] = math.inf
    return until, beta


class _Went:
    def __init__(self, n: int, edges, stages: int):
        self.n, self.edges, self.last, self.energy, self.first, self.first_edges = int(n), np.asarray(edges, dtype=np.int32).reshape(-1, 2), 0.0, 0.0, -1.0, None
        self.there, self.left_it, self.stage, self.told, self.ended = np.zeros(2), 0, np.zeros((stages, 5)), np.zeros(3, dtype=np.int64), None


def _remembering(went: _Went, spec: dict, key: int, until, beta, goal, held_times, held_least, target, most_edges, seconds, stop_file, remembered, check, quiet_to, most) -> None:
    n, room = went.n, np.zeros(8 * went.n + 16, dtype=np.int32)
    law = heat_bath._graph(spec, n, [], B.LARGEST)
    mix = np.array([float(spec["dynamics"]["move_mix"].get(kind) or 0.0) for kind in ("add", "delete", "swap")])
    given, first_edges = np.ascontiguousarray(went.edges).reshape(-1) if len(went.edges) else np.zeros(2, dtype=np.int32), np.zeros_like(room)
    last, energy, first, left_it = ctypes.c_double(went.last), ctypes.c_double(went.energy), ctypes.c_double(went.first), ctypes.c_int64(0)
    m, m_first, why, told, stage = ctypes.c_int(), ctypes.c_int(-1), ctypes.c_int(), np.zeros(3, dtype=np.int64), np.zeros(went.stage.size)
    _library().gsd_cooled_run(n, len(went.edges), given, *law[3:], mix / mix.sum(), int(key) & (1 << 64) - 1, len(until), until, beta, float(goal), float(held_times), float(held_least), float(target), int(most_edges), float(seconds),
                              None if stop_file is None else os.fsencode(str(stop_file)), int(remembered), int(check), int(quiet_to), int(most), ctypes.byref(last), ctypes.byref(energy), ctypes.byref(first), went.there, ctypes.byref(left_it), stage, room, ctypes.byref(m),
                              first_edges, ctypes.byref(m_first), told, ctypes.byref(why))
    if why.value < 0:
        raise ArithmeticError("the moves held after going on from a remembered graph are not those of the whole graph")
    went.edges, went.last, went.energy, went.first = room[:2 * m.value].reshape(-1, 2).copy(), last.value, energy.value, first.value
    if m_first.value >= 0:
        went.first_edges = first_edges[:2 * m_first.value].reshape(-1, 2).copy()
    went.left_it += left_it.value
    went.stage += stage.reshape(-1, 5)
    went.told += told
    went.ended = ENDED[why.value]


def _held_to(first: float, held_times: float, held_least: float) -> float:
    return math.inf if first < 0 else first + max(held_times * first, held_least)


def _by_the_engines(spec: dict, n: int, edges: np.ndarray, key: int, *, most: int, **given) -> dict:
    from graph_scale_dynamics.services.worker import quiet_engines
    made = quiet_engines.run(spec, n, [tuple(edge) for edge in edges.tolist()], key, most=min(most, Q.LOGGED), log=True, **given)
    return {"when": np.array([one[0] for one in made["log"]], dtype=float), "price": np.array([one[1] for one in made["log"]], dtype=float), "who": [one[2] for one in made["log"]], "edges": np.array(made["edges"], dtype=np.int32).reshape(-1, 2), "ended": made["ended"]}


def _by_draws(spec: dict, n: int, edges: np.ndarray, key: int, *, moves_to: float, last: float, most: int, most_edges: int, seconds: float, stop_file=None) -> dict:
    given = D._given(at_beta(spec, max(AS_COLD_AS, float(spec["dynamics"]["beta"]))), n, edges, True)
    given[5] = float(spec["dynamics"]["beta"])
    who, what, out, none = np.zeros(5 * most + 5, dtype=np.int32), np.zeros(2 * most + 2), np.empty(8 * n + 16, dtype=np.int32), np.zeros(2)
    kinds, ways = np.zeros(len(D.KINDS), dtype=np.int64), np.zeros(2 * len(D.WAYS), dtype=np.int64)
    count, why, events, at, change, bound = ctypes.c_int(), ctypes.c_int(), ctypes.c_int64(), ctypes.c_double(float(last)), ctypes.c_double(), ctypes.c_double()
    D._library().gsd_draws_one_by_one(0)
    D._library().gsd_draws_run(*given, int(key), 0, float(moves_to), int(most), min(most_edges, n * D.FULLEST // 2), float(seconds), None if stop_file is None else os.fsencode(str(stop_file)), 0, none, none, who.ctypes.data, what.ctypes.data, out,
                               *(ctypes.byref(one) for one in (count, at, change, events, bound)), kinds, ways, ctypes.byref(why))
    made = events.value
    dear = made == most and made >= LOOKED_AGAIN and int(ways[:len(D.WAYS)].sum()) > WORTH * made
    return {"when": what[:2 * made:2].copy(), "price": what[1:2 * made:2].copy(), "who": who[:5 * made].reshape(-1, 5), "edges": out[:2 * count.value].reshape(-1, 2).copy(), "ended": DEAR if dear else D.ENDED[why.value]}


def _change_by_change(went: _Went, spec: dict, key: int, until, beta, goal, held_times, held_least, target, most_edges, seconds, stop_file, made_by, most: int | None = None, in_all: int = heat_bath.NO_LIMIT) -> None:
    from graph_scale_dynamics.research.race import followed
    made, went.ended, clock, at_a_time = 0, None, processor_clock(), FEWEST
    while went.ended is None and (most is None or made < most):
        stage = int(np.searchsorted(until, went.last, side="right"))
        stop = min(until[stage], target, _held_to(went.first, held_times, held_least))
        given = went.edges
        part = made_by(at_beta(spec, beta[stage]), went.n, given, (key + stage * 0x9E3779B9) & (1 << 64) - 1, moves_to=stop, last=went.last, most=at_a_time if most is None else min(at_a_time, most - made), most_edges=most_edges,
                       seconds=max(0.0, seconds - clock()), stop_file=stop_file)
        at_a_time = min(AT_A_TIME if made_by is _by_the_engines else LOOKED_AGAIN, 2 * at_a_time)
        whens, who, energies = part["when"], part["who"], went.energy + np.append(0.0, np.cumsum(part["price"]))
        there = np.flatnonzero(np.abs(energies[1:] - goal) < SAME)
        kept, comes = len(whens), went.first < 0 and len(there) > 0
        first = float(whens[there[0]]) if comes else went.first
        held_to = _held_to(first, held_times, held_least)
        if comes:
            kept = max(int(there[0]) + 1, int(np.searchsorted(whens, held_to, side="right")))
        rests = part["ended"] in (TARGET, AT_REST) and kept == len(whens)
        end = min(stop, held_to) if rests or kept < len(whens) else float(whens[-1]) if len(whens) else went.last
        if math.isinf(end):
            went.ended, end = AT_REST, went.last if not kept else float(whens[kept - 1])
        since, to = np.append(went.last, whens[:kept]), np.append(whens[:kept], end)
        here, on_goal, above = to - since, np.abs(energies[:kept + 1] - goal) < SAME, energies[:kept + 1] - goal
        after = np.zeros(kept + 1, dtype=bool) if first < 0 else since >= first
        went.stage[stage] += (here.sum(), here[on_goal].sum(), float((above * here).sum()), kept, comes)
        went.there += (here[after].sum(), here[after & on_goal].sum())
        went.left_it += int((after & on_goal)[:kept].sum())
        went.told[0] += kept
        made += kept
        if comes:
            went.first_edges = np.array(followed(given.tolist(), [tuple(map(int, one)) for one in who[:int(there[0]) + 1]]), dtype=np.int32).reshape(-1, 2)
        went.edges = part["edges"] if kept == len(whens) else np.array(followed(given.tolist(), [tuple(map(int, one)) for one in who[:kept]]), dtype=np.int32).reshape(-1, 2)
        went.first, went.last, went.energy = first, end, float(energies[kept])
        if went.ended is None:
            went.ended = HELD if first >= 0 and end >= held_to else TARGET if end >= target else EVENTS if went.told[0] >= in_all else part["ended"] if part["ended"] not in (EVENTS, TARGET, AT_REST) else None


def processor_clock():
    began = time.process_time()
    return lambda: time.process_time() - began


def left_out_at_most(spec: dict, stage: np.ndarray, beta) -> float:
    mix = spec["dynamics"]["move_mix"]
    share = float(mix.get("swap") or 0.0) / sum(float(value) for value in mix.values())
    return float(sum(row[0] * share * math.exp(-SWAPS_TO * at) for row, at in zip(stage, beta, strict=True) if SWAPS_TO * at < -math.log(1e-13)))


def run(spec: dict, n: int, edges, key: int, *, stages, goal: float, held_times: float = 0.0, held_least: float = 0.0, target: float = math.inf, cap: float | None = None, seconds: float = heat_bath.FOREVER, stop_file=None,
        remembered: int = REMEMBERED, check: bool = False, most: int = heat_bath.NO_LIMIT, only: str | None = None) -> dict:
    if not covers(spec, n):
        raise ValueError(f"no engine here makes this law's runs at {int(n):,} nodes")
    until, beta = _stages(stages)
    until, target, held_least = until * n, float(target) * n, float(held_least) * n
    went, clock, part = _Went(n, edges, len(until)), processor_clock(), 0
    most_edges = min(n * (n - 1) // 2, 40 * n if cap is None else int(float(cap) * n / 2))
    given = (until, beta, float(goal), float(held_times), held_least, target, most_edges)
    if abs(went.energy - goal) < SAME:
        went.first, went.first_edges = 0.0, went.edges
    by_memory = remembers(spec, n) and (int(n) > BY_THE_ENGINES_TO if only is None else only != ENGINES)
    by, quiet_to, dear_before = only or (DRAWS if by_memory else ENGINES), NEVER_BUSY if only == MEMORY else 0, False
    while went.ended is None:
        key_here, left = (int(key) * 0x9E3779B97F4A7C15 + part) & (1 << 64) - 1, seconds - clock()
        if by == MEMORY:
            _remembering(went, spec, key_here, *given, left, stop_file, remembered, check, quiet_to, int(most) - int(went.told[0]))
        else:
            _change_by_change(went, spec, key_here, *given, left, stop_file, _by_draws if by == DRAWS else _by_the_engines, ONE_BY_ONE if by_memory and by == ENGINES else None, int(most))
        if by_memory and went.ended in (None, ROOM, BUSY, DEAR):
            if only is None:
                by, quiet_to, dear_before = (ENGINES if went.ended == ROOM else MEMORY if went.ended == DEAR else DRAWS), STAYS if went.ended == DEAR and dear_before else 0, went.ended == DEAR or dear_before
            else:
                by = ENGINES if went.ended == ROOM else only
            went.ended = None
        part += 1
    first = None if went.first < 0 else went.first / n
    return {"contract": CONTRACT, "edges": [tuple(pair) for pair in went.edges.tolist()], "energy_change": went.energy, "sweeps": went.last / n, "ended": went.ended, "first": first, "first_edges": None if went.first_edges is None else [tuple(pair) for pair in went.first_edges.tolist()],
            "after": went.there[0] / n, "held": None if went.there[0] <= 0 else went.there[1] / went.there[0], "left_it": int(went.left_it), "changes": int(went.told[0]), "weighed": int(went.told[1]), "parts": part, "seconds": round(clock(), 4),
            "left_out_at_most": left_out_at_most(spec, went.stage, beta) if by_memory else 0.0,
            "stages": [{"beta": at, "sweeps": row[0] / n, "held": None if row[0] <= 0 else row[1] / row[0], "above": None if row[0] <= 0 else row[2] / row[0], "changes": int(row[3]), "first_here": bool(row[4])} for at, row in zip(beta.tolist(), went.stage.tolist(), strict=True)]}


__all__ = ["CONTRACT", "DRAWS", "ENDED", "ENGINES", "MEMORY", "REMEMBERED", "SAID", "at_beta", "covers", "left_out_at_most", "remembers", "run"]
