from __future__ import annotations

TICK_SECONDS = 4.0
PAGE_SECONDS = 0.25
SAMPLE_SECONDS = 0.9 * PAGE_SECONDS


def ticks(count: float) -> float:
    return float(count) * TICK_SECONDS


def idle_backoff(previous: float, did_work: bool, *, floor: float, ceiling: float) -> float:
    if did_work:
        return float(floor)
    return min(float(ceiling), max(float(floor), float(previous) * 2.0))
