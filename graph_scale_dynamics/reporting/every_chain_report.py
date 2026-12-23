from __future__ import annotations

import math


VALUE_COLUMNS = ("n", "d_s", "d_V", "d_B", "d_w", "reach", "mean_degree", "giant_fraction", "triangles_per_node",
                 "squares_per_node", "kappa", "moved")
MEDIANS = ("moved",)


def _short4(value):
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(float(value)):
        return None
    return float(f"{float(value):.4g}")


def chain_values(chains: dict) -> dict:
    out: dict = {}
    for rung in sorted((chains or {}).get("rungs") or [], key=lambda r: int(r.get("n") or 0)):
        sides = {"empty": rung.get("empty"), "given": rung.get("given"), **dict(rung.get("more_given") or {})}
        for name, side in sides.items():
            if not isinstance(side, dict):
                continue
            row = [int(rung["n"])] + [_short4((side.get(key) or {}).get("median" if key in MEDIANS else "mean"))
                                      for key in VALUE_COLUMNS[1:]]
            out.setdefault(name, []).append(row)
    return out


def decided_law(own: dict | None) -> bool:
    from graph_scale_dynamics.decisions.engine import DONE, HOLD, PARKING_RULES, STOP
    own = own or {}
    if own.get("rule") == "failed":
        return False
    return own.get("action") in (STOP, DONE) or (own.get("action") == HOLD and own.get("rule") in PARKING_RULES)

