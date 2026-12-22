from __future__ import annotations

import math

from graph_scale_dynamics.domain.cadence import ticks

ROUNDS = 2.0
LOOK_SECONDS = ticks(0.25)
MOST_STALE_AFTER_SECONDS = ticks(15)
REFRESH_SLOT_WAIT_SECONDS = ticks(4)
REST_SHARE = 4.0
MOST_REST_SECONDS = ticks(4)
CONTRACT = "gsd-dashboard-freshness-1"


def build_seconds(payload: dict | None) -> float | None:
    found = (payload or {}).get("dashboard_response") or {}
    try:
        value = (float(found.get("build_ms")) - float(found.get("read_once_ms") or 0.0)) / 1000.0
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) and value > 0 else None


def rest_seconds(ttl: float, builds: list[float | None]) -> float:
    return max(float(ttl), min(MOST_REST_SECONDS, REST_SHARE * sum(float(b) for b in builds if b)))


def one_round_seconds(ttl: float, builds: list[float | None], slots: int) -> float:
    waves = math.ceil(max(1, len(builds)) / max(1, int(slots)))
    slowest = max([float(b) for b in builds if b] or [0.0])
    return max(LOOK_SECONDS, float(ttl)) + LOOK_SECONDS + waves * slowest


def stale_after_seconds(ttl: float, builds: list[float | None], slots: int) -> float:
    least = max(ticks(3), 3.0 * float(ttl))
    return max(least, min(MOST_STALE_AFTER_SECONDS, ROUNDS * one_round_seconds(ttl, builds, slots)))


def answer(ttl: float, builds: list[float | None], slots: int) -> dict:
    return {"stale_after_ms": round(stale_after_seconds(ttl, builds, slots) * 1000.0),
            "freshness": reading(ttl, builds, slots)}


def reading(ttl: float, builds: list[float | None], slots: int) -> dict:
    return {"contract": CONTRACT, "ttl_seconds": float(ttl), "snapshots": len(builds), "slots": int(slots),
            "slowest_build_seconds": round(max([float(b) for b in builds if b] or [0.0]), 3),
            "one_round_seconds": round(one_round_seconds(ttl, builds, slots), 3),
            "stale_after_seconds": round(stale_after_seconds(ttl, builds, slots), 3)}
