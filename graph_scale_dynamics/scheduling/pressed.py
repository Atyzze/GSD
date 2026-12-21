from __future__ import annotations

from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-pressed-3"
BY = "more seeds, on the operator's press"
MARK = "on the operator's press"
MAY_PAUSE = "may pause the push"
YIELD_REASON = "gave its slot to a seed the operator pressed for"
WAIT_SECONDS = 3.0
SAID = ("a seed the operator presses for runs before any other: the first free worker takes it whatever mode the fleet "
        "is in, it never gives its slot back to the mode, and when no worker is free the newest run of the scouts or "
        "the zone search gives its slot up within seconds, its seed saved; a run of the law first on the push list "
        "gives its slot up only when the operator said it may. A law the operator pushed is pressed the same way while "
        "it is first on the push list: its queued seeds, as many as fit at once, a twin queued in another campaign "
        "among them, take a slot within seconds, the newest run of any other work giving its slot up, its seed saved, "
        "the dex's work and the zone's included; a seed the memory hold waits for asks no more room, since a slot "
        "would not run it; one law the operator pushed leads at a time. A run of the zone in hand comes next the same "
        "way: "
        "the blind ladder runs on every worker the zone leaves free, and gives its newest runs back, seeds saved, when "
        "a zone's run waits and no worker is free; a run its zone set behind, of a law it left, is no zone's run: it "
        "waits after the blind draw and takes no slot from it. A reading of a class's central law keeps its slot "
        "against the mode: its replay and what is read on its end state are one unit of work, nothing of it saved "
        "when it stops, so it gives its slot only to a seed the operator pressed for, and then after every other run")
PRESSED_SQL = f"requested_by LIKE '%{MARK.replace(chr(39), chr(39) * 2)}%'"
NOT_PRESSED_SQL = f"COALESCE(requested_by,'') NOT LIKE '%{MARK.replace(chr(39), chr(39) * 2)}%'"


def is_pressed(job: dict | None) -> bool:
    return MARK in str((job or {}).get("requested_by") or "")


def waiting(repo, *, older_than: float = 0.0, campaigns: tuple[str, ...] | None = None) -> list[dict]:
    from datetime import datetime, timedelta, timezone
    from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES, runnable_candidate_sql
    from graph_scale_dynamics.scheduling.work_groups import BEHIND
    since = (datetime.now(timezone.utc) - timedelta(seconds=float(older_than))).strftime("%Y-%m-%dT%H:%M:%SZ")
    which = PRESSED_SQL.replace("requested_by", "j.requested_by") if campaigns is None else (
        f"{NOT_PRESSED_SQL.replace('requested_by', 'j.requested_by')} AND j.priority<{int(BEHIND)} "
        f"AND j.campaign_id IN ({','.join('?' for _ in campaigns) or 'NULL'})")
    found = repo.conn.execute(
        "SELECT j.job_id, j.campaign_id, j.candidate_id, j.n, j.seed, j.requested_by, j.created_utc FROM jobs j "
        "JOIN campaigns c ON c.campaign_id=j.campaign_id JOIN campaign_candidates cc ON "
        "cc.campaign_id=j.campaign_id AND cc.candidate_id=j.candidate_id WHERE j.kind='simulate' AND j.status='queued' "
        f"AND c.status='active' AND c.workers_target IS DISTINCT FROM 0 AND {runnable_candidate_sql('cc.state')} "
        f"AND {which} AND (j.next_attempt_utc IS NULL OR j.next_attempt_utc<=?) AND j.created_utc<=? "
        "ORDER BY j.created_utc DESC, j.n, j.seed, j.job_id",
        (*TERMINAL_STATES, *(campaigns or ()), utc_now(), since))
    fetch = getattr(found, "fetchall", None)
    return [dict(row) for row in fetch()] if callable(fetch) else []


