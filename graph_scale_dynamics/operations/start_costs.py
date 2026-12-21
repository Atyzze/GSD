from __future__ import annotations

import json
import math

from graph_scale_dynamics.research.range_edges import STARTS

CONTRACT = "gsd-start-costs-6"
TIME_LEAST, TIME_MOST = 1.0, 3.0
EDGES_LEAST, EDGES_MOST = 1.0, 1.0
FIT_FROM = 1024
MEMORY_SAFETY = 1.1
SAID = ("a seed is one run of one start, with its own seconds, its own memory and the most edges its graph held, so a "
        "start's time a seed runs from its fastest seed to its slowest; every stretch of a run that was stopped and went "
        "on is counted, as its measurement sums them; a run two campaigns hold is one run; a seed run more than once at a "
        "size, as one whose longer run followed a refusal, is one seed, timed by the run that went furthest; a run with "
        "no time recorded is counted and left out of the times. A size a start has not run is priced from its own growth "
        "between the last two sizes it ran, held between N and N cubed. A seed's memory is the most the system saw its "
        "process hold; one line is fitted a law over its seeds of every start from N=1,024, a base and a price an edge, "
        "and prices a start where it has not run at its edges grown as N, a tenth more kept in hand; its reach is the "
        "largest size that fits the push's room. A size's seeds are those of its starts added up")


TREND_SAID = ("each start's time a seed over N: a straight line through the logarithms of its median seconds at the sizes "
              "it ran from N=1,024 (its last two below that where it ran no more), its power held between 1 and 3, "
              "anchored at the largest size it ran, and so priced at every size of the ladder; its memory over N is "
              "what its seeds held where it ran and the law's price of its edges grown as N where it did not")


def _chains(raw) -> list[dict]:
    try:
        found = json.loads(raw) if isinstance(raw, str) else (raw or [])
    except ValueError:
        return []
    return [chain for chain in found if isinstance(chain, dict) and chain.get("start") and not chain.get("skipped")]


def _edges(chain: dict) -> int | None:
    final = chain.get("final") or {}
    for value in (final.get("peak_edge_count"), final.get("edge_count"), chain.get("peak_edges")):
        if isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0:
            return int(value)
    return None


_TOTALS: dict[str, dict[str, float]] = {}
TOTALS_KEPT = 20_000


def whole_seconds(repo, law: str, artifacts) -> dict[str, dict[str, float]]:
    from graph_scale_dynamics.reporting.study_tables import summed_seconds
    wanted = sorted({str(each) for each in artifacts if each})
    owed = [each for each in wanted if each not in _TOTALS]
    if owed:
        for row in repo.conn.execute(
                "SELECT m.input_artifact AS artifact, m.metrics_json::jsonb #>> '{chain_mixing,chain_seconds}' AS said "
                f"FROM measurements m WHERE m.candidate_id=? AND m.input_artifact IN ({','.join('?' for _ in owed)})",
                (str(law), *owed)).fetchall():
            found = {start: value for start, value in summed_seconds(row["said"]).items() if value > 0}
            if found:
                _TOTALS[str(row["artifact"])] = found
        while len(_TOTALS) > TOTALS_KEPT:
            _TOTALS.pop(next(iter(_TOTALS)))
    return {each: _TOTALS[each] for each in wanted if each in _TOTALS}


def seeds_of(repo, law: str) -> list[dict]:
    rows = [dict(row) for row in repo.conn.execute(
            "SELECT s.n AS n, s.seed AS seed, s.start AS start, s.chains_json AS chains_json, s.result_artifact AS artifact, "
            "(SELECT MAX(a.peak_rss_bytes) FROM attempts a WHERE a.job_id=s.job_id AND a.exit_code=0) AS peak "
            "FROM seed_chains s WHERE s.candidate_id=? ORDER BY s.n, s.start, s.seed", (str(law),)).fetchall()]
    totals = whole_seconds(repo, law, [row["artifact"] for row in rows])
    runs, seen = [], set()
    for row in rows:
        chain = next((each for each in _chains(row["chains_json"]) if str(each["start"]) == str(row["start"])), None)
        if chain is None or (row["artifact"] and row["artifact"] in seen):
            continue
        seen.add(row["artifact"])
        runs.append({"n": int(row["n"]), "start": str(row["start"]), "seed": int(row["seed"]), "edges": _edges(chain),
                     "peak": int(row["peak"]) if row["peak"] else None, "seconds": float(chain.get("seconds") or 0.0),
                     "whole": (totals.get(str(row["artifact"])) or {}).get(str(row["start"]))})
    return one_a_seed(runs)


