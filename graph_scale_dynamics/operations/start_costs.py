from __future__ import annotations

import json
import math

CONTRACT = "gsd-start-costs-1"
EMPTY = "empty"
TIME_LEAST, TIME_MOST = 1.0, 3.0
EDGES_LEAST, EDGES_MOST = 1.0, 1.0
FIT_FROM = 1024
MEMORY_SAFETY = 1.1
SAID = ("each start's own cost, read from its chains: every chain records its own seconds and the most edges its graph "
        "held, so a start's time a seed is its chain's, from the fastest seed to the slowest, beside the chain from "
        "empty's, which every seed runs; a size not run is priced from the start's own growth between the last two "
        "sizes it ran, held between N and N cubed. A seed's memory is the process's, one number for all its chains, "
        "so it is fitted once a law, over its seeds from N=1,024, as a base and a price an edge held (the most bytes "
        "the system saw a seed hold against the edges of all its chains together); a start alone at a size is that "
        "fit at the edges of its chain and the chain from empty, a tenth more kept in hand, and its reach the largest "
        "size that fits the push's room. A seed of chosen starts, when one has run, is set beside what was priced")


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


def seeds_of(repo, law: str) -> list[dict]:
    from graph_scale_dynamics.operations.chosen_starts import CAMPAIGNS_SQL, lists_of
    chosen = {str(row["campaign_id"]) for row in repo.conn.execute(CAMPAIGNS_SQL).fetchall()}
    partial_jobs = {job for jobs in lists_of(repo, law).values() for job in jobs}
    out = []
    for row in repo.conn.execute(
            "SELECT s.n AS n, s.seed AS seed, s.campaign_id AS campaign_id, s.job_id AS job_id, "
            "s.chains_json AS chains_json, "
            "(SELECT MAX(a.peak_rss_bytes) FROM attempts a WHERE a.job_id=s.job_id AND a.exit_code=0) AS peak "
            "FROM seed_chains s WHERE s.candidate_id=? ORDER BY s.n, s.seed", (str(law),)).fetchall():
        chains = _chains(row["chains_json"])
        if not chains:
            continue
        out.append({"n": int(row["n"]), "seed": int(row["seed"]), "partial": str(row["campaign_id"]) in chosen or str(row["job_id"]) in partial_jobs,
                    "peak": int(row["peak"]) if row["peak"] else None,
                    "chains": {str(c["start"]): {"seconds": float(c.get("seconds") or 0.0), "edges": _edges(c)}
                               for c in chains}})
    return out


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
        for start, chain in seed["chains"].items():
            held = out.setdefault(start, {}).setdefault(seed["n"], {"seconds": [], "edges": []})
            held["seconds"].append(chain["seconds"])
            if chain["edges"] is not None:
                held["edges"].append(chain["edges"])
    return out


def memory_fit(seeds: list[dict]) -> dict | None:
    points = [(float(sum(c["edges"] for c in seed["chains"].values())), float(seed["peak"])) for seed in seeds
              if seed["peak"] and seed["n"] >= FIT_FROM and all(c["edges"] is not None for c in seed["chains"].values())]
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
    ran = sorted(m for m in sizes if sizes[m] > 0)
    if not ran:
        return None
    if n in sizes:
        return sizes[n]
    last = ran[-1]
    power = _exponent((ran[-2], sizes[ran[-2]]), (last, sizes[last])) if len(ran) > 1 else None
    power = least if power is None else min(most, max(least, power))
    return sizes[last] * (n / last) ** power


def asks(fit: dict | None, edges: float | None) -> int | None:
    if fit is None or edges is None:
        return None
    return int(math.ceil((fit["base_bytes"] + fit["bytes_an_edge"] * edges) * MEMORY_SAFETY * fit["worst_ratio"]))


def reading(repo, law: str, *, room_bytes: int | None, ladder) -> dict:
    seeds = seeds_of(repo, law)
    if not seeds:
        return {"contract": CONTRACT, "said": SAID, "starts": [], "fit": None}
    starts = by_start(seeds)
    fit = memory_fit([seed for seed in seeds if not seed["partial"]])
    empty_edges = {n: _median(held["edges"]) for n, held in (starts.get(EMPTY) or {}).items() if held["edges"]}
    out = []
    for start, sizes in starts.items():
        seconds = {n: _median(held["seconds"]) for n, held in sizes.items() if held["seconds"]}
        edges = {n: _median(held["edges"]) for n, held in sizes.items() if held["edges"]}
        ran = sorted(sizes)
        rows = []
        for n in sorted(set(ran) | {int(m) for m in ladder if int(m) > max(ran)}):
            time = _grow(seconds, n, TIME_LEAST, TIME_MOST)
            own = _grow(edges, n, EDGES_LEAST, EDGES_MOST)
            beside = 0.0 if start == EMPTY else _grow(empty_edges, n, EDGES_LEAST, EDGES_MOST)
            alone = asks(fit, None if own is None or beside is None else own + beside)
            held = sizes.get(n)
            rows.append({"n": n, "ran": held is not None,
                         "seconds": None if held is None else [round(min(held["seconds"]), 2),
                                                               round(_median(held["seconds"]), 2),
                                                               round(max(held["seconds"]), 2)],
                         "seeds": 0 if held is None else len(held["seconds"]),
                         "priced_seconds": None if time is None else round(time, 2),
                         "edges": None if own is None else int(own), "alone_bytes": alone,
                         "fits": None if alone is None or room_bytes is None else alone <= room_bytes})
        growth = _exponent((ran[-2], seconds[ran[-2]]), (ran[-1], seconds[ran[-1]])) if (
            len(ran) > 1 and ran[-2] in seconds and ran[-1] in seconds) else None
        reach = max((row["n"] for row in rows if row["fits"]), default=None)
        checked = [{"n": seed["n"], "seed": seed["seed"], "peak": seed["peak"],
                    "priced": asks(fit, sum(c["edges"] or 0 for c in seed["chains"].values()))}
                   for seed in seeds if seed["partial"] and start in seed["chains"] and seed["peak"]]
        out.append({"start": start, "sizes": rows, "growth": None if growth is None else round(growth, 2),
                    "reach_alone": reach, "checked": checked})
    order = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")
    out.sort(key=lambda row: (order.index(row["start"]) if row["start"] in order else len(order), row["start"]))
    return {"contract": CONTRACT, "said": SAID, "starts": out, "fit": fit, "room_bytes": room_bytes}


__all__ = ["CONTRACT", "MEMORY_SAFETY", "SAID", "asks", "by_start", "memory_fit", "reading", "seeds_of"]
