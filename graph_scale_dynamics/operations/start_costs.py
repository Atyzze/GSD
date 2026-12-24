from __future__ import annotations

import json
import math

from graph_scale_dynamics.research.range_edges import STARTS
from graph_scale_dynamics.scheduling import fleet_engine

CONTRACT = "gsd-start-costs-8"
FIT_FROM = 1024
MEMORY_SAFETY = 1.1
SAID = ("a seed is one run of one start, with its own seconds, its own memory and the most edges its graph held, so a "
        "start's time a seed is the mean of its seeds, told with its fastest and its slowest; a seed still running counts with the time it has run so far, so the mean is then at the least; every stretch of a run that was stopped and went "
        "on is counted, as its measurement sums them; a run two campaigns hold is one run; a seed run more than once at a "
        "size, as one whose longer run followed a refusal, is one seed, timed by the run that went furthest; a run with "
        "no time recorded is counted and left out of the times. The time of a size a start has not run is told as every run is told ahead "
        "(run_forecast): its length at smaller sizes times the price of a move there, grown as other laws' graphs of its density did. A seed's memory is the most the system saw its "
        "process hold; one line is fitted a law over its seeds of every start from N=1,024, a base and a price an edge, "
        "and prices a start where it has not run at its edges grown as N, a tenth more kept in hand; its reach is the "
        "largest size that fits the push's room. A size's seeds are those of its starts added up")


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
            "SELECT s.n AS n, s.seed AS seed, s.start AS start, s.chains_json AS chains_json, s.result_artifact AS artifact, s.created_utc AS made, "
            "(SELECT MAX(a.peak_rss_bytes) FROM attempts a WHERE a.job_id=s.job_id AND a.exit_code=0) AS peak "
            "FROM seed_chains s WHERE s.candidate_id=? ORDER BY s.n, s.start, s.seed", (str(law),)).fetchall()]
    totals = whole_seconds(repo, law, [row["artifact"] for row in rows])
    spans, mine = fleet_engine.spans(repo.conn), fleet_engine.in_use(repo.conn)
    runs, seen = [], set()
    for row in rows:
        chain = next((each for each in _chains(row["chains_json"]) if str(each["start"]) == str(row["start"])), None)
        if chain is None or (row["artifact"] and row["artifact"] in seen):
            continue
        seen.add(row["artifact"])
        same = fleet_engine.at(spans, row.get("made")) == mine
        runs.append({"n": int(row["n"]), "start": str(row["start"]), "seed": int(row["seed"]), "edges": _edges(chain),
                     "peak": int(row["peak"]) if row["peak"] else None, "seconds": float(chain.get("seconds") or 0.0) if same else 0.0,
                     "moves": float((chain.get("parts") or {}).get("moves") or 0.0), "certified": chain.get("certified") is not False,
                     "whole": (totals.get(str(row["artifact"])) or {}).get(str(row["start"])) if same else None})
    return one_a_seed(runs)


def one_a_seed(runs: list[dict]) -> list[dict]:
    found: dict[tuple[int, str, int], list[dict]] = {}
    for run in runs:
        found.setdefault((int(run["n"]), str(run["start"]), int(run["seed"])), []).append(run)

    def most(held: list[dict], key: str):
        return max((run[key] for run in held if run.get(key)), default=None)
    return [{"n": n, "start": start, "seed": seed, "runs": len(held), "moves_a_node": max(float(run.get("moves") or 0.0) for run in held) / n,
             "certified": any(run.get("certified", True) for run in held), "edges": max(
             (run["edges"] for run in held if run["edges"] is not None), default=None), "peak": most(held, "peak"),
             "seconds": float(most(held, "whole") or round(sum(float(run["seconds"]) for run in held), 6))}
            for (n, start, seed), held in sorted(found.items())]


