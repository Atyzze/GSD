from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import multiprocessing
import os
import random
import signal
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

from graph_scale_dynamics.research import temperature_curve as K

CONTRACT, ROW = "gsd-temperature-curve-study-1", "gsd-temperature-curve-row-1"
DESIGN = Path(__file__).resolve().parents[1] / "resources" / "readings" / "temperature_curve_1_design.json"
ROWS, STATES, STOP, PAGE, COPY = "rows.jsonl", "states", "stop", "page.html", "design.json"
GIVEN_UP, LEFT_OUT = "given up", "left out"
SAVED_EVERY, SHOWN_EVERY = 60.0, 120.0
SAID = ("a study of one law's temperature by itself: every run from its start to its lowest energy, one run a core and nothing beside it, so that the processor's time means something. Runs that ended are lines of rows.jsonl; a run under way is saved every minute and goes on after a stop as the run it was")


def law_of(design: dict) -> dict:
    from graph_scale_dynamics.operations import hand_fed
    given, term = design["law"], lambda op, weight, **params: {"op": op, "params": params, "coeff": {"c0": weight, "scale": "one"}}
    spec = {"dsl_version": 1, "init": "empty", "terms": [term("degree_anchor", given["anchor"], k=4), term("induced_square_count", -given["square"]), term("square_edge_overlap", given["overlap"])],
            "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "locality": 0.0, "move_mix": {kind: given[kind] for kind in ("add", "delete", "swap")}}}
    found = hand_fed.law_of(spec)["law"]
    if found != given["id"]:
        raise ValueError(f"the numbers of this design make the law {found[:8]} and not {given['id'][:8]}, which it names")
    return spec


def told_of(design: dict) -> str:
    return hashlib.sha256(json.dumps(design, sort_keys=True).encode()).hexdigest()


def run_name(run: dict) -> str:
    return f"d{run['degree']}-n{run['n']}-{run['start']}-f{run['factor']:g}-s{run['seed']}"


def beta_of(design: dict, n: int, factor: float) -> float:
    return round(factor * K.curve(n, design["curve"]["own"], design["curve"]["rate"]), 5)


class Cell:
    def __init__(self, design: dict, degree: int, n: int, rows: dict[str, dict], states: dict[str, dict], carried=()):
        self.design, self.degree, self.n, self.rules = design, int(degree), int(n), design["rules"]
        self.rows, self.states = rows, states
        self.factors = sorted({float(factor) for factor in (*design["factors"], *carried)})
        self.closed, self.given_with = False, len(set(map(float, carried)) - set(map(float, design["factors"])))
        self._widen()

    def runs(self, factor: float) -> list[dict]:
        return [{"degree": self.degree, "n": self.n, "start": start, "factor": factor, "seed": seed} for seed in range(self.design["first_seed"], self.design["first_seed"] + self.design["seeds"]) for start in self.design["starts"]]

    def first(self, factor: float) -> list[dict]:
        return self.runs(factor)[:self.rules["few"]]

    def spent(self, run: dict) -> dict | None:
        name = run_name(run)
        return self.rows.get(name) or self.states.get(name)

    def arm(self, factor: float) -> dict:
        held = [found for run in self.runs(factor) if (found := self.spent(run)) is not None and found.get("ended") != LEFT_OUT]
        there = sum(found.get("ended") == K.THERE for found in held)
        total = {key: sum(float(found[key]) for found in held) for key in ("cpu", "sweeps")}
        return {"factor": factor, "runs": len(held), "there": there, **{key: value / there if there else math.inf for key, value in total.items()}, **{f"{key}_spent": value for key, value in total.items()}}

    def reference(self) -> dict | None:
        arms = [arm for factor in self.factors if (arm := self.arm(factor))["there"] >= self.rules["enough_there"]]
        return {key: min(arm[key] for arm in arms) for key in ("cpu", "sweeps")} if arms else None

    def longest(self, spent: dict, reference: dict | None) -> float:
        most, times = float(self.rules["at_most_cpu"][str(self.n)]), self.rules["times"]
        if reference is None:
            return most
        return min(most, (times["cpu"] if spent["sweeps"] >= times["sweeps"] * reference["sweeps"] else times["cpu_at_most"]) * reference["cpu"])

    def over(self, factor: float, runs: list[dict]) -> bool:
        return all((found := self.rows.get(run_name(run))) is not None for run in runs)

    def hopeless(self, factor: float) -> bool:
        first = self.first(factor)
        return self.over(factor, first) and not any(self.rows[run_name(run)]["ended"] == K.THERE for run in first)

    def _bests(self, arms: dict[float, dict]) -> list[float]:
        return [min(told, key=lambda factor: arms[factor][key]) for key in ("cpu", "sweeps") if (told := [factor for factor in arms if arms[factor]["there"] >= self.rules["enough_there"]])]

    def _more(self) -> list[float]:
        rule, factors = self.rules["wider"], self.factors
        arms = {factor: self.arm(factor) for factor in factors}
        bests, asked = self._bests(arms), set()
        if not bests and sum(factor not in self.design["factors"] for factor in factors) < self.given_with + rule["blind_steps"]:
            asked |= {factors[0] * rule["hotter"], factors[-1] * rule["colder"]}
        for best in bests:
            at = factors.index(best)
            for side, step in ((-1, rule["hotter"]), (1, rule["colder"])):
                if not 0 <= at + side < len(factors):
                    asked.add(best * step)
                elif abs(math.log(factors[at + side] / best)) > math.log(rule["next_within"]) + 1e-9:
                    asked.add(math.sqrt(factors[at + side] * best))
        return [found for one in asked if rule["least"] <= (found := round(one, 3)) <= rule["most"] and found not in factors]

    def _widen(self) -> None:
        while all(self.hopeless(factor) or self.over(factor, self.runs(factor)) for factor in self.factors):
            more = self._more()
            if not more or len(self.factors) + len(more) > self.rules["wider"]["factors_at_most"]:
                self.closed = True
                return
            self.factors = sorted({*self.factors, *more})

    def nothing_there(self) -> bool:
        return self.closed and not self._bests({factor: self.arm(factor) for factor in self.factors})

    def carried(self) -> list[float]:
        bests = self._bests({factor: self.arm(factor) for factor in self.factors})
        near = math.log(self.rules["wider"]["carried_within"])
        return [factor for factor in self.factors if factor not in self.design["factors"] and any(abs(math.log(factor / best)) <= near + 1e-9 for best in bests)]

    def asks(self) -> tuple[list[dict], list[dict]]:
        reference, legs, ended = self.reference(), [], []
        waiting = [factor for factor in self.factors if not self.over(factor, self.first(factor))]
        for factor in self.factors:
            hopeless = self.hopeless(factor)
            for run in self.runs(factor) if not waiting else self.first(factor):
                name = run_name(run)
                if name in self.rows:
                    continue
                if hopeless:
                    ended.append(dict(run, ended=LEFT_OUT))
                    continue
                spent = self.states.get(name) or {"cpu": 0.0, "sweeps": 0.0}
                most = self.longest(spent, reference)
                if spent["cpu"] >= most:
                    ended.append(dict(run, ended=GIVEN_UP))
                    continue
                legs.append(dict(run, beta=beta_of(self.design, self.n, factor), spent=spent["cpu"], cpu_to=min(most, max(self.rules["first_leg_cpu"][str(self.n)], self.rules["leg_grows"] * spent["cpu"]))))
        mixed = random.Random(f"{self.degree}|{self.n}|{len(self.factors)}")
        order = {factor: at for at, factor in enumerate(mixed.sample(self.factors, len(self.factors)))}
        return sorted(legs, key=lambda leg: (leg["spent"], leg["seed"], order[leg["factor"]], leg["start"])), ended


def stands(design: dict, rows: dict[str, dict], states: dict[str, dict]) -> list[Cell]:
    out = []
    for degree in design["degrees"]:
        carried: list[float] = []
        for n in design["sizes"]:
            cell = Cell(design, degree, n, rows, states, carried)
            out.append(cell)
            if not cell.closed or cell.nothing_there():
                break
            carried = cell.carried()
    return out


def owed(design: dict, rows: dict[str, dict], states: dict[str, dict]) -> tuple[list[dict], list[dict], list[Cell]]:
    cells, legs, ended = stands(design, rows, states), [], []
    for cell in cells:
        if not cell.closed:
            more, over = cell.asks()
            legs += more
            ended += over
    return sorted(legs, key=lambda leg: (leg["degree"] != design["degrees"][0], leg["n"], leg["spent"])), ended, cells


def yardstick() -> float:
    began, x = time.process_time(), 1
    for _ in range(400_000):
        x = (x * 6364136223846793005 + 1442695040888963407) & 0xFFFFFFFFFFFFFFFF
    return time.process_time() - began


def _put(path: Path, state: dict) -> None:
    beside = path.with_suffix(".part")
    beside.write_bytes(gzip.compress(json.dumps(state, default=float).encode(), 1))
    os.replace(beside, path)


def _state(path: Path) -> dict | None:
    return json.loads(gzip.decompress(path.read_bytes())) if path.is_file() else None


_GIVEN: dict = {}


def _ready(spec: dict, design: dict, folder: str) -> None:
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    _GIVEN.update(spec=spec, design=design, folder=Path(folder))
    for degree in design["degrees"]:
        for n in design["sizes"][:3]:
            K.go_on(spec, K.begin(degree, n, K.EMPTY, 1.0, beta_of(design, n, 1.0), 10 ** 6, design["dense"]), cpu_to=0.05)


def leg(ask: dict) -> dict:
    spec, design, folder, name = _GIVEN["spec"], _GIVEN["design"], _GIVEN["folder"], run_name(ask)
    path, stop, told = folder / STATES / f"{name}.json.gz", str(folder / STOP), [time.monotonic()]
    state = _state(path) or K.begin(ask["degree"], ask["n"], ask["start"], ask["factor"], ask["beta"], ask["seed"], design["dense"])
    state.setdefault("yard", []).append(round(yardstick(), 5))

    def saved(now: dict) -> None:
        if time.monotonic() - told[0] >= SAVED_EVERY and now["ended"] is None:
            told[0] = time.monotonic()
            _put(path, now)
    state = K.go_on(spec, state, cpu_to=ask["cpu_to"], cap=design["cap"], stop_file=stop, saved=saved)
    if state["ended"] is None:
        _put(path, state)
        return {"name": name, "state": {key: state[key] for key in ("cpu", "sweeps", "changes")}}
    row = _row(state, state["ended"])
    if state["ended"] == K.THERE:
        row.update(K.stays(spec, state, stop), **K.ended_as(ask["degree"], ask["n"], state["edges"]), edges=[list(map(int, pair)) for pair in state["edges"]] if ask["seed"] < design["first_seed"] + design["graphs_kept"] else None)
    return {"name": name, "row": row}


def _row(state: dict, ended: str) -> dict:
    kept = ("degree", "n", "start", "factor", "beta", "seed", "dense", "sweeps", "cpu", "wall", "changes", "makers", "part", "course", "yard")
    return {"contract": ROW, **{key: state[key] for key in kept if key in state}, "energy": state["energy"], "ended": ended, "made_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def kept(folder: Path) -> tuple[dict[str, dict], dict[str, dict]]:
    rows, path = {}, folder / ROWS
    for line in path.read_text(encoding="utf-8").split("\n")[:-1] if path.is_file() else []:
        row = json.loads(line)
        rows[run_name(row)] = row
    states = {}
    for one in sorted((folder / STATES).glob("*.json.gz")):
        name = one.name.removesuffix(".json.gz")
        if name not in rows:
            state = _state(one)
            states[name] = {key: state[key] for key in ("cpu", "sweeps", "changes")}
    return rows, states


def _write(folder: Path, rows: dict[str, dict], row: dict) -> None:
    with (folder / ROWS).open("a", encoding="utf-8") as out:
        out.write(json.dumps(row, default=float) + "\n")
        out.flush()
        os.fsync(out.fileno())
    rows[run_name(row)] = row
    (folder / STATES / f"{run_name(row)}.json.gz").unlink(missing_ok=True)


def _give_up(folder: Path, rows: dict, states: dict, run: dict) -> None:
    name = run_name(run)
    state = _state(folder / STATES / f"{name}.json.gz")
    row = _row(state, run["ended"]) if state is not None else {"contract": ROW, **{key: run[key] for key in ("degree", "n", "start", "factor", "seed")}, "sweeps": 0.0, "cpu": 0.0, "ended": run["ended"]}
    _write(folder, rows, row)
    states.pop(name, None)


def how_far(design: dict, rows: dict, states: dict, cells: list[Cell], running: int) -> dict:
    ended = defaultdict(int)
    for row in rows.values():
        ended[row["ended"]] += 1
    return {"ended": dict(ended), "under_way": len(states), "running": running, "core_hours": round((sum(row["cpu"] for row in rows.values()) + sum(state["cpu"] for state in states.values())) / 3600, 2),
            "cells_closed": sum(cell.closed for cell in cells), "cells": len(design["degrees"]) * len(design["sizes"]), "now": [f"degree {cell.degree}, N={cell.n:,}" for cell in cells if not cell.closed], "nothing_there": [f"degree {cell.degree}, N={cell.n:,}" for cell in cells if cell.nothing_there()]}


def run(design: dict, spec: dict, folder: Path, cores: int, say=print, shown=None, one_leg=leg) -> list[Cell]:
    (folder / STATES).mkdir(parents=True, exist_ok=True)
    (folder / STOP).unlink(missing_ok=True)
    copy = folder / COPY
    if copy.is_file() and told_of(json.loads(copy.read_text(encoding="utf-8"))) != told_of(design):
        raise ValueError(f"{folder} holds a study of another design: give this one a folder of its own")
    copy.write_text(json.dumps(design, indent=1), encoding="utf-8")
    rows, states = kept(folder)
    running: dict[str, object] = {}
    stopping, told, looked = False, 0.0, None

    def asked_to_stop(_signum, _frame):
        nonlocal stopping
        if not stopping:
            say("stopping: every run is saved where it is, this takes a moment")
        stopping = True
        (folder / STOP).touch()
    before = {one: signal.signal(one, asked_to_stop) for one in (signal.SIGINT, signal.SIGTERM)}
    pool = multiprocessing.get_context("spawn").Pool(cores, _ready, (spec, design, str(folder)))
    try:
        while True:
            for name in [name for name, one in running.items() if one.ready()]:
                made = running.pop(name).get()
                looked = None
                if "row" in made:
                    _write(folder, rows, made["row"])
                    states.pop(name, None)
                    row = made["row"]
                    say(f"{time.strftime('%H:%M:%S')} {name}: {row['ended']} after {row['sweeps']:.3g} sweeps and {row['cpu']:.1f} s of a core")
                else:
                    states[name] = made["state"]
            if stopping:
                if not running:
                    break
                time.sleep(0.1)
                continue
            if looked is None:
                legs, over, cells = owed(design, rows, states)
                looked, over = legs, [run for run in over if run_name(run) not in running]
                if over:
                    for one in over:
                        _give_up(folder, rows, states, one)
                    looked = None
                    continue
            for one in looked:
                if len(running) >= cores:
                    break
                if run_name(one) not in running:
                    running[run_name(one)] = pool.apply_async(one_leg, (one,))
            if shown is not None and (time.monotonic() - told >= SHOWN_EVERY or not running):
                told = time.monotonic()
                shown(folder, design, rows, how_far(design, rows, states, cells, len(running)))
            if not running:
                break
            time.sleep(0.02)
    finally:
        pool.terminate()
        pool.join()
        for one, was in before.items():
            signal.signal(one, was)
    return stands(design, rows, states)


def shown_as_page(folder: Path, design: dict, rows: dict, far: dict) -> None:
    from graph_scale_dynamics.research import temperature_curve_reading as R
    R.write(folder, design, list(rows.values()), far)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="the temperature curve's study: python3 -m graph_scale_dynamics.research.temperature_curve_study run --folder <a new folder>")
    parser.add_argument("what", choices=("run", "page"))
    parser.add_argument("--folder", type=Path, required=True)
    parser.add_argument("--cores", type=int, default=None)
    parser.add_argument("--design", type=Path, default=DESIGN)
    parser.add_argument("--sizes", type=int, nargs="*")
    parser.add_argument("--degrees", type=int, nargs="*")
    args = parser.parse_args(argv)
    from graph_scale_dynamics.operations import hosts
    design = json.loads(args.design.read_text(encoding="utf-8"))
    design.update({key: [one for one in design[key] if one in asked] for key, asked in (("sizes", args.sizes), ("degrees", args.degrees)) if asked})
    if args.what == "page":
        rows, states = kept(args.folder)
        design = json.loads((args.folder / COPY).read_text(encoding="utf-8"))
        shown_as_page(args.folder, design, rows, how_far(design, rows, states, stands(design, rows, states), 0))
        return 0
    cores = args.cores or hosts._physical_cores() or max(1, (os.cpu_count() or 2) // 2)
    print(f"{len(design['degrees'])} degrees, {len(design['sizes'])} sizes, {len(design['factors'])} temperatures, {design['seeds']} seeds from each of {len(design['starts'])} starts, on {cores} cores. The page: {(args.folder / PAGE).resolve()}. Stop with Ctrl+C and start again the same way: nothing is lost", flush=True)
    cells = run(design, law_of(design), args.folder, cores, say=lambda line: print(line, flush=True), shown=shown_as_page)
    print("done" if all(cell.closed for cell in cells) else "stopped: start it again the same way to go on", flush=True)
    return 0


__all__ = ["CONTRACT", "Cell", "DESIGN", "GIVEN_UP", "LEFT_OUT", "ROW", "SAID", "beta_of", "how_far", "kept", "law_of", "leg", "main", "owed", "run", "run_name", "stands", "told_of", "yardstick"]

if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main())
