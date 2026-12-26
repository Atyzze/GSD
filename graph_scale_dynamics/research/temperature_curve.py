from __future__ import annotations

import ctypes
import hashlib
import math
import os
import time
from copy import deepcopy

import numpy as np

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.measurements import random_starts
from graph_scale_dynamics.research import babe_draws as D
from graph_scale_dynamics.research import babe_late as L
from graph_scale_dynamics.research import closed_sheets, heat_bath
from graph_scale_dynamics.research import cooled_moves as C
from graph_scale_dynamics.research import temperature_profile as T

CONTRACT, STATE = "gsd-temperature-curve-run-1", "gsd-temperature-curve-state-1"
EMPTY, RANDOM = "empty", "random"
THERE, UNDER_WAY, AT_THE_CAP, AT_REST, STOPPED = "there", "under way", "at the cap", "at rest", "stopped"
LISTS, SPARSE = "lists", 6
WORTH = ((64, 350), (128, 1000))
FIRST_PART, LARGEST_PART, LISTED_PART = 256, 1 << 18, 1 << 14
HOLD_LEAST, HOLD_SHARE = 1000, 0.1
SAID = ("one run of the study: from the empty graph, or from a random one as dense as the cap, at one temperature, to the first graph with the lowest energy of its law, found to the move. The dense beginning is made by the study's own engine, every try of it; once no node has more than "
        f"{SPARSE} links the engines without refused moves go on (research/babe_late.py, or babe_draws.py on a processor that lacks its instructions, while few draws are in vain, else the lists of services/worker/quiet_engines.py to {C.BY_THE_ENGINES_TO} nodes and the remembered graphs of research/cooled_moves.py above). Which engine makes a part hangs on counts and never on time, "
        "and a part's random numbers on the run's name and the part's number, so a run that was stopped and gone on with is the run that was not. The processor's seconds, the sweeps and the changes are counted from the start to that first graph; what is looked at after it, whether the graph stays, is timed apart")


def curve(n: int, own: float, rate: float) -> float:
    return own + rate * math.log(int(n))


def law_of(spec: dict, degree: int) -> dict:
    out = deepcopy(spec)
    anchors = [term for term in out["terms"] if term["op"] == "degree_anchor"]
    if len(anchors) != 1:
        raise ValueError("the law has one term that says how many links a node wants")
    anchors[0]["params"]["k"] = int(degree)
    return out


def key_of(degree: int, n: int, start: str, factor: float, seed: int) -> int:
    return int.from_bytes(hashlib.sha256(f"curve|{int(degree)}|{int(n)}|{start}|{float(factor):.6g}|{int(seed)}".encode()).digest()[:8], "little")


def begin(degree: int, n: int, start: str, factor: float, beta: float, seed: int, dense: float) -> dict:
    if start not in (EMPTY, RANDOM):
        raise ValueError(f"a run begins {EMPTY} or {RANDOM}")
    return {"contract": STATE, "degree": int(degree), "n": int(n), "start": start, "factor": float(factor), "beta": float(beta), "seed": int(seed), "dense": float(dense) if start == RANDOM else 0.0,
            "edges": [], "sweeps": 0.0, "energy": None, "part": 0, "by": C.DRAWS, "again": 0, "dear_before": False, "quiet_to": 0, "changes": 0, "cpu": 0.0, "wall": 0.0, "checkpoint": None, "sparse": start == EMPTY, "course": [], "ended": None, "makers": {}}


def _at(spec: dict, state: dict) -> dict:
    return C.at_beta(law_of(spec, state["degree"]), state["beta"])


def _looked(state: dict) -> None:
    state["course"].append([round(state["sweeps"], 3), round(2.0 * len(state["edges"]) / state["n"], 4), round(state["energy"] / state["n"], 5)])


def _dense_part(spec: dict, state: dict, cap: float, stop_file) -> None:
    from graph_scale_dynamics.services.worker import engine_registry
    n, law = state["n"], _at(spec, state)
    name = next(name for name in ("vector", "base_asm", "rust", "python") if engine_registry.available_engines().get(name, {}).get("available"))
    family = random_starts.family(state["dense"])
    if state["checkpoint"] is None:
        state["edges"] = random_starts.build(n, state["dense"], state["seed"])
        state["first_links"] = len(state["edges"])
        state["energy"] = E.configuration_energy(law, n, state["edges"])
        _looked(state)
    given = {"family": family, "edges": random_starts.build(n, state["dense"], state["seed"])}
    target = max(1, int(2 * state["sweeps"]))
    made = engine_registry.simulate_of(name)(law, n, state["seed"], target_sweeps=target, record_points=1, resume_checkpoint=state["checkpoint"], given_start=given, only="given", mean_degree_cap=cap, stop_file=stop_file)
    if (made.get("termination") or {}).get("reason") == "stopped":
        state["ended"] = STOPPED
        return
    chain = next(one for one in made["sampling_checkpoint"]["chains"] if one["start"] == "given")
    before = state["changes"]
    state["changes"] = int(sum(chain["accepted"].values()))
    state["makers"][name] = state["makers"].get(name, 0) + state["changes"] - before
    state["edges"], state["energy"], state["sweeps"], state["checkpoint"] = [tuple(map(int, pair)) for pair in chain["edge_list"]], float(chain["energy"]), float(target), made["sampling_checkpoint"]
    if (made.get("termination") or {}).get("reason") == "mean_degree_cap":
        state["ended"] = AT_THE_CAP
    if max(np.bincount(np.array(state["edges"], dtype=np.int64).reshape(-1), minlength=n)) <= SPARSE:
        state["sparse"], state["checkpoint"] = True, None


