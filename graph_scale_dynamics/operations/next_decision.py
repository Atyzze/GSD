from __future__ import annotations

import math
import statistics

SURPRISES, SURE_FROM, SAVES_ENOUGH, PIECES, SECONDS_AT_LEAST = 4, 0.2, 8, 8, 10.0
STEEPEST, FLATTEST, LEVELS_OFF = 1.5, -0.3, 0.75
LEAST_OFF, STILL_OPEN, MORE_THAN_BEFORE, NOTHING_KNOWN = 0.05, 0.1, 1.5, 0.5
SAID = ("at a decision the time to the next one is reckoned from the stretches before it, since a sweep costs less as a run gets older and that levels off; the stretch under way is measured itself, over as many of its last sweeps as are still to come, and its own pace is all that counts "
        f"once a fifth of it is behind. How far off it may be is told from how far off the same reckoning was at the last {SURPRISES} decisions, and from how much the pace has swung since the last one")


def _between(a: float, b: float, steep: float) -> float:
    a = max(a, 1e-3 * b)
    return math.log(b / a) if abs(steep - 1.0) < 1e-9 else (b ** (1.0 - steep) - a ** (1.0 - steep)) / (1.0 - steep)


def _ends(rows: list[dict]) -> list[tuple[float, float]]:
    ends = [(0.0, 0.0)]
    for row in rows:
        if row["sweeps"] > ends[-1][0] and row["seconds"] > ends[-1][1]:
            ends.append((float(row["sweeps"]), float(row["seconds"])))
    return ends


def _steep(ends: list[tuple[float, float]]) -> float:
    last = ends[-4:]
    costs = [(b[0], (b[1] - a[1]) / (b[0] - a[0])) for a, b in zip(last, last[1:], strict=False)]
    turns = [-math.log(later[1] / before[1]) / math.log(later[0] / before[0]) for before, later in zip(costs, costs[1:], strict=False)]
    if not turns:
        return 0.0
    return LEVELS_OFF * min(STEEPEST, max(FLATTEST, sum(at * turn for at, turn in enumerate(turns, 1)) / sum(range(1, len(turns) + 1))))


def _reckoned(ends: list[tuple[float, float]], at: float, coming: float) -> float | None:
    if len(ends) < 2:
        return None
    steep, (a, before), (b, after) = _steep(ends), *ends[-2:]
    return (after - before) * _between(at, coming, steep) / _between(a, b, steep)


def _off(ends: list[tuple[float, float]]) -> float:
    found = sorted(abs(math.log((ends[at][1] - ends[at - 1][1]) / _reckoned(ends[:at], ends[at - 1][0], ends[at][0]))) for at in range(max(2, len(ends) - SURPRISES), len(ends)))
    return MORE_THAN_BEFORE * found[len(found) // 2] if found else NOTHING_KNOWN


def _points(past, since: float, before: float, at: float, spent: float) -> list[tuple[float, float]]:
    seen = dict(sorted((float(sweeps), float(seconds)) for sweeps, seconds in past if since < sweeps < at and before < seconds < spent))
    return [(since, before), *seen.items(), (at, spent)]


def _a_sweep(points: list[tuple[float, float]], coming: float) -> float:
    at, spent = points[-1]
    near = [point for point in points[:-1] if point[0] >= at - (coming - at)]
    from_, then = near[0] if len(near) >= SAVES_ENOUGH else points[max(0, len(points) - 1 - SAVES_ENOUGH)]
    return (spent - then) / (at - from_)


def _swung(points: list[tuple[float, float]]) -> float:
    pieces = min(PIECES, len(points) - 1)
    marks = [points[round(at * (len(points) - 1) / pieces)] for at in range(pieces + 1)]
    costs = [math.log((b[1] - a[1]) / (b[0] - a[0])) for a, b in zip(marks, marks[1:], strict=False) if b[1] > a[1]]
    return statistics.pstdev(costs) if len(costs) > 1 else 0.0


def told(rows: list[dict], at: float, spent: float, coming: float, past=()) -> dict | None:
    ends = _ends([row for row in rows if row["sweeps"] <= at and row["seconds"] <= spent])
    since, before = ends[-1]
    gone, share = max(0.0, spent - before), max(0.0, min(1.0, (at - since) / max(1.0, coming - since)))
    sure, before_it = min(1.0, share / SURE_FROM) if gone > 0 else 0.0, _reckoned(ends, at, coming) if coming > at else 0.0
    points = _points(past, since, before, at, spent) if sure else []
    measured = (coming - at) * _a_sweep(points, coming) if sure else None
    if measured is None and before_it is None:
        return None
    left = before_it if measured is None else measured if not before_it else math.exp(sure * math.log(max(1e-9, measured)) + (1.0 - sure) * math.log(before_it))
    off = LEAST_OFF + STILL_OPEN * (1.0 - share) + (1.0 - sure) * _off(ends) + (_swung(points) if sure else 0.0)
    return {"since": {"sweeps": round(since), "seconds": round(before, 1)}, "gone_seconds": round(gone, 1), "left_seconds": round(left, 1), "within_seconds": round(max(SECONDS_AT_LEAST, left * min(1.0, off)), 1), "pace": (coming - at) / left if left > 0 else None}


__all__ = ["SAID", "told"]
