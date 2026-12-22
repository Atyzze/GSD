from __future__ import annotations

from graph_scale_dynamics.measurements import starts
from graph_scale_dynamics.research import frozen_paper as FP

CONTRACT = "gsd-lattice-locks-1"
AT_N = 4096
LEAST_MARGIN = 1e-6
ALONE = {"dynamics": {"move_mix": {"add": 0.35, "delete": 0.35, "swap": 0.3}, "zero_temperature": True}}


def lattices() -> tuple[str, ...]:
    return tuple(start.name for start in starts.run() if start.kind == starts.LATTICE)


def locked(spec: dict, n: int = AT_N) -> tuple[str, ...]:
    return tuple(name for name in lattices() if FP.untouched(spec, name, n))


def _term(op: str, k: int | None, coupling: float = 1.0) -> dict:
    return {"op": op, "params": {} if k is None else {"k": int(k)}, "coeff": {"c0": float(coupling), "scale": "one"}}


def rises(names, terms, n: int = AT_N) -> list[list[float]]:
    out: list[list[float]] = []
    for name in names:
        alone = [FP.changes(dict(ALONE, terms=[_term(op, k)]), name, n) for op, k in terms]
        refused = next((found for found in alone if isinstance(found, str)), None)
        if refused is not None:
            raise ValueError(f"the {name} start at N={int(n):,}: {FP.REASONS[refused]}")
        for kind in alone[0]:
            out += [[change for change, _size in row] for row in zip(*(found[kind] for found in alone), strict=True)]
    return out


def couplings_that_lock(names, terms, n: int = AT_N) -> list[float] | None:
    import numpy as np
    from scipy.optimize import linprog
    rows = np.array(rises(names, terms, n), dtype=float)
    largest = np.abs(rows).max(axis=1, keepdims=True)
    if not largest.all():
        return None
    rows = rows / largest
    scale = np.maximum(np.abs(rows).max(axis=0), LEAST_MARGIN)
    rows, count = rows / scale, len(terms)
    found = linprog(np.append(np.zeros(count), -1.0), A_ub=np.hstack([-rows, np.ones((len(rows), 1))]), b_ub=np.zeros(len(rows)),
                    bounds=[(-1.0, 1.0)] * count + [(None, 1.0)], method="highs")
    if not found.success or -found.fun <= LEAST_MARGIN:
        return None
    return [float(value) for value in found.x[:count] / scale]


__all__ = ["ALONE", "AT_N", "CONTRACT", "LEAST_MARGIN", "couplings_that_lock", "lattices", "locked", "rises"]