def _drawing():
    return D if C.S.lacking(needs=L.NEEDS) else L


def worth(n: int) -> float:
    return next((float(draws) for most, draws in WORTH if int(n) <= most), float(C.WORTH))


def _draws(given: list, n: int, key: int, moves_to: float, last: float, most: int, most_edges: int, stop_file) -> tuple:
    who, what, out, none = np.zeros(5 * most + 10, dtype=np.int32), np.zeros(2 * most + 4), np.empty(8 * n + 16, dtype=np.int32), np.zeros(2)
    kinds, ways = np.zeros(len(D.KINDS), dtype=np.int64), np.zeros(2 * len(D.WAYS), dtype=np.int64)
    count, why, events, at, change, bound = ctypes.c_int(), ctypes.c_int(), ctypes.c_int64(), ctypes.c_double(float(last)), ctypes.c_double(), ctypes.c_double()
    library = _drawing()._library()
    library.gsd_draws_one_by_one(0)
    library.gsd_draws_run(*given, int(key), 0, float(moves_to), int(most), min(most_edges, n * D.FULLEST // 2), heat_bath.FOREVER, None if stop_file is None else os.fsencode(str(stop_file)), 0, none, none, who.ctypes.data, what.ctypes.data, out,
                          *(ctypes.byref(one) for one in (count, at, change, events, bound)), kinds, ways, ctypes.byref(why))
    return events.value, who, what, out[:2 * count.value].reshape(-1, 2).copy(), D.ENDED[why.value], bound.value


def _given(spec: dict, n: int, edges) -> list:
    given = D._given(C.at_beta(spec, max(C.AS_COLD_AS, float(spec["dynamics"]["beta"]))), n, edges, True)
    given[5] = float(spec["dynamics"]["beta"])
    return given


def draws_a_try(spec: dict, n: int, edges) -> float | None:
    _made, _who, _what, _edges, ended, bound = _draws(_given(spec, n, edges), n, 0, 0.0, 0.0, 1, n * D.FULLEST // 2, None)
    return None if ended == C.ROOM else bound


def _drawn(spec: dict, n: int, edges: np.ndarray, key: int, *, moves_to: float, last: float, most: int, most_edges: int, seconds: float, stop_file=None) -> dict:
    a_try = draws_a_try(spec, n, edges)
    waits_to = min(moves_to, last + worth(n) * most / a_try) if a_try else moves_to
    made, who, what, linked, ended, _bound = _draws(_given(spec, n, edges), n, key, waits_to, last, most, most_edges, stop_file)
    if ended == C.TARGET and waits_to < moves_to:
        what[2 * made], what[2 * made + 1], made, ended = waits_to, 0.0, made + 1, C.DEAR
    return {"when": what[:2 * made:2].copy(), "price": what[1:2 * made:2].copy(), "who": who[:5 * made].reshape(-1, 5), "edges": linked, "ended": ended}


def _quiet_part(spec: dict, state: dict, goal: float, cap: float, stop_file) -> None:
    n, law, by = state["n"], _at(spec, state), state["by"]
    most = min(LARGEST_PART, FIRST_PART << min(20, state["part"]))
    went = C._Went(n, state["edges"], 1)
    until, beta = C._stages([(None, state["beta"])])
    key = (key_of(state["degree"], n, state["start"], state["factor"], state["seed"]) * 0x9E3779B97F4A7C15 + state["part"]) & (1 << 64) - 1
    given = (until * n, beta, goal - state["energy"], 0.0, 0.0, math.inf, min(n * (n - 1) // 2, int(cap * n / 2)))
    if by == C.MEMORY:
        C._remembering(went, law, key, *given, heat_bath.FOREVER, stop_file, C.REMEMBERED, False, state["quiet_to"], most)
    else:
        listed = by in (C.ENGINES, LISTS)
        C._change_by_change(went, law, key, *given, heat_bath.FOREVER, stop_file, C._by_the_engines if listed else _drawn, C.ONE_BY_ONE if by == C.ENGINES else min(most, LISTED_PART << min(4, state["again"])) if listed else most)
    if went.ended == "stopped":
        state["ended"] = STOPPED
        return
    made = int(went.told[0])
    state.update(edges=[tuple(pair) for pair in went.edges.tolist()], sweeps=state["sweeps"] + went.last / n, energy=state["energy"] + went.energy, changes=state["changes"] + made, part=state["part"] + 1)
    state["makers"][by] = state["makers"].get(by, 0) + made
    if went.first >= 0:
        state["edges"] = [tuple(pair) for pair in went.first_edges.tolist()]
        state["ended"] = THERE
        return
    if went.ended in ("mean_degree_cap", C.AT_REST):
        state["ended"] = AT_REST if went.ended == C.AT_REST else AT_THE_CAP
        return
    lists = LISTS if n <= C.BY_THE_ENGINES_TO else C.MEMORY
    if went.ended == C.ROOM:
        state["by"] = C.ENGINES
    elif went.ended == C.DEAR:
        state.update(by=lists, quiet_to=C.STAYS if state["dear_before"] else 0, again=state["again"] + 1, dear_before=True)
    elif by == C.MEMORY and went.ended == C.EVENTS:
        pass
    elif by == LISTS:
        a_try = draws_a_try(law, n, went.edges)
        state["by"] = C.DRAWS if a_try is not None and made and a_try * went.last <= worth(n) * made else LISTS
    elif by != C.DRAWS:
        state["by"] = C.DRAWS
    else:
        state.update(again=0, dear_before=False)


def go_on(spec: dict, state: dict, *, cpu_to: float = math.inf, cap: float = 32.0, stop_file=None, saved=None) -> dict:
    state = dict(state, makers=dict(state["makers"]), course=list(state["course"]))
    law, n = _at(spec, state), state["n"]
    lowest = T.goal_of(law, n)
    if lowest is None:
        raise ValueError("the program knows no lowest energy of this law, so it cannot be told when a run is there")
    if state["energy"] is None and state["start"] == EMPTY:
        state["energy"] = E.configuration_energy(law, n, [])
        _looked(state)
    while state["ended"] is None and state["cpu"] < cpu_to:
        kept, clock, wall = state, time.process_time(), time.monotonic()
        state = dict(state, makers=dict(state["makers"]), course=list(state["course"]))
        if state["sparse"]:
            _quiet_part(spec, state, lowest, cap, stop_file)
        else:
            _dense_part(spec, state, cap, stop_file)
            if state["ended"] is None and abs(state["energy"] - lowest) < C.SAME:
                state["ended"] = THERE
        if state["ended"] == STOPPED:
            return dict(kept, ended=None)
        state["cpu"], state["wall"] = state["cpu"] + time.process_time() - clock, state["wall"] + time.monotonic() - wall
        if state["ended"] == THERE:
            state["energy"] = E.configuration_energy(law, n, state["edges"])
            if abs(state["energy"] - lowest) > T.SAME * max(1.0, abs(lowest)):
                raise ArithmeticError("the graph a run says it came to does not have the energy it says")
        _looked(state)
        if saved is not None:
            saved(state)
    return state


def stays(spec: dict, state: dict, stop_file=None) -> dict:
    law, n = _at(spec, state), state["n"]
    most, clock = max(HOLD_LEAST, int(HOLD_SHARE * state["changes"])), time.process_time()
    made = C.run(law, n, state["edges"], key_of(state["degree"], n, state["start"] + "|held", state["factor"], state["seed"]), stages=[(None, state["beta"])], goal=0.0, held_times=0.0, held_least=max(1.0, state["sweeps"]), target=max(1.0, state["sweeps"]), most=most, stop_file=stop_file)
    return {"held": made["held"], "held_for": made["after"], "held_changes": made["changes"], "held_cpu": round(time.process_time() - clock, 4)}


def ended_as(degree: int, n: int, edges) -> dict:
    pieces = closed_sheets.pieces(n, [tuple(sorted(map(int, pair))) for pair in edges])
    words: dict[str, int] = {}
    for piece in pieces:
        name = closed_sheets.words(piece["sheet"])
        words[name] = words.get(name, 0) + 1
    return {"pieces": len(pieces), "as": dict(sorted(words.items(), key=lambda one: -one[1])[:6])}


__all__ = ["AT_REST", "AT_THE_CAP", "CONTRACT", "EMPTY", "RANDOM", "SAID", "STATE", "STOPPED", "THERE", "UNDER_WAY", "begin", "curve", "draws_a_try", "ended_as", "go_on", "key_of", "law_of", "stays", "worth"]
