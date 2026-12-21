from __future__ import annotations

import math

import numpy as np

from graph_scale_dynamics.domain import chain_list as CL

CONTRACT = "meeting-reading-3"
OBSERVABLES = ("energy_per_node", "mean_degree")
READINGS = ("disagreeing_while_moving", "frozen", "converging", "agreeing", "not_enough_points")
MIN_POINTS = 8
FROZEN_ACTIVITY = 0.05
CONVERGING_FACTOR = 0.5
AGREE_SIGMAS = 2.0
WIRING_RELATIVE_FLOOR = 0.1
WIRING_FLOOR = 0.01


def _number(raw) -> float | None:
    return float(raw) if isinstance(raw, (int, float)) and not isinstance(raw, bool) and math.isfinite(float(raw)) else None


def _value(point: dict, observable: str, n: int) -> float | None:
    if observable == "energy_per_node":
        energy = _number(point.get("energy"))
        return None if energy is None else energy / n
    return _number(point.get(observable))


def _accepted(point: dict) -> float | None:
    parts = [found for key in ("accepted_add", "accepted_delete", "accepted_swap")
             if (found := _number(point.get(key))) is not None]
    return sum(parts) if parts else None


def _activity(late: list, n: int) -> float | None:
    first, last = _accepted(late[0]), _accepted(late[-1])
    if first is not None and last is not None and last >= first:
        return (last - first) / n
    changed = any(late[i].get("edges") != late[i + 1].get("edges")
                  or late[i].get("energy") != late[i + 1].get("energy") for i in range(len(late) - 1))
    return None if changed else 0.0


def _halves(values: list[float], least: int) -> list[dict] | None:
    half = len(values) // 2
    parts = (values[:half], values[half:])
    return None if any(len(part) < least for part in parts) else [
        {"mean": float(np.mean(part)), "variance": float(np.var(part))} for part in parts]


def side_of_run(envelope: dict, census: dict | None = None) -> dict:
    n, start = max(1, int(envelope.get("n") or 1)), CL.lead(envelope)
    rows = CL.trajectory(envelope, start)
    late = rows[len(rows) // 2:]
    side: dict = {"contract": CONTRACT, "start": start, "points": len(rows)}
    if len(late) < 2 * MIN_POINTS:
        return side
    activity = _activity(late, n)
    observables = {key: _halves([v for point in late if (v := _value(point, key, n)) is not None], MIN_POINTS)
                   for key in OBSERVABLES}
    wired = [v / n for point in late if (v := _number(point.get("triangles"))) is not None]
    counted = _number((((CL.of_chain(census, start) or {}).get("cliques")) or {}).get("triangles"))
    return side | {"activity_per_node": None if activity is None else round(activity, 4),
                   "moving": activity is None or activity > FROZEN_ACTIVITY,
                   "observables": {key: value for key, value in observables.items() if value is not None},
                   "triangles_per_node": {"counted": None if counted is None else counted / n,
                                          "last": wired[-1] if wired else None, "halves": _halves(wired, 1)}}


def _gaps(sides: dict, observable: str) -> dict | None:
    parts = {chain: (side.get("observables") or {}).get(observable) for chain, side in sides.items()}
    if any(part is None for part in parts.values()):
        return None
    early, late = (parts["empty"][half]["mean"] - parts["given"][half]["mean"] for half in (0, 1))
    noise = math.sqrt(sum(part[1]["variance"] for part in parts.values()))
    scale = max(1e-12, *(abs(part[1]["mean"]) for part in parts.values()))
    return {"early_gap": round(early, 6), "late_gap": round(late, 6), "late_noise": round(noise, 6),
            "agree": abs(late) <= max(AGREE_SIGMAS * noise, 1e-9 * scale),
            "closing": abs(late) <= CONVERGING_FACTOR * abs(early)}


def _wiring(sides: dict) -> dict | None:
    held = {chain: side.get("triangles_per_node") or {} for chain, side in sides.items()}
    source = next((name for name in ("counted", "last") if all(each.get(name) is not None for each in held.values())), None)
    if source is None:
        return None
    values = {chain: each[source] for chain, each in held.items()}
    halves = {chain: each.get("halves") for chain, each in held.items()}
    late = values["empty"] - values["given"]
    noise = math.sqrt(sum(each[1]["variance"] for each in halves.values() if each))
    early = (halves["empty"][0]["mean"] - halves["given"][0]["mean"]) if all(halves.values()) else None
    floor = max(WIRING_FLOOR, WIRING_RELATIVE_FLOOR * max(abs(value) for value in values.values()))
    return {"early_gap": None if early is None else round(early, 6), "late_gap": round(late, 6),
            "late_noise": round(noise, 6), "agree": abs(late) <= max(AGREE_SIGMAS * noise, floor),
            "closing": early is not None and abs(late) <= CONVERGING_FACTOR * abs(early),
            "source": "census" if source == "counted" else "trajectory",
            **{chain: round(value, 6) for chain, value in values.items()}}


def between(from_empty: dict | None, other: dict | None) -> dict:
    sides = {"empty": from_empty or {}, "given": other or {}}
    out: dict = {"contract": CONTRACT, "points": {chain: int(side.get("points") or 0) for chain, side in sides.items()}}
    if any("moving" not in side for side in sides.values()):
        return out | {"reading": "not_enough_points",
                      "why": f"fewer than {2 * MIN_POINTS} recorded points in the late half of a start's run"}
    moving = {chain: bool(side["moving"]) for chain, side in sides.items()}
    observables = {key: found for key in OBSERVABLES if (found := _gaps(sides, key)) is not None}
    wiring = _wiring(sides)
    if wiring is not None:
        observables["triangles_per_node"] = wiring
    out |= {"activity_per_node": {chain: side.get("activity_per_node") for chain, side in sides.items()},
            "moving": moving, "observables": observables}
    if not observables:
        return out | {"reading": "not_enough_points", "why": "no observable recorded in both runs"}
    disagreeing = [found for found in observables.values() if not found["agree"]]
    if not disagreeing:
        return out | {"reading": "agreeing"}
    if not all(moving.values()):
        return out | {"reading": "frozen", "frozen": sorted(chain for chain, moves in moving.items() if not moves)}
    if all(found["closing"] for found in disagreeing):
        return out | {"reading": "converging"}
    return out | {"reading": "disagreeing_while_moving"}


def of_starts(sides: dict[str, dict]) -> dict:
    others = {name: between(sides[CL.FROM_EMPTY], side) for name, side in sides.items() if name != CL.FROM_EMPTY
              } if CL.FROM_EMPTY in sides else {}
    first = {"meeting_reading": others.pop(CL.GIVEN)} if CL.GIVEN in others else {}
    return first | ({"more_meeting_readings": others} if others else {})


def rung_meeting_reading(seed_metrics: list[dict], name: str | None = None) -> dict:
    counts = {reading: 0 for reading in READINGS}
    for metrics in seed_metrics:
        block = (metrics.get("meeting_reading") if name is None
                 else ((metrics.get("more_meeting_readings") or {}).get(name)))
        reading = ((block or {}).get("reading"))
        if reading in counts:
            counts[reading] += 1
    seen = sum(counts.values())
    if not seen:
        return {"contract": CONTRACT, "reading": None, "counts": counts, "seeds": 0}
    top = max(counts.values())
    reading = next(r for r in READINGS if counts[r] == top)
    return {"contract": CONTRACT, "reading": reading, "counts": counts, "seeds": seen}
