from __future__ import annotations

import math

from graph_scale_dynamics.domain import chain_list as CL
from graph_scale_dynamics.domain.names import PROBES

CONTRACT = "gsd-along-1"
SIGMAS = 2.0


def points_of(checks) -> dict[str, list[dict]]:
    chains: dict[str, list[dict]] = {}
    for row in checks or []:
        if not isinstance(row, dict):
            continue
        for name, found in (row.get("probes") or {}).items():
            if isinstance(found, dict):
                chains.setdefault(str(name), []).append(
                    {"sweeps": row.get("cumulative_sweeps"), "multiplier": row.get("multiplier"),
                     **{probe: found.get(probe) for probe in PROBES}})
    return chains


def _final(metrics: dict, name: str) -> dict | None:
    if name == CL.FROM_EMPTY:
        found = {probe: metrics.get(probe) for probe in PROBES}
        keys = {"d_s": "d_s", "d_V": "d_V_window", "d_B": "d_B", "d_w": "d_w"}
        point = {}
        for probe, key in keys.items():
            block = found.get(probe) if isinstance(found.get(probe), dict) else {}
            value = block.get(key)
            point[probe] = [value if isinstance(value, (int, float)) else None, block.get("se"),
                            bool(block.get("valid")) and isinstance(value, (int, float))]
        return point
    stored = CL.GIVEN if name == "given" else name
    found = ((metrics.get("chain_probes") or {}).get(stored) or (metrics.get("chain_probes") or {}).get(name))
    if not isinstance(found, dict):
        return None
    return {probe: [(found.get(probe) or {}).get("value"), (found.get(probe) or {}).get("se"),
                    bool((found.get(probe) or {}).get("valid"))] for probe in PROBES}


def agree(a, b, sigmas: float = SIGMAS) -> bool | None:
    if not isinstance(a, list) or not isinstance(b, list) or len(a) < 3 or len(b) < 3:
        return None
    if not (a[2] and b[2]) or a[0] is None or b[0] is None:
        return None
    se = math.hypot(float(a[1] or 0.0), float(b[1] or 0.0))
    return abs(float(a[0]) - float(b[0])) <= sigmas * se if se > 0 else float(a[0]) == float(b[0])


def plateaus(points: list[dict]) -> list[dict]:
    out, start = [], None

    def close(end: int) -> None:
        out.append({"from_sweeps": points[start]["sweeps"], "to_sweeps": points[end]["sweeps"],
                    "checks": end - start + 1})
    for i in range(1, len(points)):
        verdicts = [agree(points[i - 1].get(probe), points[i].get(probe)) for probe in PROBES]
        held = any(v is True for v in verdicts) and not any(v is False for v in verdicts)
        if held and start is None:
            start = i - 1
        elif not held and start is not None:
            close(i - 1)
            start = None
    if start is not None:
        close(len(points) - 1)
    return out


def along_of(metrics: dict | None) -> dict | None:
    metrics = metrics or {}
    health = metrics.get("health") or {}
    chains = points_of(health.get("sampling_checkpoints"))
    if not chains:
        return None
    last = (health.get("sampling_checkpoints") or [{}])[-1] or {}
    out = {}
    for name, points in chains.items():
        final = _final(metrics, name)
        if final is not None:
            points = points + [{"sweeps": last.get("cumulative_sweeps"), "multiplier": last.get("multiplier"),
                                "final": True, **final}]
        out[name] = {"points": points, "plateaus": plateaus(points)}
    return {"contract": CONTRACT, "sigmas": SIGMAS, "chains": out}


__all__ = ["CONTRACT", "PROBES", "agree", "along_of", "plateaus", "points_of"]
