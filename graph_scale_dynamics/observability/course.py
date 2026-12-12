from __future__ import annotations

import time

import numpy as np

from graph_scale_dynamics.domain import chain_list as CL

CONTRACT = "gsd-course-1"
CENSUS_UP_TO = 65_536
DIAMETER_UP_TO = 16_384
IN_THE_BUNDLE_FROM = 4_096
STARTS = (CL.FROM_EMPTY, CL.GIVEN)
READ = ("edges", "max_degree", "components", "giant", "cycle_rank", "diameter_lower", "diameter_upper",
        "assortativity")


def _round(value, digits: int = 6):
    return None if value is None else float(f"{float(value):.{digits}g}")


def metrics_of(n: int, edges) -> dict:
    n = int(n)
    if n > CENSUS_UP_TO or n == 0:
        return {"edges": int(len(edges))}
    pairs = np.asarray(edges if isinstance(edges, np.ndarray) else list(edges), dtype=np.int64).reshape(-1, 2)
    degrees = np.bincount(pairs.reshape(-1), minlength=n) if len(pairs) else np.zeros(n, dtype=np.int64)
    out = {"edges": int(len(pairs)), "max_degree": int(degrees.max())}
    from scipy.sparse import csgraph

    from graph_scale_dynamics.measurements import structure_census as SC
    adj = SC._adjacency(n, pairs)
    degree = np.asarray(adj.sum(axis=1), dtype=np.int64).ravel()
    count, labels = csgraph.connected_components(adj, directed=False)
    members = np.flatnonzero(labels == int(np.argmax(np.bincount(labels, minlength=count))))
    sub = adj[members][:, members].tocsr()
    sub_edges = int(sub.nnz) // 2
    out.update(components=int(count), giant=_round(len(members) / n),
               cycle_rank=int(max(0, sub_edges - len(members) + 1)), assortativity=_round(SC._assortativity(adj, degree)))
    if n <= DIAMETER_UP_TO:
        diameter = SC._eccentricity_sweep(sub)
        out.update(diameter_lower=diameter.get("lower_bound"), diameter_upper=diameter.get("upper_bound"))
    return out


def point(checkpoint: dict | None, n: int, *, units=None) -> dict | None:
    if not isinstance(checkpoint, dict):
        return None
    began = time.monotonic()
    chains = {str(block.get("start")): metrics_of(n, block.get("edge_list") or [])
              for block in checkpoint.get("chains") or [] if block.get("start") in STARTS}
    if not chains:
        return None
    return {"sweeps": checkpoint.get("cumulative_sweeps"), "moves": checkpoint.get("cumulative_moves"),
            "units": units, "chains": chains, "seconds": round(time.monotonic() - began, 4)}


def at_the_chunk(state: dict, n: int) -> dict | None:
    if state.get("in_chunk"):
        return None
    history = state.get("history") or []
    return point(state.get("checkpoint"), n, units=(history[-1] or {}).get("work_units") if history else None)


def at_the_end(envelope: dict) -> dict | None:
    if envelope.get("n") is None:
        return None
    history = envelope.get("sampling_checkpoints") or []
    units = (history[-1] or {}).get("work_units") if history and isinstance(history[-1], dict) else None
    return point(envelope.get("sampling_checkpoint"), int(envelope["n"]), units=units)


def course_of(points: list[dict], end: dict | None) -> dict:
    kept = [p for p in points if isinstance(p, dict)]
    if end is not None and not (kept and kept[-1].get("sweeps") == end.get("sweeps")):
        kept.append(end)
    return {"contract": CONTRACT, "points": kept, "seconds": round(sum(float(p.get("seconds") or 0) for p in kept), 4)}


def of_chain(compact: dict, chain: str | None) -> list | None:
    course = compact.get("course") if isinstance(compact.get("course"), dict) else None
    if course is None or chain is None or int(compact.get("n") or 0) < IN_THE_BUNDLE_FROM:
        return None
    out = [dict({"sweeps": p.get("sweeps"), "units": p.get("units")}, **(p.get("chains") or {}).get(str(chain), {}))
           for p in course.get("points") or [] if str(chain) in (p.get("chains") or {})]
    return out or None


__all__ = ["CENSUS_UP_TO", "CONTRACT", "DIAMETER_UP_TO", "IN_THE_BUNDLE_FROM", "READ", "STARTS", "at_the_chunk", "at_the_end", "course_of",
           "metrics_of", "of_chain", "point"]
