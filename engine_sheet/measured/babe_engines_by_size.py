from __future__ import annotations

import os
import statistics
import sys
import time
from pathlib import Path

from quiet_engine_today import LAWS

from graph_scale_dynamics.research import babe_draws as D
from graph_scale_dynamics.research import babe_moves as B
from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.research import sheet_moves as S

LAW = LAWS["a283415b"]
ENGINES = {"quiet": (Q, lambda n: n <= Q.LARGEST), "sheet": (S, lambda n: S.covers(LAW, n)), "babe_moves": (B, lambda n: B.covers(LAW, n)), "babe_draws": (D, lambda n: D.covers(LAW, n))}
CHANGES = {"quiet": 24, "sheet": 400, "babe_moves": 400, "babe_draws": 2000}
LONGEST = 1.5
CALLED = "a call's own checking and copying of the graph counted in"


def a_change(name: str, n: int, start: dict, key: int, most: int) -> tuple[float, int]:
    engine = ENGINES[name][0]
    engine.let_go()
    edges = [tuple(pair) for pair in start["edges"].tolist()]
    given = {"moves_to": 1e18, "last": start["last"]}
    if name == "babe_draws":
        edges = engine.run(LAW, n, edges, key, most=0, **given)["edges"]
    else:
        engine.chance(LAW, n, edges)
    began = time.process_time()
    made = engine.run(LAW, n, edges, key, most=most, seconds=LONGEST if n <= 4096 else 60.0, **given)
    return time.process_time() - began, made["events"]


def main(sizes: str, ages: str, seeds: int, times: int) -> None:
    processor = next(line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines() if line.startswith("model name"))
    print(f"{processor}; load {os.getloadavg()[0]:.2f}; the law a283415b; {seeds} seeds, the least of {times} times each, the mean of the seeds, {CALLED}; microseconds a change")
    print("nodes | sweeps behind it | " + " | ".join(ENGINES) + " | fastest | fastest with the quiet engine's runs")
    for n in (int(value) for value in sizes.split(",")):
        for age in (int(value) for value in ages.split(",")):
            starts = [D.run(LAW, n, [], seed, moves_to=float(n) * age) for seed in range(1, seeds + 1)]
            told: dict = {}
            for name, (_engine, covers) in ENGINES.items():
                if not covers(n):
                    continue
                most = max(CHANGES[name], 4 * n) if n > 4096 and name == "babe_draws" else CHANGES[name]
                each = []
                for seed, start in enumerate(starts, 1):
                    took = []
                    for _time in range(times):
                        spent, events = a_change(name, n, start, seed, most)
                        took.append(1e6 * spent / max(1, events))
                        if spent > LONGEST:
                            break
                    each.append(min(took))
                told[name] = statistics.fmean(each)
            same = {name: value for name, value in told.items() if name != "babe_draws"}
            print(f"{n:,} | {age:,} | " + " | ".join(f"{told[name]:,.2f}" if name in told else "-" for name in ENGINES) + f" | {min(told, key=told.get)} | {min(same, key=same.get) if same else '-'}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