def _median(values: list[float]) -> float:
    ordered = sorted(values)
    return ordered[len(ordered) // 2]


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


def asks(fit: dict | None, edges: float | None) -> int | None:
    if fit is None or edges is None:
        return None
    return int(math.ceil((fit["base_bytes"] + fit["bytes_an_edge"] * edges) * MEMORY_SAFETY * fit["worst_ratio"]))


def placed(start: str) -> tuple[int, str]:
    return (STARTS.index(start) if start in STARTS else len(STARTS), start)


def times_of(seeds: list[dict], going: list[dict]) -> dict:
    held = {int(seed["seed"]): float(seed["seconds"]) for seed in seeds if seed["seconds"] > 0}
    goes = {int(run["seed"]): float(run["seconds"]) for run in going}
    ran = sorted(max(held.get(seed, 0.0), goes.get(seed, 0.0)) for seed in {*held, *goes})
    return {"seconds": [round(ran[0], 2), round(sum(ran) / len(ran), 2), round(ran[-1], 2)] if ran else None, "timed": len(ran),
            "going": [{"seed": seed, "seconds": round(seconds, 1)} for seed, seconds in sorted(goes.items())]}


def reading(repo, law: str, *, room_bytes: int | None, ladder, prices: dict | None = None, least=None) -> dict:
    from graph_scale_dynamics.operations import run_times
    from graph_scale_dynamics.research import run_forecast
    seeds = seeds_of(repo, law)
    if not seeds:
        return {"contract": CONTRACT, "said": SAID, "starts": [], "rungs": [], "fit": None}
    fit, out, going = memory_fit(seeds), [], run_times.running(repo, law=str(law))
    for start, sizes in by_start(seeds).items():
        own_runs = [dict(seed, edges=seed["edges"] or 0) for seed in seeds if seed["start"] == start]
        edges = {n: _median(held["edges"]) for n, held in sizes.items() if held["edges"]}
        ran, rows = sorted(sizes), []
        last = max(edges, default=None)
        for n in sorted(set(ran) | {int(m) for m in ladder if int(m) > max(ran)}):
            own = edges.get(n) if n in edges or last is None else edges[last] * n / last
            held = sizes.get(n) or {"seconds": [], "peaks": [], "seeds": 0, "runs": 0}
            timed = times_of([seed for seed in own_runs if seed["n"] == n], [run for run in going if (run["n"], run["start"]) == (n, start)])
            needs = max(held["peaks"]) if held["peaks"] else asks(fit, own)
            rows.append({"n": n, "ran": n in sizes, "seeds": int(held["seeds"]), "runs": int(held["runs"]),
                         "seconds": timed["seconds"], "going": timed["going"], "untimed": max(0, int(held["seeds"]) - timed["timed"]),
                         "told": None if n in sizes and timed["seconds"] else run_forecast.tell(own_runs, n, prices or {}, least(n) if least else 0.0),
                         "edges": None if own is None else int(own), "needs_bytes": needs,
                         "held_bytes": int(_median(held["peaks"])) if held["peaks"] else None,
                         "fits": None if needs is None or room_bytes is None else needs <= room_bytes})
        out.append({"start": start, "sizes": rows, "reach": max((row["n"] for row in rows if row["fits"]), default=None)})
    out.sort(key=lambda row: placed(row["start"]))
    return {"contract": CONTRACT, "said": SAID, "starts": out, "rungs": rungs(seeds), "fit": fit, "room_bytes": room_bytes}


def told_seconds(found: dict | None) -> dict[tuple[int, str], float]:
    return {(int(size["n"]), str(row["start"])): float(size["told"]["seconds"]) for row in (found or {}).get("starts") or [] for size in row["sizes"]
            if (size.get("told") or {}).get("seconds") is not None}


def rungs(seeds: list[dict]) -> list[dict]:
    out: dict[int, dict] = {}
    for seed in seeds:
        held = out.setdefault(int(seed["n"]), {"n": int(seed["n"]), "seeds": 0, "by_start": {}})
        held["seeds"] += 1
        held["by_start"][seed["start"]] = held["by_start"].get(seed["start"], 0) + 1
    return [dict(held, by_start=dict(sorted(held["by_start"].items(), key=lambda kv: placed(kv[0]))))
            for _, held in sorted(out.items())]


__all__ = ["CONTRACT", "MEMORY_SAFETY", "SAID", "asks", "by_start", "memory_fit", "one_a_seed",
           "reading", "rungs", "seeds_of", "times_of", "told_seconds", "whole_seconds"]
