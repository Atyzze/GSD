from __future__ import annotations

import bisect
import json
import math
import statistics
from functools import lru_cache

CONTRACT = "gsd-run-forecast-1"
TABLE = "price_of_a_move.json"
TABLE_CONTRACT = "gsd-price-of-a-move-1"
STEP = 4
DENSITIES = (0.01, 1.0, 2.2, 3.5, 5.0, 7.0, 9.0, 13.0)
LEAST, KEPT = 20, 101
TOLD, FIRST, UNCERTIFIED, UNTIMED = ("told", "its first size", "no smaller size certified", "no smaller size timed")
PASSES = 2
AGREED = 2
END_TIMES, END_OVER, WORTH = 2, 4, 0.75
REASONS = {TOLD: "a smaller size of this start ended with a certificate and a time",
           FIRST: "nothing of this start has ended at a smaller size",
           UNCERTIFIED: "every run of this start at a smaller size ended without a certificate, so none says how long is enough: its time is told as if it took as long again",
           UNTIMED: "no certified run of this start at a smaller size has its time recorded"}
HERE, EVERY_DENSITY, STUDY, BEYOND = ("this folder's runs of its density", "this folder's runs of every density", "study 195's runs",
                                      "beyond every size run: the last step's growth again")
SAID = ("a run's length is told as the most moves a node any certified seed of its start needed at a smaller size, and no less than a run of its size can end "
        "at; its time as the typical length there times this size's nodes times the price of a move; its graph is told to stop changing when it did at the smaller sizes, where a look at twice that length still agreed; the price grows from size to size as it did for other laws' graphs of the same density")


def density(edges: float, n: int) -> int:
    return bisect.bisect_left(DENSITIES, 2.0 * float(edges) / max(1, int(n)))


@lru_cache(maxsize=1)
def table() -> dict:
    from graph_scale_dynamics.resources import committed
    path = committed.path(TABLE)
    held = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    return held["growth"] if held.get("contract") == TABLE_CONTRACT and tuple(held.get("densities") or ()) == DENSITIES else {}


def growth(prices: dict[str, list[float]], n: int, at: int) -> tuple[float, str]:
    own = prices.get(f"{int(n)}|{at}") or []
    if len(own) >= LEAST:
        return statistics.median(own), HERE
    every = [ratio for key, ratios in prices.items() if key.startswith(f"{int(n)}|") for ratio in ratios]
    if len(every) >= LEAST:
        return statistics.median(every), EVERY_DENSITY
    held = table()
    if str(int(n)) in held:
        return float(held[str(int(n))][at]), STUDY
    return (float(held[str(max(int(size) for size in held))][at]) if held and int(n) > max(int(size) for size in held) else 1.0), BEYOND


def least(sweeps: int, multiplier: int) -> int:
    return PASSES * int(sweeps) * int(multiplier)


def price(run: dict) -> float | None:
    return float(run["seconds"]) / (float(run.get("moves_a_node") or 1.0) * int(run["n"])) if run.get("seconds") else None


def at_rest(run: dict) -> bool:
    return bool(run.get("settled")) and AGREED * int(run["settled"]) <= float(run.get("moves_a_node") or 0.0) + 1e-9


def tell(runs: list[dict], n: int, prices: dict[str, list[float]], at_least: float = 0.0) -> dict:
    out = {"n": int(n), "moves_a_node": None, "settled": None, "seconds": None, "from_n": None, "basis": None}
    smaller = [run for run in runs if int(run["n"]) < int(n)]
    sure = [run for run in smaller if run.get("certified")]
    reason = FIRST if not smaller else UNCERTIFIED if not sure else TOLD if any(price(run) for run in sure) else UNTIMED
    timed = [run for run in (sure if reason == TOLD else smaller) if price(run)]
    if not timed:
        return dict(out, reason=reason)
    last = max(int(run["n"]) for run in timed)
    there = [run for run in timed if int(run["n"]) == last]
    at = density(statistics.median(run["edges"] for run in there), last)
    a_move, size, basis = statistics.median(price(run) for run in there), last, HERE
    while size < int(n):
        step = min(STEP, int(n) / size)
        found, basis = growth(prices, int(size * STEP), at)
        a_move *= found ** math.log(step, STEP)
        size *= step
    settled = [int(run["settled"]) for run in sure if run.get("settled")] if all(at_rest(run) for run in sure if run.get("settled")) else []
    typical = max(float(at_least), statistics.median(float(run.get("moves_a_node") or 1.0) for run in there))
    return dict(out, reason=reason, moves_a_node=max([float(at_least), *(float(run.get("moves_a_node") or 0.0) for run in sure)]) if reason == TOLD else None,
                settled=max(settled, default=None), from_n=last, basis=basis, seconds=typical * int(n) * a_move)


def end_told(told: dict, spec: dict | None) -> float | None:
    zero = bool(((spec or {}).get("dynamics") or {}).get("zero_temperature"))
    return END_TIMES * float(told["settled"]) if zero and told.get("settled") else None


def may_end(looks: list[dict], told: float | None, n: int) -> bool:
    from graph_scale_dynamics.observability.course import agree
    if told is None or not looks:
        return False
    now = int(looks[-1]["sweeps"])
    return now >= told and int(looks[0]["sweeps"]) * END_OVER <= now and all(
        agree(look, looks[-1], n) for look in looks if int(look["sweeps"]) * END_OVER >= now)


def end_of(looks: list[dict], told: float | None, n: int) -> dict | None:
    return next((looks[at] for at in range(len(looks)) if may_end(looks[:at + 1], told, n)), None)


def learn(prices: dict[str, list[float]], runs: list[dict], run: dict) -> None:
    here, n = price(run), int(run["n"])
    below = [found for found in (price(each) for each in runs if int(each["n"]) * STEP == n and each.get("certified")) if found]
    if here is None or not run.get("certified") or not below:
        return
    key = f"{n}|{density(run['edges'], n)}"
    prices[key] = ((prices.get(key) or []) + [float(f"{here / statistics.median(below):.4g}")])[-KEPT:]


__all__ = ["BEYOND", "CONTRACT", "DENSITIES", "END_OVER", "END_TIMES", "EVERY_DENSITY", "FIRST", "HERE", "KEPT", "LEAST", "REASONS", "SAID", "STEP", "STUDY", "TABLE",
           "TABLE_CONTRACT", "TOLD", "UNCERTIFIED", "UNTIMED", "WORTH", "at_rest", "density", "end_of", "end_told", "growth", "learn", "least", "may_end", "price", "table", "tell"]