def pushed_waiting(repo, *, older_than: float = 0.0) -> list[dict]:
    from datetime import datetime, timedelta, timezone
    from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES, runnable_candidate_sql
    from graph_scale_dynamics.operations import modes
    order = modes.pushing(repo)
    lead = (order or {}).get("pressed")
    conn = getattr(repo, "conn", None)
    if not lead or conn is None or str(lead.get("law")) != str(order["laws"][0]):
        return []
    campaign, law = str(order["campaign"]), str(order["laws"][0])
    from graph_scale_dynamics.scheduling import memory_hold
    hold = memory_hold.active(conn)
    since = (datetime.now(timezone.utc) - timedelta(seconds=float(older_than))).strftime("%Y-%m-%dT%H:%M:%SZ")
    twins = [str(job) for job in lead.get("twins") or []]
    found = conn.execute(
        "SELECT j.job_id, j.campaign_id, j.candidate_id, j.n, j.seed, j.requested_by, j.created_utc, j.status FROM jobs j "
        "JOIN campaigns c ON c.campaign_id=j.campaign_id JOIN campaign_candidates cc ON "
        "cc.campaign_id=j.campaign_id AND cc.candidate_id=j.candidate_id WHERE j.kind='simulate' "
        "AND j.status IN ('queued','leased') AND j.candidate_id=? "
        f"AND (j.campaign_id=? OR j.job_id IN ({','.join('?' for _ in twins) or 'NULL'})) AND c.status='active' "
        f"AND c.workers_target IS DISTINCT FROM 0 AND {runnable_candidate_sql('cc.state')} "
        f"AND {NOT_PRESSED_SQL.replace('requested_by', 'j.requested_by')} "
        "AND (j.status='leased' OR ((j.next_attempt_utc IS NULL OR j.next_attempt_utc<=?) AND j.created_utc<=?)) "
        "ORDER BY j.n, j.created_utc, j.seed, j.job_id",
        (law, campaign, *twins, *TERMINAL_STATES, utc_now(), since))
    fetch = getattr(found, "fetchall", None)
    rows = [dict(row) for row in fetch()] if callable(fetch) else []
    if hold and any(str(row["job_id"]) == str(hold.get("job_id")) for row in rows):
        return []
    running = sum(1 for row in rows if row["status"] == "leased")
    room = max(0, int(lead.get("at_once") or 1) - running)
    return [row for row in rows if row["status"] == "queued"][:room]


def claim(repo, owner: str, take, admitted) -> dict | None:
    for row in waiting(repo):
        job = take(str(row["job_id"]))
        if job is not None:
            return job if admitted(job) else None
    return None


def beside(repo, campaigns: tuple[str, ...] | None) -> dict:
    if campaigns is None or getattr(repo, "conn", None) is None:
        return {"queued": 0, "leased": 0}
    offered = {str(campaign) for campaign in campaigns}
    return {"queued": sum(1 for row in waiting(repo) if str(row["campaign_id"]) not in offered),
            "leased": sum(1 for row in running(repo) if is_pressed(row) and str(row["campaign_id"]) not in offered)}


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


def one_unit(job: dict | None) -> bool:
    from graph_scale_dynamics.operations.central_work import BY as CENTRAL_READINGS
    return str((job or {}).get("requested_by") or "") == CENTRAL_READINGS


def makes_room(repo, *, may_pause_the_push: bool = False) -> list[dict]:
    from graph_scale_dynamics.domain.model import MODE_YIELD_REASON
    from graph_scale_dynamics.operations import modes
    mode = modes.here(repo)
    first = modes.first_campaigns(mode)
    asked = waiting(repo, older_than=WAIT_SECONDS)
    asked += pushed_waiting(repo, older_than=WAIT_SECONDS)
    owed = waiting(repo, older_than=WAIT_SECONDS, campaigns=first) if first else []
    if not asked and not owed:
        return []
    now = running(repo)
    free = free_workers(repo, len(now))
    campaign, law = first_pushed(repo)
    pause_push = may_pause_the_push or any(MAY_PAUSE in str(row.get("requested_by") or "") for row in asked)

    def pushed(row: dict) -> bool:
        return campaign is not None and str(row["campaign_id"]) == campaign and str(row["candidate_id"]) == law

    youngest = sorted((row for row in now if not is_pressed(row) and (pause_push or not pushed(row))),
                      key=lambda row: str(row.get("started") or ""), reverse=True)
    last = sorted(youngest, key=lambda row: 2 if pushed(row) else 1 if one_unit(row) else 0)
    gives = [dict(row, reason=YIELD_REASON) for row in last[:max(0, len(asked) - free)]]
    given = {str(row["job_id"]) for row in gives}
    ahead = set(first) | {str(campaign)}
    after = [row for row in youngest if str(row["job_id"]) not in given and str(row["campaign_id"]) not in ahead
             and not one_unit(row)]
    need = len(owed) - max(0, free - len(asked))
    return gives + [dict(row, reason=MODE_YIELD_REASON) for row in after[:max(0, need)]]


def room_reason(repo, job: dict) -> str | None:
    if (str(job.get("kind") or "simulate") != "simulate" or is_pressed(job) or not job.get("job_id")
            or getattr(repo, "conn", None) is None):
        return None
    return next((row["reason"] for row in makes_room(repo) if str(row["job_id"]) == str(job["job_id"])), None)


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


__all__ = ["BY", "CONTRACT", "MARK", "MAY_PAUSE", "SAID", "WAIT_SECONDS", "YIELD_REASON", "beside", "blocked_by_the_push", "claim",
           "first_pushed", "free_workers", "is_pressed", "makes_room", "one_unit", "pushed_waiting", "room_reason",
           "running",
           "waiting"]
