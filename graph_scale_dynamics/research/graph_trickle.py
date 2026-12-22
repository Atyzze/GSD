from __future__ import annotations

from collections import Counter, defaultdict
from statistics import median

GRAPHS_CONTRACT = "gsd-graphs-by-rung-2"
BRANCHES = ("on", "done", "held", "stopped", "other", "in_progress")


def _branch(row: dict | None) -> str:
    if row is None:
        return "in_progress"
    return {"run_next": "on", "hold": "held", "stop": "stopped", "done": "done"}.get(str(row.get("action")),
                                                                                       "other")


def _final_by_rung(decisions: dict) -> dict:
    from graph_scale_dynamics.research.gate_tree import _final_by_rung as final_by_rung
    out = {}
    for law, rows in (decisions or {}).items():
        rows = sorted(rows or [], key=lambda r: str(r.get("decision_id") or ""))
        for n, row in final_by_rung(rows).items():
            out[(str(law), int(n))] = row
    return out


def _giant_share(n: int, census: dict | None) -> float | None:
    size = ((census or {}).get("largest_component") or {}).get("size")
    return float(size) / n if size and n else None


def _latest_runs(runs: list[dict] | None) -> dict:
    latest: dict = {}
    for row in runs or []:
        if row.get("n") is None:
            continue
        key = (str(row.get("candidate_id")), int(row["n"]), row.get("start"), row.get("seed"))
        if key not in latest or str(row.get("created_utc") or "") >= str(latest[key].get("created_utc") or ""):
            latest[key] = row
    return latest


def _median(values: list[float], digits: int = 3):
    return round(float(median(values)), digits) if values else None


def _share(part: int, whole: int):
    return round(part / whole, 4) if whole else None


def graphs_per_law_rung(seeds: dict | None) -> dict:
    out: Counter = Counter()
    if not seeds:
        return out
    columns = seeds.get("columns") or []
    laws = seeds.get("laws") or []
    try:
        i_law, i_n = columns.index("law"), columns.index("n")
    except ValueError:
        return out
    for row in seeds.get("rows") or []:
        if grown(row, columns):
            out[(str(laws[row[i_law]]), int(row[i_n]))] += 1
    return out


ONE_SHOT_ENDS = frozenset({"completed", "ceiling", "frozen", "budget", "mean_degree_cap"})


def grown(row: list, columns: list) -> bool:
    at = {name: i for i, name in enumerate(columns)}
    if "simulation_seconds" not in at or row[at["simulation_seconds"]] is None:
        return False
    ended = row[at["ended"]] if "ended" in at else None
    if ended is None or str(ended) in ONE_SHOT_ENDS:
        return True
    return any(row[at[name]] is not None for name in ("final_edges", "final_mean_degree") if name in at)


def build_graphs_by_rung(seeds: dict | None, runs: list[dict] | None, decisions: dict | None) -> dict:
    columns = (seeds or {}).get("columns") or []
    laws = (seeds or {}).get("laws") or []
    final = _final_by_rung(decisions or {})
    measured = _latest_runs(runs)
    rungs: dict = defaultdict(lambda: {"graphs": 0, "by_branch": Counter(), "laws": set(), "degrees": [],
                                       "giant": [], "measured": 0, "d_s_valid": 0, "kappa": []})
    if columns:
        index = {name: columns.index(name) for name in ("law", "n", "start", "seed", "final_mean_degree")}
        for row in (seeds or {}).get("rows") or []:
            if not grown(row, columns):
                continue
            law, n, start = str(laws[row[index["law"]]]), int(row[index["n"]]), row[index["start"]]
            entry = rungs[n]
            entry["graphs"] += 1
            entry["laws"].add(law)
            entry["by_branch"][_branch(final.get((law, n)))] += 1
            degree = row[index["final_mean_degree"]]
            if isinstance(degree, (int, float)):
                entry["degrees"].append(float(degree))
            metrics = (measured.get((law, n, start, row[index["seed"]])) or {}).get("metrics") or {}
            if not metrics:
                continue
            entry["measured"] += 1
            if (((metrics.get("chain_probes") or {}).get(start) or {}).get("d_s") or {}).get("valid"):
                entry["d_s_valid"] += 1
            kappa = (metrics.get("curvature") or {}).get(start) or {}
            if kappa.get("measured") and isinstance(kappa.get("mean"), (int, float)):
                entry["kappa"].append(float(kappa["mean"]))
            giant = _giant_share(n, (metrics.get("census") or {}).get(start))
            if giant is not None:
                entry["giant"].append(giant)
    by_rung = [{"n": n, "graphs": e["graphs"], "laws": len(e["laws"]),
                "by_branch": {key: e["by_branch"][key] for key in BRANCHES if e["by_branch"].get(key)},
                "median_mean_degree": _median(e["degrees"]),
                "median_giant_share": _median(e["giant"], 4), "measured": e["measured"],
                "d_s_readable_share": _share(e["d_s_valid"], e["measured"]),
                "median_curvature": _median(e["kappa"], 4), "curvature_read": len(e["kappa"])}
               for n, e in sorted(rungs.items())]
    return {"contract": GRAPHS_CONTRACT, "graphs": sum(r["graphs"] for r in by_rung),
            "rungs": by_rung,
            "reading": ("A graph is one finished run: one law from one start on one seed, whose final graph the probes measure. "
                        "by_branch says where the graph's law went from the size (in_progress: it has not finished the size yet). The "
                        "medians are over the graphs, d_s_readable_share over the measured ones. median_curvature is the median of the graphs' mean Ollivier "
                        "curvature per edge, over the curvature_read graphs that carry it.")}
