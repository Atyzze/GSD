from __future__ import annotations

from datetime import datetime, timedelta, timezone

CONTRACT = "gsd-fleet-order-2"
PRESS, PUSH, CLASS, BLIND = "a press of the operator's", "the push", "class work", "the blind draw"
ORDER = (PRESS, PUSH, CLASS, BLIND)
SAID = ("the fleet's order, first to last: a seed the operator presses for, and the seeds of a law the operator "
        "pushed while it is first on the push list (the first free worker takes it, and when none is free the newest "
        "other run gives its slot up within seconds, its seed saved); the push's first law; "
        "class work (the dex read again, the zones searched, the law in focus and its seeds, a hand-fed law); the "
        "blind draw on every worker the rest leaves free, giving its newest runs back when class work waits. No run "
        "waits on an idle worker (998)")
GAVE = {"preempted_fleet_mode": "gave its slot to a press or to the work ahead of it",
        "preempted_lane_yield": "gave its lane to a law bought on its own reading",
        "preempted_worker_cap": "gave its slot to the worker cap",
        "preempted_memory_floor": "gave its slot to the memory floor"}
STOPPED = {"preempted_fleet_paused": "the fleet paused", "preempted_fleet_shutdown": "the fleet stopped",
           "preempted_campaign_paused": "its campaign paused", "supervisor_interrupted": "the folder stopped"}
UTC = "%Y-%m-%dT%H:%M:%SZ"


def _at(text) -> datetime | None:
    if not text:
        return None
    return datetime.strptime(str(text)[:19] + "Z", UTC).replace(tzinfo=timezone.utc)


def parts_of(campaigns) -> dict[str, str]:
    out = {}
    for campaign in campaigns or []:
        design = campaign.get("study_design") or ((campaign.get("spec") or {}).get("study_design")) or {}
        part = (design.get("focus") or {}).get("part")
        out[str(campaign.get("campaign_id"))] = (BLIND if design.get("kind") == "blind" else PUSH if part == "P"
                                                 else CLASS)
    return out


def part_of(row: dict, parts: dict[str, str]) -> str:
    from graph_scale_dynamics.scheduling.pressed import MARK
    if MARK in str(row.get("requested_by") or ""):
        return PRESS
    return parts.get(str(row.get("campaign_id")), CLASS)


def intervals(rows) -> tuple[list[tuple], list[tuple]]:
    queued, running = [], []
    by_job: dict[str, list[dict]] = {}
    for row in rows or []:
        by_job.setdefault(str(row["job_id"]), []).append(row)
    for job, found in by_job.items():
        attempts = sorted((row for row in found if row.get("number") is not None), key=lambda row: int(row["number"]))
        since = _at(found[0].get("created_utc"))
        for row in attempts:
            began, ended = _at(row.get("started_utc")), _at(row.get("finished_utc"))
            if since is not None and began is not None and began > since:
                queued.append((since, began, job))
            if began is not None:
                running.append((began, ended, job))
            since = ended
        last = attempts[-1] if attempts else None
        if str(found[0].get("status")) == "queued" and since is not None and (last is None or last.get("finished_utc")):
            queued.append((since, None, job))
    return queued, running


def idle_spans(rows, start: datetime, end: datetime) -> list[tuple[datetime, datetime]]:
    queued, running = intervals(rows)
    events = []
    for kind, spans in enumerate((queued, running)):
        for span in spans:
            began, ended = max(span[0], start), min(span[1] or end, end)
            if began < ended:
                events += [(began, kind, 1), (ended, kind, -1)]
    events.sort(key=lambda event: event[0])
    counts, out, at, i = [0, 0], [], start, 0
    while i < len(events):
        then = events[i][0]
        if then > at and counts[0] > 0 and counts[1] == 0:
            if out and out[-1][1] == at:
                out[-1] = (out[-1][0], then)
            else:
                out.append((at, then))
        while i < len(events) and events[i][0] == then:
            counts[events[i][1]] += events[i][2]
            i += 1
        at = then
    return out


def quiet_stretches(ends, *, minutes: float = 5.0) -> dict:
    every = [_at(end) for end in ends if end]
    times = sorted(set(every))
    if len(times) < 2:
        return {"ends": len(every), "longest": None, "stretches": 0, "minutes": minutes}
    gaps = [(b - a, a, b) for a, b in zip(times, times[1:], strict=False)]
    longest = max(gaps)
    return {"ends": len(every), "first": times[0].strftime(UTC), "last": times[-1].strftime(UTC),
            "longest": {"from": longest[1].strftime(UTC), "to": longest[2].strftime(UTC),
                        "minutes": round(longest[0].total_seconds() / 60, 1)},
            "stretches": sum(1 for gap, _a, _b in gaps if gap.total_seconds() >= minutes * 60), "minutes": minutes}


