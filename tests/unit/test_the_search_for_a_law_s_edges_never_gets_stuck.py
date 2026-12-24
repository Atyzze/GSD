from __future__ import annotations

import math
import random

import pytest

from graph_scale_dynamics.operations import law_edges as E
from graph_scale_dynamics.research import edges_of_a_law as W
from tests.support.starts import EVERY
from tests.unit.test_the_edges_of_a_law_are_walked_out_to_and_halved import _parts, _spec


class Dry:
    def __init__(self, seed: int, *, slow: float, fails: float, stopped: float, workers: int | None = None):
        self.workers = workers
        self.draw, self.slow, self.fails, self.stopped, self.starts, self.runs, self.entry = random.Random(seed), slow, fails, stopped, list(EVERY), [], {}

    def ask(self, law: str, spec: dict, n: int, seeds: int) -> None:
        for start in self.starts:
            here = [run for run in self.runs if (run["law"], run["n"], run["start"]) == (law, n, start)]
            owed = seeds - sum(run["status"] != "cancelled" or run["job"] in self.entry["came_late"] for run in here)
            made = [self._run(law, spec, n, start, len(here) + at) for at in range(max(0, owed))]
            self.runs += made if self.workers is None else [dict(run, status="queued", will=run) for run in made]
            self.runs = [{key: value for key, value in run.items() if key not in ("ran", "word")} if run["status"] == "queued" else run for run in self.runs]

    def work(self) -> None:
        free = 0 if self.workers is None else self.workers - sum(run["status"] == "leased" for run in self.runs)
        for at, run in enumerate(self.runs):
            if free > 0 and run["status"] == "queued":
                self.runs[at] = run["will"]
                free -= 1

    def _run(self, law: str, spec: dict, n: int, start: str, seed: int) -> dict:
        run, part, turn = {"job": str(len(self.runs)) + f"-{start}-{seed}", "law": law, "n": n, "start": start, "seed": seed}, _parts(spec), self.draw.random()
        if turn < self.slow and law != self.entry["law"]:
            return dict(run, status="leased", ran=1e6)
        if turn > 1.0 - self.fails - self.stopped:
            return dict(run, status="failed" if turn > 1.0 - self.fails else "cancelled")
        does = part["a"] > 1.1 and part["c"] > 0 and 4.6 < part["b"] / part["c"] < 7.4 and part["beta"] > 2.8 and part["k"] == 4 and abs(part["in"] - 0.5) < 0.1
        return dict(run, status="done", word=W.FLAT if does else "ends as a web", seconds=5.0, sweep=0.0 if start == "square" and does else math.exp(self.draw.gauss(15, 1)) * (1.0 - 0.8 * part["swap"]))

    def end_runs_asked_by(self, by: str, *, reason: str) -> tuple[int, int]:
        for run in self.runs:
            if E.asked_by(self.entry["law"], run["law"]) == by and run["status"] in ("queued", "leased"):
                run["status"] = "cancelled"
        return 0, 0

    def end_runs(self, jobs: list[str], *, reason: str) -> int:
        for run in self.runs:
            if run["job"] in jobs:
                run["status"] = "cancelled"
        return len(jobs)


def _mapped(fleet: Dry, n: int, known: dict | None) -> dict:
    spec = _spec()
    fleet.entry = entry = {"law": W.fingerprint(spec), "n": n, "phase": E.AS_DRAWN, "asked": {}, "given_up": {}, "cut": {}, "came_late": [], "left_out": [], "word": None, "edges": {}, "best": None}
    for _ in range(60 if fleet.workers is None else 4000):
        fleet.work()
        E._step(fleet, fleet, entry, spec, fleet.runs, known)
        if entry["word"] is not None:
            E._give_up(fleet, entry, len(fleet.starts) - len(entry["left_out"]), fleet.runs)
        if entry["phase"] in (E.DONE, E.UNSTEADY):
            return entry
    raise AssertionError(f"stuck in {entry['phase']} at N={n}")


@pytest.mark.parametrize("given", [{"slow": 0.0, "fails": 0.0, "stopped": 0.0}, {"slow": 0.06, "fails": 0.02, "stopped": 0.05}, {"slow": 0.3, "fails": 0.0, "stopped": 0.0}, {"slow": 0.3, "fails": 0.0, "stopped": 0.0, "workers": 16}, {"slow": 0.0, "fails": 0.0, "stopped": 0.0, "workers": 16}])
def test_runs_that_come_too_late_fail_or_are_stopped_by_hand_leave_no_law_waiting(given):
    fleet = Dry(5, **given)
    entry = _mapped(fleet, 64, None)
    assert entry["phase"] == E.DONE and W.all_closed(entry["edges"]) and 2.7 < entry["edges"]["beta"]["down"]["held_to"] < 3.1
    assert bool(entry["came_late"]) is bool(given["slow"]) and bool(entry["given_up"]) is bool(given["slow"] or "workers" in given)
    assert all(one["late"] or one["yes"] == 0 and one["of"] >= W.NONE_OF for one in entry["given_up"].values())
    larger = _mapped(fleet, 256, entry["edges"])
    assert larger["phase"] == E.DONE and 2.7 < larger["edges"]["beta"]["down"]["held_to"] < 3.1 and len(larger["asked"]) < len(entry["asked"])
    assert not [run for run in fleet.runs if run["status"] == "leased" and run["law"] in entry["given_up"]]
