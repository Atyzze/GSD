from __future__ import annotations

import os
import statistics
import sys
import time
from pathlib import Path

from quiet_engine_today import LAWS

from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.research import sheet_moves as S


def timed(engine, law, n, edges, last, seed, most) -> tuple[float, dict]:
    engine.let_go()
    began = time.process_time()
    made = engine.run(law, n, edges, seed, moves_to=1e18, last=last, most=most)
    return 1e6 * (time.process_time() - began), made


def main(n: int, most: int, times: int, seeds: int, grown: str) -> None:
    processor = next(line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines() if line.startswith("model name"))
    print(f"{processor}; load {os.getloadavg()[0]:.2f}; {n} nodes; {seeds} seeds, {times} times each, old and new in turn; the least and the median of the times; microseconds")
    print("law | begun after | links | changes | weighed | a change, old: least, median | new: least, median | old / new by medians | a weighing, old | new")
    for name, law in LAWS.items():
        for after in (int(value) for value in grown.split(",")):
            rows = []
            for seed in range(1, seeds + 1):
                start = Q.run(law, n, [], seed, moves_to=1e18, most=after) if after else {"edges": [], "last": 0.0}
                took = {Q: [], S: []}
                for _time in range(times):
                    for engine in (Q, S):
                        spent, made = timed(engine, law, n, start["edges"], start["last"], seed, most)
                        took[engine].append(spent)
                        told = made if engine is S else None
                rows.append((len(told["edges"]), told["events"], told["weighed"], *(pick(took[engine]) for engine in (Q, S) for pick in (min, statistics.median))))
            links, events, weighed, old_least, old, new_least, new = (sum(row[place] for row in rows) for place in range(7))
            print(f"{name} | {after:,} | {links / seeds:.0f} | {events:,} | {weighed:,} | {old_least / events:.1f}, {old / events:.1f} | {new_least / events:.2f}, {new / events:.2f} | {old / new:.0f} "
                  f"({min(row[4] / row[6] for row in rows):.0f} to {max(row[4] / row[6] for row in rows):.0f} by seed) | {old / weighed:.0f} | {new / weighed:.1f}", flush=True)


if __name__ == "__main__":
    main(*(int(value) for value in sys.argv[1:5]), sys.argv[5])