def idle_minutes(rows, start: datetime, end: datetime) -> list[str]:
    spans, out, t = idle_spans(rows, start, end), [], start
    while t + timedelta(minutes=1) <= end:
        if any(a <= t and t + timedelta(minutes=1) <= b for a, b in spans):
            out.append(t.strftime(UTC))
        t += timedelta(minutes=1)
    return out


def reading(rows, parts: dict[str, str], *, until: str | None = None, hours: float = 1.0) -> dict:
    rows = list(rows or [])
    times = [_at(row.get(key)) for row in rows for key in ("finished_utc", "started_utc", "created_utc")]
    end = _at(until) or max((t for t in times if t is not None), default=None)
    if end is None:
        return {"contract": CONTRACT, "said": SAID, "order": list(ORDER), "hours": hours, "runs": 0}
    start = end - timedelta(hours=float(hours))
    seconds = {part: 0.0 for part in ORDER}
    gave: dict[str, dict] = {}
    stopped: dict[str, dict] = {}
    for row in rows:
        began, ended = _at(row.get("started_utc")), _at(row.get("finished_utc")) or end
        if began is None or ended <= start or began >= end:
            continue
        seconds[part_of(row, parts)] += (min(ended, end) - max(began, start)).total_seconds()
        kind = str(row.get("error_class") or "")
        held = gave if kind in GAVE else stopped if kind in STOPPED else None
        if held is not None and start <= ended <= end:
            entry = held.setdefault(kind, {"runs": 0, "seconds": 0.0, "of": {part: 0 for part in ORDER},
                                           "said": (GAVE | STOPPED)[kind]})
            entry["runs"] += 1
            entry["seconds"] += float(row.get("wall_seconds") or 0.0)
            entry["of"][part_of(row, parts)] += 1
    total = sum(seconds.values())
    lost = sum(entry["seconds"] for entry in gave.values())
    idle = idle_minutes(rows, start, end)
    gaps = idle_spans(rows, start, end)
    return {"contract": CONTRACT, "said": SAID, "order": list(ORDER), "from": start.strftime(UTC),
            "to": end.strftime(UTC), "hours": float(hours), "core_seconds": {k: round(v, 1) for k, v in seconds.items()},
            "share": {k: (round(v / total, 4) if total else None) for k, v in seconds.items()},
            "gave": {k: dict(v, seconds=round(v["seconds"], 1)) for k, v in sorted(gave.items())},
            "stopped": {k: dict(v, seconds=round(v["seconds"], 1)) for k, v in sorted(stopped.items())},
            "lost_at_most_seconds": round(lost, 1), "lost_at_most_share": round(lost / total, 4) if total else None,
            "idle_minutes": idle, "idle_seconds": round(sum((b - a).total_seconds() for a, b in gaps), 1),
            "idle_said": ("a minute is idle when, the whole minute, a run was queued and none ran; the seconds with a "
                          "run queued and none running count every gap, the second a worker takes to lease its next "
                          "run among them"),
            "lost_said": ("a run that gives its slot up saves its seed first, and its next attempt goes on from that "
                          "state: the work lost is the part of its wall time not yet saved, at most the whole of it, "
                          "counted here at most")}


def by_hour(rows, parts: dict[str, str]) -> list[dict]:
    rows = list(rows or [])
    hours = sorted({str(row["started_utc"])[:13] for row in rows if row.get("started_utc")})
    out = []
    for hour in hours:
        end = _at(hour + ":00:00Z") + timedelta(hours=1)
        found = reading(rows, parts, until=end.strftime(UTC), hours=1.0)
        out.append({"hour": hour, "core_seconds": found["core_seconds"],
                    "lost_at_most_seconds": found["lost_at_most_seconds"],
                    "gave": {k: v["runs"] for k, v in found["gave"].items()}, "idle_minutes": len(found["idle_minutes"])})
    return out


__all__ = ["BLIND", "CLASS", "CONTRACT", "GAVE", "ORDER", "PRESS", "PUSH", "SAID", "STOPPED", "by_hour",
           "idle_minutes", "idle_spans", "intervals", "part_of", "parts_of", "quiet_stretches", "reading"]
