from __future__ import annotations

import math

from graph_scale_dynamics.observability import conditions as C

CONTRACT = "gsd-start-table-1"
BLIND = "blind"
ORDER = C.ORDER
SAID = ("each start of the blind draw, size by size, read from its chains counted run by run (a seed run twice counts "
        "twice, as it cost twice): how many ran, the share that ended with no edge, a chain's seconds (median and 90th "
        "percentile, the lower value where two share the middle) and moves (median), the median chain's mean degree at "
        "its end (twice its edges over N), and a seed's peak memory (its last whole attempt's, one process for all its "
        "starts, so a size's median over its seeds); the blind campaigns alone, read from a study's bundle")


def _number(value, digits: int):
    return None if value is None else round(float(value), digits)


def table_of(cells, memory) -> dict:
    held: dict[str, dict[int, dict]] = {}
    for row in cells or []:
        if row.get("start") is None or row.get("n") is None or not row.get("chains"):
            continue
        n, chains = int(row["n"]), int(row["chains"])
        edges = row.get("edges_median")
        held.setdefault(str(row["start"]), {})[n] = {
            "chains": chains, "empty_share": round(int(row.get("empty") or 0) / chains, 4),
            "seconds_median": _number(row.get("seconds_median"), 3), "seconds_p90": _number(row.get("seconds_p90"), 3),
            "seconds_total": _number(row.get("seconds_total"), 1),
            "moves_median": None if row.get("moves_median") is None else int(row["moves_median"]),
            "mean_degree_median": None if edges is None else round(2.0 * float(edges) / n, 3)}
    peaks = {int(row["n"]): {"seeds": int(row["seeds"]), "median_bytes": int(row["median_bytes"]),
                             "most_bytes": int(row["most_bytes"])}
             for row in memory or [] if row.get("n") is not None and row.get("median_bytes") is not None}
    starts = [name for name in ORDER if name in held] + sorted(name for name in held if name not in ORDER)
    sizes = sorted({n for found in held.values() for n in found} | set(peaks))
    return {"contract": CONTRACT, "said": SAID, "starts": starts, "names": {k: v for k, v in C.SAID.items() if k in held},
            "sizes": sizes,
            "cells": {name: {str(n): cell for n, cell in sorted(held[name].items())} for name in starts},
            "memory": {str(n): found for n, found in sorted(peaks.items())}}


def disc(values, q: float):
    ordered = sorted(v for v in values if v is not None)
    return ordered[max(0, math.ceil(q * len(ordered)) - 1)] if ordered else None


def cells_of(chains) -> list[dict]:
    held: dict[tuple, list[dict]] = {}
    for row in chains or []:
        start = row.get("start", row.get("chain"))
        if row.get("ran") and start is not None and row.get("n") is not None:
            held.setdefault((str(start), int(row["n"])), []).append(row)
    out = []
    for (start, n), rows in sorted(held.items()):
        seconds = [row.get("seconds") for row in rows]
        out.append({"start": start, "n": n, "chains": len(rows),
                    "empty": sum(1 for row in rows if not row.get("final_edges")),
                    "seconds_median": disc(seconds, 0.5), "seconds_p90": disc(seconds, 0.9),
                    "seconds_total": sum(s for s in seconds if s is not None) if any(s is not None for s in seconds)
                    else None,
                    "moves_median": disc([row.get("moves") for row in rows], 0.5),
                    "edges_median": disc([row.get("final_edges") for row in rows], 0.5)})
    return out


def memory_of(chains) -> list[dict]:
    seeds: dict[int, dict[str, int]] = {}
    for row in chains or []:
        if row.get("n") is not None and row.get("job_id") and row.get("seed_peak_memory_bytes"):
            seeds.setdefault(int(row["n"]), {})[str(row["job_id"])] = int(row["seed_peak_memory_bytes"])
    return [{"n": n, "seeds": len(found), "median_bytes": disc(found.values(), 0.5), "most_bytes": max(found.values())}
            for n, found in sorted(seeds.items())]


def of_bundle(chains, campaigns) -> dict:
    blind = [str(c.get("campaign_id")) for c in campaigns or []
             if (c.get("study_design") or {}).get("kind") == BLIND]
    rows = [row for row in chains or [] if str(row.get("campaign_id")) in blind]
    return dict(table_of(cells_of(rows), memory_of(rows)), campaigns=blind)


__all__ = ["BLIND", "CONTRACT", "ORDER", "SAID", "cells_of", "disc", "memory_of", "of_bundle", "table_of"]
