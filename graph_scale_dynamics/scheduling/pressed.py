from __future__ import annotations

from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-pressed-1"
BY = "more seeds, on the operator's press"
MARK = "on the operator's press"
MAY_PAUSE = "may pause the push"
YIELD_REASON = "gave its slot to a seed the operator pressed for"
WAIT_SECONDS = 3.0
SAID = ("a seed the operator presses for runs before any other: the first free worker takes it whatever mode the fleet "
        "is in, it never gives its slot back to the mode, and when no worker is free the newest run of the scouts or "
        "the zone search gives its slot up within seconds, its seed saved; a run of the law first on the push list "
        "gives its slot up only when the operator said it may")
PRESSED_SQL = f"requested_by LIKE '%{MARK.replace(chr(39), chr(39) * 2)}%'"


def is_pressed(job: dict | None) -> bool:
    return MARK in str((job or {}).get("requested_by") or "")


def waiting(repo, *, older_than: float = 0.0) -> list[dict]:
    from datetime import datetime, timedelta, timezone
    since = (datetime.now(timezone.utc) - timedelta(seconds=float(older_than))).strftime("%Y-%m-%dT%H:%M:%SZ")
    found = repo.conn.execute(
        "SELECT job_id, campaign_id, candidate_id, n, seed, requested_by, created_utc FROM jobs WHERE kind='simulate' "
        f"AND status='queued' AND {PRESSED_SQL} AND (next_attempt_utc IS NULL OR next_attempt_utc<=?) "
        "AND created_utc<=? ORDER BY created_utc DESC, n, seed, job_id", (utc_now(), since))
    fetch = getattr(found, "fetchall", None)
    return [dict(row) for row in fetch()] if callable(fetch) else []


def claim(repo, owner: str, take, admitted) -> dict | None:
    for row in waiting(repo):
        job = take(str(row["job_id"]))
        if job is not None:
            return job if admitted(job) else None
    return None


def first_pushed(repo) -> tuple[str | None, str | None]:
    from graph_scale_dynamics.operations import modes
    order = modes.pushing(repo)
    if order is None or not order.get("laws"):
        return None, None
    return str(order["campaign"]), str(order["laws"][0])


def running(repo) -> list[dict]:
    return [dict(row) for row in repo.conn.execute(
        "SELECT j.job_id, j.campaign_id, j.candidate_id, j.n, j.requested_by, "
        "(SELECT MAX(a.started_utc) FROM attempts a WHERE a.job_id=j.job_id) AS started FROM jobs j "
        "WHERE j.kind='simulate' AND j.status='leased'").fetchall()]


def free_workers(repo, busy: int) -> int:
    from graph_scale_dynamics.operations import push_ladder
    return max(0, push_ladder.workers(repo) - int(busy))


def makes_room(repo, *, may_pause_the_push: bool = False) -> list[dict]:
    asked = waiting(repo, older_than=WAIT_SECONDS)
    if not asked:
        return []
    now = running(repo)
    need = len(asked) - free_workers(repo, len(now))
    if need <= 0:
        return []
    campaign, law = first_pushed(repo)
    pause_push = may_pause_the_push or any(MAY_PAUSE in str(row.get("requested_by") or "") for row in asked)

    def pushed(row: dict) -> bool:
        return campaign is not None and str(row["campaign_id"]) == campaign and str(row["candidate_id"]) == law

    youngest = sorted((row for row in now if not is_pressed(row) and (pause_push or not pushed(row))),
                      key=lambda row: str(row.get("started") or ""), reverse=True)
    return sorted(youngest, key=pushed)[:need]


def room_reason(repo, job: dict) -> str | None:
    if (str(job.get("kind") or "simulate") != "simulate" or is_pressed(job) or not job.get("job_id")
            or getattr(repo, "conn", None) is None):
        return None
    return YIELD_REASON if any(str(row["job_id"]) == str(job["job_id"]) for row in makes_room(repo)) else None


def blocked_by_the_push(repo) -> dict | None:
    now = running(repo)
    if free_workers(repo, len(now)):
        return None
    campaign, law = first_pushed(repo)
    if campaign is None:
        return None
    others = [row for row in now if not is_pressed(row)
              and not (str(row["campaign_id"]) == campaign and str(row["candidate_id"]) == law)]
    if others:
        return None
    return {"campaign": campaign, "law": law, "running": len(now)}


__all__ = ["BY", "CONTRACT", "MARK", "MAY_PAUSE", "SAID", "WAIT_SECONDS", "YIELD_REASON", "blocked_by_the_push", "claim",
           "first_pushed", "free_workers", "is_pressed", "makes_room", "room_reason", "running", "waiting"]
