from __future__ import annotations

import calendar
import json
import time

from graph_scale_dynamics.domain.model import LANE_YIELD_REASON, MODE_YIELD_REASON

PARKED_UNTIL = "2999-12-31T00:00:00Z"
PARKED_FROM = "2999-01-01T00:00:00Z"


def parked_sql(alias: str = "j") -> str:
    return f"({alias}.status='queued' AND {alias}.next_attempt_utc IS NOT NULL AND {alias}.next_attempt_utc>='{PARKED_FROM}')"


def park_seconds(now: float | None = None) -> int:
    until = calendar.timegm(time.strptime(PARKED_UNTIL, "%Y-%m-%dT%H:%M:%SZ"))
    return max(1, int(until - (time.time() if now is None else float(now))))


HELD_FLAG = "held_runs"
HELD_REASON = "paused by the operator: it goes on from here when they say so"
ENDED_REASON = "ended by the operator"


def held_runs(repo) -> dict[str, str]:
    getter = getattr(repo, "get_flag", None)
    try:
        found = json.loads(getter(HELD_FLAG, "") or "null") if callable(getter) else None
    except (TypeError, ValueError):
        return {}
    runs = found.get("runs") if isinstance(found, dict) else None
    return {str(job): str(since) for job, since in runs.items()} if isinstance(runs, dict) else {}


def not_held(repo, column: str = "j.job_id") -> tuple[str, tuple[str, ...]]:
    held = tuple(sorted(held_runs(repo)))
    return (f"{column} NOT IN ({','.join('?' for _ in held)})", held) if held else ("TRUE", ())


def ended_by_hand(repo, campaign_id, law, n) -> bool:
    return repo.conn.execute("SELECT 1 FROM jobs WHERE campaign_id=? AND candidate_id=? AND n=? AND kind='simulate' AND status='cancelled' AND error=? LIMIT 1",
                             (str(campaign_id), str(law), int(n), ENDED_REASON)).fetchone() is not None


def by_hand_reason(repo, job: dict) -> str | None:
    if not job.get("job_id") or getattr(repo, "conn", None) is None:
        return None
    if str(job["job_id"]) in held_runs(repo):
        return HELD_REASON
    row = repo.conn.execute("SELECT 1 FROM jobs WHERE job_id=? AND status='cancelled'", (str(job["job_id"]),)).fetchone()
    return ENDED_REASON if row is not None else None


YIELDED_SQL = ("SELECT 1 FROM engine_decisions_latest WHERE campaign_id=? AND candidate_id=? AND action='hold' "
               "AND next_n=? AND facts_json LIKE '%\"yielded\"%' LIMIT 1")


def lane_yield_reason(repo, job: dict) -> str | None:
    if str(job.get("kind") or "simulate") != "simulate" or job.get("n") is None or not job.get("campaign_id"):
        return None
    row = repo.conn.execute(YIELDED_SQL, (str(job["campaign_id"]), str(job.get("candidate_id")),
                                          int(job["n"]))).fetchone()
    return LANE_YIELD_REASON if row is not None else None


MODE_YIELD_REST_SECONDS = 60


def mode_yield_reason(repo, job: dict) -> str | None:
    from graph_scale_dynamics.scheduling import longer_runs, pressed
    if str(job.get("kind") or "simulate") != "simulate" or job.get("n") is None:
        return None
    by_hand = by_hand_reason(repo, job)
    if by_hand is not None:
        return by_hand
    if pressed.is_pressed(job):
        return pressed.room_reason(repo, job)
    of_the_mode = None if pressed.file_of(repo, job) is not None else _mode_reason(repo, job)
    return of_the_mode or pressed.room_reason(repo, job) or longer_runs.makes_way(repo, job)


def _mode_reason(repo, job: dict) -> str | None:
    from graph_scale_dynamics.operations import law_edges, modes, to_the_end
    mode = modes.here(repo)
    if mode is None or (mode["mode"] != modes.PUSH and (to_the_end.is_carried(job) or law_edges.is_its(job))):
        return None
    if str(job.get("campaign_id")) not in {str(c) for c in mode["campaigns"]}:
        return MODE_YIELD_REASON
    if str(job.get("campaign_id")) != modes.push_campaign(mode):
        return None
    return None if modes.pushed_may_run(mode, str(job.get("candidate_id")), int(job["n"])) else MODE_YIELD_REASON


def release_defer_seconds(stop_reason: str | None) -> int | None:
    from graph_scale_dynamics.scheduling.pressed import YIELD_REASON
    if stop_reason in (MODE_YIELD_REASON, YIELD_REASON):
        return MODE_YIELD_REST_SECONDS
    return park_seconds() if stop_reason == LANE_YIELD_REASON else None
