from __future__ import annotations

import argparse
import ctypes
import functools
import importlib
import json
import math
import os
import platform
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np
from scipy import stats

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import closed_sheets, degree_screen, heat_bath, quiet_moves, sheet_moves
from graph_scale_dynamics.resources import committed

CONTRACT = "gsd-race-1"
CRITERION = "race_1_criterion.json"
THE_SAME_WAY, THE_SAME_ENDS = "the same way", "the same ends"
QUIET = "quiet"
WITHIN = 1e-6
A_LOOK = 0.05
SHUFFLED = 20_000
FASTER, SLOWER, NEITHER = "faster", "slower", "no difference shown"
MIDDLE, SLOWEST_TENTH = 0.5, 0.9
SAID = ("the same seeds for every way, each to the law's lowest energy on a closed sheet or to the time given, in the processor's own seconds. The race counts the energy of the last graph again and reads its sheet itself, so no way says of "
        "itself that it ended. A seed that did not end is longer than its time and never equal to it")
TERMS = {"a283415b": (("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0), ("square_edge_overlap", {}, 1.0)),
         "ad81c988": (("degree_anchor", {"k": 5}, 1.0), ("induced_square_count", {}, 1.0), ("square_count", {}, -1.0), ("triangle_count", {}, -9.0), ("triangle_edge_overlap", {}, 3.0))}
WAYS = {QUIET: (THE_SAME_WAY, "graph_scale_dynamics.research.race:quietly"),
        "sheet": (THE_SAME_WAY, "graph_scale_dynamics.research.race:by_sheets"),
        "shuttled": (THE_SAME_WAY, "graph_scale_dynamics.research.shuttled:way"),
        "shuttled_sheets": (THE_SAME_WAY, "graph_scale_dynamics.research.shuttled:way_on_sheets"),
        "turned": (THE_SAME_ENDS, "graph_scale_dynamics.research.turned_links:way"),
        "tempered": (THE_SAME_ENDS, "graph_scale_dynamics.research.tempered_copies:way"),
        "tempered_turned": (THE_SAME_ENDS, "graph_scale_dynamics.research.tempered_copies:turned_way"),
        "plain": (THE_SAME_WAY, "graph_scale_dynamics.research.turned_links:plainly")}


def law(name: str) -> dict:
    spec = {"dsl_version": 1, "init": "empty", "terms": [{"op": op, "params": dict(params), "coeff": {"c0": weight, "scale": "one"}} for op, params, weight in TERMS[name]],
            "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "locality": 0.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}}
    if not dsl.fingerprint(spec).startswith(name):
        raise ValueError(f"the terms written here for {name} are another law's")
    return spec


def floor_of(spec: dict, n: int) -> tuple[float, str]:
    with degree_screen.chords_counted():
        found = degree_screen.floor_per_node(spec, n)
    if found is None:
        raise ValueError("the program knows no lowest energy of this law, so no way of running it can be told to have ended")
    return found * n, "degree_screen"


def followed(edges, log) -> list[tuple[int, int]]:
    def pair(a, b):
        return (a, b) if a < b else (b, a)
    on = {pair(*edge) for edge in edges}
    for kind, a, b, c, d in log:
        if quiet_moves.KINDS[kind] == "swapped":
            off, made = {pair(a, b), pair(c, d)}, {pair(a, c), pair(b, d)}
            if not off <= on or made & on:
                raise ArithmeticError("the log names a swap the graph cannot make")
            on = on - off | made
        else:
            if (pair(a, b) in on) != quiet_moves.KINDS[kind].startswith("deleted"):
                raise ArithmeticError("the log names a link that is not as it says")
            on ^= {pair(a, b)}
    return sorted(on)


def _logged(spec: dict, n: int, edges, key: int, last: float, most: int, seconds: float, *, sheets: bool = False) -> dict:
    out, kinds = np.zeros(80 * n + 4, dtype=np.int32), np.zeros(len(quiet_moves.KINDS) + 1, dtype=np.int64)
    who, what, none = np.zeros((most, 5), dtype=np.int32), np.zeros((most, 2)), np.zeros(1)
    count, why, events, at, change, left = ctypes.c_int(), ctypes.c_int(), ctypes.c_int64(), ctypes.c_double(last), ctypes.c_double(), ctypes.c_double()
    made_by, given = (sheet_moves._held_by(n).gsd_sheet_run, sheet_moves._given) if sheets else (quiet_moves._library().gsd_quiet_run, quiet_moves._given)
    made_by(*given(spec, n, edges), key, 0, heat_bath.FOREVER, most, min(n * (n - 1) // 2, 40 * n), seconds, None, 0, none, np.zeros(2), who.ctypes.data, what.ctypes.data, out,
                                         *(ctypes.byref(one) for one in (count, at, change, events, left)), kinds, ctypes.byref(why))
    made = events.value
    return {"edges": [tuple(pair) for pair in out[:2 * count.value].reshape(-1, 2).tolist()], "last": at.value, "who": who[:made], "when": what[:made, 0], "changes": what[:made, 1], "weighed": int(kinds[-1]),
            "ended": quiet_moves.ENDED[why.value]}


def _logged_by(module, spec: dict, n: int, edges, key: int, last: float, most: int, seconds: float) -> dict:
    part = module.run(spec, n, edges, key, moves_to=heat_bath.FOREVER, last=last, most=most, seconds=seconds, log=True)
    when, change, who = (list(one) for one in zip(*part["log"], strict=True)) if part["log"] else ([], [], [])
    return {"edges": part["edges"], "last": part["last"], "who": np.array(who, dtype=np.int32).reshape(-1, 5), "when": np.array(when, dtype=float), "changes": np.array(change, dtype=float),
            "weighed": part.get("weighed", 0), "ended": part["ended"]}


def quietly(spec: dict, n: int, seed: int, *, floor: float, seconds: float, step=_logged) -> dict:
    edges, last, energy, changes, weighed, most = [], 0.0, E.configuration_energy(spec, n, []), 0, 0, 16
    if seconds <= 0:
        step(spec, n, edges, seed, last, 1, 0.0)
    began = time.process_time()
    while (spent := time.process_time() - began) < seconds and abs(energy - floor) > WITHIN:
        part = step(spec, n, edges, seed, last, most, seconds - spent)
        along = energy + np.cumsum(part["changes"])
        there = np.flatnonzero(np.abs(along - floor) < WITHIN)
        weighed += part["weighed"]
        if len(there):
            at = int(there[0])
            edges, last, energy, changes = followed(edges, part["who"][:at + 1].tolist()), float(part["when"][at]), float(along[at]), changes + at + 1
            break
        edges, last, energy, changes = part["edges"], part["last"], float(along[-1]) if len(along) else energy, changes + len(along)
        if part["ended"] != "events":
            break
        took = time.process_time() - began - spent
        most = int(min(quiet_moves.LOGGED, max(16, most * min(4.0, A_LOOK / max(took, 1e-9)))))
    return {"edges": edges, "changes": changes, "gone_through": changes, "tries": last, "weighed": weighed}


def by_sheets(spec: dict, n: int, seed: int, *, floor: float, seconds: float) -> dict:
    return quietly(spec, n, seed, floor=floor, seconds=seconds, step=functools.partial(_logged, sheets=True))


def way_of(asked: str) -> tuple[str, str, object]:
    name, _, target = asked.partition("=")
    keeps, target = (THE_SAME_WAY, target) if target else WAYS[name]
    module, _, function = target.partition(":")
    found = importlib.import_module(module)
    return name, keeps, getattr(found, function) if function else functools.partial(quietly, step=functools.partial(_logged_by, found))


def processor() -> str:
    try:
        listed = Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines()
    except OSError:
        return platform.processor() or platform.machine()
    return next((line.partition(":")[2].strip() for line in listed if line.startswith("model name")), platform.machine())


def enter(asked: str, law_name: str, n: int, seed: int, seconds: float) -> dict:
    name, keeps, run = way_of(asked)
    spec = law(law_name)
    floor, told_by = floor_of(spec, n)
    run(spec, n, seed, floor=floor, seconds=0.0)
    wall, began = time.perf_counter(), time.process_time()
    told = run(spec, n, seed, floor=floor, seconds=float(seconds))
    spent, passed = time.process_time() - began, time.perf_counter() - wall
    edges = [tuple(sorted((int(a), int(b)))) for a, b in told["edges"]]
    above = E.configuration_energy(spec, n, edges) - floor
    pieces = closed_sheets.pieces(n, edges)
    whole = all(piece["sheet"] is not None and piece["sheet"]["flat"] for piece in pieces)
    if above < -WITHIN:
        raise ArithmeticError(f"{name} left {law_name} at {above:g} under the energy given as its lowest")
    return {"contract": CONTRACT, "law": law_name, "n": n, "seed": seed, "way": name, "keeps": keeps, "time_given": float(seconds), "ended": bool(above < WITHIN and whole and spent <= seconds), "seconds": round(spent, 4),
            "wall": round(passed, 4), "above_the_floor": round(above, 6), "floor_told_by": told_by, "sheet": [closed_sheets.words(piece["sheet"]) for piece in pieces] if above < WITHIN else None, "processor": processor(),
            **{key: value for key, value in told.items() if key != "edges"}}


def quantile(values, ended, share: float, sure: float) -> dict:
    count, order = len(values), sorted((float(value) if done else math.inf, float(value)) for value, done in zip(values, ended, strict=True))
    at, low, high = math.ceil(share * count), int(stats.binom.ppf((1 - sure) / 2, count, share)), int(stats.binom.ppf((1 + sure) / 2, count, share)) + 1

    def told(place):
        if place < 1 or place > count:
            return None
        known, held = order[place - 1]
        open_ = {value for done, value in order if not math.isfinite(done)}
        return {"value": held if math.isfinite(known) else open_.pop() if len(open_) == 1 else None, "longer": not math.isfinite(known)}
    return {"at": told(at), "from": told(low), "to": told(high)}


def _scores(values, ended) -> np.ndarray:
    values, ended = np.asarray(values, dtype=float), np.asarray(ended, dtype=bool)
    before = ended[:, None] & ((values[:, None] < values[None, :]) | (~ended[None, :] & (values[:, None] <= values[None, :])))
    return before.sum(axis=1) - before.sum(axis=0)


def sooner(values, ended, other_values, other_ended, *, seed: int = 1, shuffled: int = SHUFFLED) -> dict:
    count, others = len(values), len(other_values)
    score = _scores([*values, *other_values], [*ended, *other_ended]).astype(float)
    here, draw = float(score[:count].sum()), np.random.default_rng(seed)
    drawn = np.array([score[draw.permutation(count + others)[:count]].sum() for _ in range(shuffled)])
    return {"share": round(0.5 + here / (2 * count * others), 4), "p_sooner": (1 + int((drawn >= here - 1e-9).sum())) / (1 + shuffled), "p_later": (1 + int((drawn <= here + 1e-9).sum())) / (1 + shuffled)}


def times_as_fast(values, ended, other_values, other_ended, share: float, sure: float, *, seed: int = 1, drawn: int = 4000) -> dict:
    draw = np.random.default_rng(seed)

    def at(held, done, open_):
        known = np.sort(np.where(done, held, open_), axis=-1)
        return known[..., math.ceil(share * known.shape[-1]) - 1]
    mine, theirs = (np.asarray(one, dtype=float) for one in (values, other_values))
    mine_done, theirs_done = (np.asarray(one, dtype=bool) for one in (ended, other_ended))
    i, j = draw.integers(len(mine), size=(drawn, len(mine))), draw.integers(len(theirs), size=(drawn, len(theirs)))

    def told(a, b):
        least = at(theirs[b], theirs_done[b], theirs[b]) / at(mine[a], mine_done[a], np.inf)
        most = at(theirs[b], theirs_done[b], np.inf) / at(mine[a], mine_done[a], mine[a])
        return least, most
    least, most = told(np.arange(len(mine)), np.arange(len(theirs)))
    lows, highs = told(i, j)
    upper = float(np.sort(highs)[min(drawn - 1, math.ceil((1 + sure) / 2 * drawn) - 1)])
    return {"at_least": float(least), "at_most": None if math.isinf(most) else float(most), "from": float(np.quantile(lows, (1 - sure) / 2)), "to": None if math.isinf(upper) else upper}


def judge(rows: list[dict], criterion: dict) -> dict:
    beside = criterion.get("against", QUIET)
    sure, bar, wanted = criterion["sure"], criterion["faster"]["p_below"], criterion["faster"]["times_at_the_middle"]
    known = list(dict.fromkeys(way for entered in (criterion.get("entered") or {}).values() for way in entered))
    laws, ways = list(dict.fromkeys(row["law"] for row in rows)), sorted(dict.fromkeys(row["way"] for row in rows), key=lambda way: known.index(way) if way in known else len(known))
    held = {(name, way): sorted((row for row in rows if row["law"] == name and row["way"] == way), key=lambda row: row["seed"]) for name in laws for way in ways}
    cells, asked = [], []
    for (name, way), mine in held.items():
        if not mine:
            continue
        ended = [row["ended"] for row in mine]
        cell = {"law": name, "way": way, "keeps": mine[0]["keeps"], "seeds": len(mine), "ended": sum(ended), "time_given": mine[0]["time_given"], "floor_told_by": mine[0]["floor_told_by"]}
        for what in ("seconds", "changes"):
            told = [row["time_given"] if what == "seconds" and not row["ended"] else row[what] for row in mine]
            cell[what] = {"middle": quantile(told, ended, MIDDLE, sure), "slowest_tenth": quantile(told, ended, SLOWEST_TENTH, sure)}
        cell["sheets"] = {}
        for row in mine:
            if row["ended"]:
                sheet = " and ".join(row["sheet"])
                cell["sheets"][sheet] = cell["sheets"].get(sheet, 0) + 1
        quiet = held.get((name, beside)) or []
        if way != beside and quiet:
            by = {row["seed"]: row for row in quiet}
            if set(by) != {row["seed"] for row in mine}:
                raise ValueError(f"{way} and {beside} were not run on the same seeds of {name}")
            quiet_ended = [row["ended"] for row in quiet]
            by_tries = mine[0]["keeps"] == THE_SAME_WAY and 2 * sum(ended) < len(mine) and 2 * sum(quiet_ended) < len(quiet)
            told = [-row["tries"] for row in mine], [True] * len(mine), [-row["tries"] for row in quiet], [True] * len(quiet)
            cell["measured_by"] = "tries passed in the time given" if by_tries else "seconds to the end"
            cell["compared"] = sooner(*told) if by_tries else sooner([row["seconds"] for row in mine], ended, [row["seconds"] for row in quiet], quiet_ended)
            times = ([row["seconds"] for row in mine], ended, [row["seconds"] for row in quiet], quiet_ended)
            cell["times_as_fast"] = {"middle": times_as_fast(*times, MIDDLE, sure), "slowest_tenth": times_as_fast(*times, SLOWEST_TENTH, sure)}
            if by_tries:
                passed = ([1 / max(row["tries"], 1) for row in mine], [True] * len(mine), [1 / max(row["tries"], 1) for row in quiet], [True] * len(quiet))
                cell["times_as_fast"]["middle"] = times_as_fast(*passed, MIDDLE, sure)
            asked.append(cell)
        cells.append(cell)
    comparisons = max(1, int(criterion["faster"]["comparisons"]))
    for cell in asked:
        found, times = cell["compared"], cell["times_as_fast"]["middle"]
        fast, slow = found["p_sooner"] * comparisons < bar and times["at_least"] >= wanted, found["p_later"] * comparisons < bar and times["at_most"] is not None and times["at_most"] <= 1 / wanted
        cell["verdict"] = FASTER if fast else SLOWER if slow else NEITHER
    worth = {way: any(cell["verdict"] == FASTER for cell in asked if cell["way"] == way) for way in ways if way != beside}
    return {"contract": CONTRACT, "criterion": criterion["contract"], "against": beside, "cells": cells, "worth_something": worth}


def _number(value: float) -> str:
    return f"{value:,.0f}" if value >= 100 else f"{value:.3g}"


def _told(found: dict) -> str:
    def one(part, open_):
        return open_ if part is None else "not ended" if part["value"] is None else ("over " if part["longer"] else "") + _number(part["value"])
    return f"{one(found['at'], '-')} ({one(found['from'], 'any')} to {one(found['to'], 'any')})"


def _times(found: dict) -> str:
    low, high = found["at_least"], found["at_most"]
    if low == 0 and high is None:
        return "cannot be told"
    middle = f"over {low:.3g}" if high is None else f"{low:.3g}" if math.isclose(low, high, rel_tol=1e-9) else f"under {high:.3g}" if low == 0 else f"{low:.3g} to {high:.3g}"
    return f"{middle} ({found['from']:.3g} to {'any' if found['to'] is None else format(found['to'], '.3g')})"


def render(judged: dict, criterion: dict) -> str:
    lines = [f"In brackets: where the {criterion['sure']:.0%} interval begins and ends. \"Over\" is a seed that did not end in the time given.", ""]
    for name in dict.fromkeys(cell["law"] for cell in judged["cells"]):
        cells = [cell for cell in judged["cells"] if cell["law"] == name]
        lines += [f"**`{name}`**, {cells[0]['seeds']} seeds, {cells[0]['time_given']:g} seconds each, lowest energy told {'by hand' if cells[0]['floor_told_by'] == 'by hand' else 'by the program'}", "",
                  f"| way | keeps | ended | seconds, middle seed | seconds, nine in ten by | changes, middle seed | changes, nine in ten by | times as fast, middle | times as fast, nine in ten | sooner than {judged['against']} | verdict |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
        for cell in cells:
            against = ["", "", "", ""] if "verdict" not in cell else [
                _times(cell["times_as_fast"]["middle"]) + (" by tries passed" if cell["measured_by"].startswith("tries") else ""), _times(cell["times_as_fast"]["slowest_tenth"]), f"{cell['compared']['share']:.0%}", cell["verdict"]]
            lines.append("| " + " | ".join([cell["way"], cell["keeps"], f"{cell['ended']} of {cell['seeds']}", *(_told(cell[what][which]) for what in ("seconds", "changes") for which in ("middle", "slowest_tenth")), *against]) + " |")
        lines += ["", *(f"- {cell['way']} ended on: " + ("nothing" if not cell["sheets"] else "; ".join(f"{count} {sheet}" for sheet, count in sorted(cell["sheets"].items(), key=lambda one: -one[1]))) for cell in cells), ""]
    return "\n".join(lines)


def kept(path) -> list[dict]:
    path = Path(path)
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")
    return json.loads(text)["rows"] if path.suffix == ".json" else [json.loads(line) for line in text.splitlines() if line.strip()]


def jobs(criterion: dict, laws, ways, done) -> list[tuple[str, int, list[str]]]:
    first, count = criterion["seeds"]["first"], criterion["seeds"]["count"]
    have, entered = {(row["law"], row["seed"], row["way"]) for row in done}, criterion.get("entered") or {}
    out = []
    for at, seed in enumerate(range(first, first + count)):
        for name in laws:
            own = [asked for asked in ways if asked.partition("=")[0] not in WAYS or asked in entered.get(name, ways)]
            turn = [own[(at + place) % len(own)] for place in range(len(own))]
            left = [asked for asked in turn if (name, seed, asked.partition("=")[0]) not in have]
            if left:
                out.append((name, seed, left))
    return out


def run(criterion: dict, *, rows, laws=None, ways, cores, say=print) -> list[dict]:
    path, waiting, lock = Path(rows), queue.Queue(), threading.Lock()
    path.parent.mkdir(parents=True, exist_ok=True)
    for job in jobs(criterion, laws or criterion["laws"], ways, kept(path)):
        waiting.put(job)
    failed = []

    def core_works(core: int) -> None:
        while not failed:
            try:
                name, seed, left = waiting.get_nowait()
            except queue.Empty:
                return
            for asked in left:
                made = subprocess.run([sys.executable, "-m", "graph_scale_dynamics.research.race", "one", "--way", asked, "--law", name, "--n", str(criterion["n"]), "--seed", str(seed), "--seconds", str(criterion["seconds"]), "--core", str(core)],
                                      capture_output=True, text=True, cwd=Path(__file__).resolve().parents[2])
                if made.returncode:
                    failed.append(f"{asked} on seed {seed} of {name}: {made.stderr.strip()[-1500:]}")
                    return
                row = {**json.loads(made.stdout.strip().splitlines()[-1]), "core": core, "beside": len(cores) - 1}
                with lock:
                    with path.open("a", encoding="utf-8") as held:
                        held.write(json.dumps(row) + "\n")
                    say(f"{name} {seed} {row['way']}: {'ended' if row['ended'] else 'longer than'} {row['seconds']:.2f} s, {row['changes']:,} changes, {row['above_the_floor']:g} above the lowest energy, {waiting.qsize()} waiting")
    working = [threading.Thread(target=core_works, args=(core,)) for core in cores]
    for one in working:
        one.start()
    for one in working:
        one.join()
    if failed:
        raise RuntimeError("; ".join(failed))
    return kept(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python3 -m graph_scale_dynamics.research.race", description="several ways of running one law, on the same seeds, side by side")
    parts = parser.add_subparsers(dest="part", required=True)
    one, whole, table = parts.add_parser("one"), parts.add_parser("run"), parts.add_parser("table")
    for name, kind in (("--way", str), ("--law", str), ("--n", int), ("--seed", int), ("--seconds", float)):
        one.add_argument(name, type=kind, required=True)
    one.add_argument("--core", type=int)
    for part in (whole, table):
        part.add_argument("--rows", action="append", required=True)
        part.add_argument("--criterion", default=str(committed.path(CRITERION)))
    table.add_argument("--judged")
    table.add_argument("--page")
    whole.add_argument("--way", action="append", required=True)
    whole.add_argument("--law", action="append")
    whole.add_argument("--core", type=int, action="append", required=True)
    args = parser.parse_args(argv)
    if args.part == "one":
        if args.core is not None and hasattr(os, "sched_setaffinity"):
            os.sched_setaffinity(0, {args.core})
        print(json.dumps(enter(args.way, args.law, args.n, args.seed, args.seconds)))
        return 0
    criterion = committed.read(args.criterion)
    rows = [row for path in args.rows for row in kept(path)] if args.part == "table" else run(criterion, rows=args.rows[0], laws=args.law, ways=args.way, cores=args.core, say=lambda line: print(line, flush=True))
    judged = judge(rows, criterion)
    page = "\n".join([f"# {criterion['question']}", "", f"{SAID[0].upper()}{SAID[1:]}.", "", f"On {', '.join(sorted({row['processor'] for row in rows}))}, two seeds at a time, one on each core.", "", render(judged, criterion)])
    if args.part == "table" and args.judged:
        Path(args.judged).write_text(json.dumps(judged, indent=1) + "\n", encoding="utf-8")
    if args.part == "table" and args.page:
        Path(args.page).write_text(page.rstrip() + "\n", encoding="utf-8")
    print(page)
    return 0


__all__ = ["CONTRACT", "CRITERION", "SAID", "TERMS", "THE_SAME_ENDS", "THE_SAME_WAY", "WAYS", "by_sheets", "enter", "floor_of", "followed", "jobs", "judge", "kept", "law", "quantile", "quietly", "render", "run", "sooner",
           "times_as_fast", "way_of"]


if __name__ == "__main__":
    raise SystemExit(main())