def one_a_seed(runs: list[dict]) -> list[dict]:
    found: dict[tuple[int, str, int], list[dict]] = {}
    for run in runs:
        found.setdefault((int(run["n"]), str(run["start"]), int(run["seed"])), []).append(run)

    def most(held: list[dict], key: str):
        return max((run[key] for run in held if run.get(key)), default=None)
    return [{"n": n, "start": start, "seed": seed, "runs": len(held), "edges": max(
             (run["edges"] for run in held if run["edges"] is not None), default=None), "peak": most(held, "peak"),
             "seconds": float(most(held, "whole") or round(sum(float(run["seconds"]) for run in held), 6))}
            for (n, start, seed), held in sorted(found.items())]


def _median(values: list[float]) -> float:
    ordered = sorted(values)
    return ordered[len(ordered) // 2]


def _exponent(lower: tuple[int, float], upper: tuple[int, float]) -> float | None:
    if lower[1] <= 0 or upper[1] <= 0 or upper[0] <= lower[0]:
        return None
    return math.log(upper[1] / lower[1]) / math.log(upper[0] / lower[0])


def by_start(seeds: list[dict]) -> dict[str, dict[int, dict]]:
    out: dict[str, dict[int, dict]] = {}
    for seed in seeds:
        held = out.setdefault(seed["start"], {}).setdefault(seed["n"], {"seconds": [], "edges": [], "peaks": [], "seeds": 0,
                                                                       "runs": 0})
        held["seeds"] += 1
        held["runs"] += int(seed.get("runs") or 1)
        if seed["seconds"] > 0:
            held["seconds"].append(seed["seconds"])
        if seed["edges"] is not None:
            held["edges"].append(seed["edges"])
        if seed["peak"]:
            held["peaks"].append(int(seed["peak"]))
    return out


def memory_fit(seeds: list[dict]) -> dict | None:
    points = [(float(seed["edges"]), float(seed["peak"])) for seed in seeds
              if seed["peak"] and seed["n"] >= FIT_FROM and seed["edges"] is not None]
    if len(points) < 2 or len({x for x, _ in points}) < 2:
        return None
    mean_x = sum(x for x, _ in points) / len(points)
    mean_y = sum(y for _, y in points) / len(points)
    spread = sum((x - mean_x) ** 2 for x, _ in points)
    slope = sum((x - mean_x) * (y - mean_y) for x, y in points) / spread
    if slope <= 0:
        return None
    base = max(0.0, mean_y - slope * mean_x)
    worst = max(y / (base + slope * x) for x, y in points)
    return {"base_bytes": int(base), "bytes_an_edge": round(slope, 3), "seeds": len(points),
            "worst_ratio": round(worst, 3), "from_n": min(seed["n"] for seed in seeds if seed["n"] >= FIT_FROM)}


def _grow(sizes: dict[int, float], n: int, least: float, most: float) -> float | None:
    if not sizes:
        return None
    if n in sizes:
        return sizes[n]
    ran = sorted(m for m in sizes if sizes[m] > 0)
    if not ran:
        return 0.0
    last = ran[-1]
    power = _exponent((ran[-2], sizes[ran[-2]]), (last, sizes[last])) if len(ran) > 1 else None
    power = least if power is None else min(most, max(least, power))
    return sizes[last] * (n / last) ** power


def trend(seconds: dict[int, float]) -> dict | None:
    sizes = sorted(n for n, value in seconds.items() if value > 0)
    used = [n for n in sizes if n >= FIT_FROM] or sizes[-2:]
    if len(used) < 2:
        return None
    xs, ys = [math.log(n) for n in used], [math.log(seconds[n]) for n in used]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    spread = sum((x - mx) ** 2 for x in xs)
    if spread <= 0:
        return None
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / spread
    power = min(TIME_MOST, max(TIME_LEAST, slope))
    anchor = used[-1]
    return {"power": round(power, 3), "fitted": round(slope, 3), "sizes": used, "anchor": anchor,
            "anchor_seconds": round(seconds[anchor], 3)}


def along(fitted: dict | None, n: int) -> float | None:
    if fitted is None:
        return None
    return float(fitted["anchor_seconds"]) * (float(n) / float(fitted["anchor"])) ** float(fitted["power"])


def asks(fit: dict | None, edges: float | None) -> int | None:
    if fit is None or edges is None:
        return None
    return int(math.ceil((fit["base_bytes"] + fit["bytes_an_edge"] * edges) * MEMORY_SAFETY * fit["worst_ratio"]))


def placed(start: str) -> tuple[int, str]:
    return (STARTS.index(start) if start in STARTS else len(STARTS), start)


def reading(repo, law: str, *, room_bytes: int | None, ladder) -> dict:
    seeds = seeds_of(repo, law)
    if not seeds:
        return {"contract": CONTRACT, "said": SAID, "starts": [], "rungs": [], "fit": None}
    fit, out = memory_fit(seeds), []
    for start, sizes in by_start(seeds).items():
        seconds = {n: _median(held["seconds"]) for n, held in sizes.items() if held["seconds"]}
        edges = {n: _median(held["edges"]) for n, held in sizes.items() if held["edges"]}
        ran, fitted, rows = sorted(sizes), trend(seconds), []
        for n in sorted(set(ran) | {int(m) for m in ladder if int(m) > max(ran)}):
            time, own = _grow(seconds, n, TIME_LEAST, TIME_MOST), _grow(edges, n, EDGES_LEAST, EDGES_MOST)
            held = sizes.get(n) or {"seconds": [], "peaks": [], "seeds": 0, "runs": 0}
            timed = held["seconds"]
            needs = max(held["peaks"]) if held["peaks"] else asks(fit, own)
            rows.append({"n": n, "ran": n in sizes, "seeds": int(held["seeds"]), "runs": int(held["runs"]),
                         "seconds": [round(min(timed), 2), round(_median(timed), 2), round(max(timed), 2)] if timed
                         else None, "untimed": int(held["seeds"]) - len(timed),
                         "priced_seconds": None if time is None else round(time, 2),
                         "trend_seconds": None if fitted is None else round(along(fitted, n), 2),
                         "edges": None if own is None else int(own), "needs_bytes": needs,
                         "held_bytes": int(_median(held["peaks"])) if held["peaks"] else None,
                         "fits": None if needs is None or room_bytes is None else needs <= room_bytes})
        growth = _exponent((ran[-2], seconds[ran[-2]]), (ran[-1], seconds[ran[-1]])) if (
            len(ran) > 1 and ran[-2] in seconds and ran[-1] in seconds) else None
        out.append({"start": start, "sizes": rows, "growth": None if growth is None else round(growth, 2),
                    "trend": fitted, "reach": max((row["n"] for row in rows if row["fits"]), default=None)})
    out.sort(key=lambda row: placed(row["start"]))
    return {"contract": CONTRACT, "said": SAID, "starts": out, "rungs": rungs(seeds), "fit": fit, "room_bytes": room_bytes,
            "trend_said": TREND_SAID}


def rungs(seeds: list[dict]) -> list[dict]:
    out: dict[int, dict] = {}
    for seed in seeds:
        held = out.setdefault(int(seed["n"]), {"n": int(seed["n"]), "seeds": 0, "by_start": {}})
        held["seeds"] += 1
        held["by_start"][seed["start"]] = held["by_start"].get(seed["start"], 0) + 1
    return [dict(held, by_start=dict(sorted(held["by_start"].items(), key=lambda kv: placed(kv[0]))))
            for _, held in sorted(out.items())]


__all__ = ["CONTRACT", "MEMORY_SAFETY", "SAID", "TREND_SAID", "along", "asks", "by_start", "memory_fit", "one_a_seed",
           "reading", "rungs", "seeds_of", "trend", "whole_seconds"]
