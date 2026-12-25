from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone

from graph_scale_dynamics.domain.model import utc_now

BY = "more seeds, on the operator's press"
MARK = "on the operator's press"
MAY_PAUSE = "may pause the push"
YIELD_REASON = "gave its slot to work the operator started since"
TURN_REASON = "gave its place to another run of the same press after its turn: it goes on from here when its turn comes again"
TURN_SECONDS = float(os.environ.get("GSD_PRESS_TURN_SECONDS", "900"))
WAIT_SECONDS = 3.0
ONE_PRESS_SECONDS = 60.0
REFUSED_SECONDS = 600.0
PRESS, PUSH, FILE = "press", "push", "file"
RANK = {PRESS: 2, PUSH: 1, FILE: 0}
FILES_FLAG = "files_of_the_operator"
PUT_FIRST_FLAG = "seeds_put_first"
STAMP = "%Y-%m-%dT%H:%M:%SZ"
SAID = ("what the operator starts goes before all else, the newest first: a press on the Custom page, on a law's page or on a run's (\"put to the front\"), a law they push, a file they put into the import folder. With no worker "
        "free, what they did not start gives its slot first, the newest run of it first, and then the oldest of what they started; each saves where it stands and goes on from there later, and "
        f"none gives its slot to a run started before it. The runs of one press take turns: with more of them than workers, one that has had its place for {round(TURN_SECONDS / 60)} minutes gives it to one that "
        "has not had a turn, or whose last one is longest ago")
TURN_OVER_SQL = f"a.error='preempted: {TURN_REASON}' OR a.wall_seconds>={TURN_SECONDS}"
LAST_TURN_SQL = f"(SELECT MAX(a.finished_utc) FROM attempts a WHERE a.job_id=j.job_id AND ({TURN_OVER_SQL}))"
HAD_SQL = f"(SELECT COALESCE(SUM(b.wall_seconds),0) FROM attempts b WHERE b.job_id=j.job_id AND b.finished_utc>COALESCE({LAST_TURN_SQL},''))"
TURNED_SQL = f"CASE WHEN {HAD_SQL}>={TURN_SECONDS} THEN (SELECT MAX(c.finished_utc) FROM attempts c WHERE c.job_id=j.job_id) ELSE {LAST_TURN_SQL} END"
PRESSED_SQL = f"requested_by LIKE '%{MARK.replace(chr(39), chr(39) * 2)}%'"
NOT_PRESSED_SQL = f"COALESCE(requested_by,'') NOT LIKE '%{MARK.replace(chr(39), chr(39) * 2)}%'"


def is_pressed(job: dict | None) -> bool:
    return MARK in str((job or {}).get("requested_by") or "")


def _rows(repo, sql: str, params: tuple = ()) -> list[dict]:
    conn = getattr(repo, "conn", None)
    found = None if conn is None else conn.execute(sql, params)
    fetch = getattr(found, "fetchall", None)
    return [dict(row) for row in fetch()] if callable(fetch) else []


def _document(repo, flag: str) -> dict:
    getter = getattr(repo, "get_flag", None)
    try:
        found = json.loads(getter(flag, "") or "null") if callable(getter) else None
    except (TypeError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def _asker(row: dict) -> tuple[str, str]:
    return str(row.get("requested_by") or "").partition(";")[0], str(row["candidate_id"])


def _of_one_press(stamps) -> dict[str, str]:
    out: dict[str, str] = {}
    first = before = None
    for stamp in sorted(stamps):
        at = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        first = stamp if before is None or (at - before).total_seconds() > ONE_PRESS_SECONDS else first
        out[stamp], before = first, at
    return out


class PressTimes:
    def __init__(self, repo):
        from graph_scale_dynamics.operations import law_edges
        stamps: dict[tuple[str, str], set[str]] = {}
        for row in _rows(repo, "SELECT DISTINCT requested_by, candidate_id, created_utc FROM jobs WHERE kind='simulate' AND status IN ('queued','leased') "
                               f"AND {PRESSED_SQL}"):
            stamps.setdefault(_asker(row), set()).add(str(row["created_utc"]))
        self.pressed = {asker: _of_one_press(found) for asker, found in stamps.items()}
        self.put_first = put_first(repo)
        self.lead = lead_of(repo)
        self.files = files(repo)
        self.of_law = {(file["campaign"], law): file["asked"] for file in reversed(self.files) for law in file["laws"]}
        self.of_mother = {law_edges.named(law): file["asked"] for file in reversed(self.files) for law in file["laws"]}

    def of_the_push(self, row: dict) -> bool:
        return self.lead is not None and str(row["candidate_id"]) == self.lead["law"] and (
            str(row["campaign_id"]) == self.lead["campaign"] or str(row["job_id"]) in self.lead["twins"])

    def asked(self, row: dict) -> str | None:
        from graph_scale_dynamics.operations import law_edges
        if is_pressed(row):
            created = str(row["created_utc"])
            return self.put_first.get(str(row["job_id"])) or self.pressed.get(_asker(row), {}).get(created, created)
        if self.of_the_push(row):
            return self.lead["asked"]
        return self.of_law.get((str(row["campaign_id"]), str(row["candidate_id"]))) or self.of_mother.get(law_edges.mother_of(row))


def lead_of(repo) -> dict | None:
    from graph_scale_dynamics.operations import modes
    order = modes.pushing(repo)
    lead = (order or {}).get("pressed")
    if not lead or not order.get("laws") or str(lead.get("law")) != str(order["laws"][0]):
        return None
    return {"campaign": str(order["campaign"]), "law": str(order["laws"][0]), "asked": str(lead.get("since") or ""), "at_once": int(lead.get("at_once") or 1),
            "twins": [str(job) for job in lead.get("twins") or []]}


def files(repo) -> list[dict]:
    return [{"name": str(file["name"]), "asked": str(file["asked"]), "campaign": str(file["campaign"]), "laws": [str(law) for law in file["laws"]]}
            for file in _document(repo, FILES_FLAG).get("files") or []]


def note_files(repo, found: list[dict]) -> bool:
    held = json.dumps({"files": sorted(found, key=lambda file: (file["asked"], file["name"]), reverse=True)}, sort_keys=True) if found else ""
    if (repo.get_flag(FILES_FLAG, "") or "") == held:
        return False
    repo.set_flag(FILES_FLAG, held)
    return True


def put_first(repo) -> dict[str, str]:
    return _document(repo, PUT_FIRST_FLAG).get("jobs") or {}


def note_put_first(repo, job_ids) -> None:
    held = put_first(repo)
    still = {str(row["job_id"]) for row in _rows(repo, f"SELECT job_id FROM jobs WHERE status IN ('queued','leased') AND job_id IN ({','.join('?' for _ in held) or 'NULL'})", tuple(held))}
    now = utc_now()
    repo.set_flag(PUT_FIRST_FLAG, json.dumps({"jobs": {**{job: at for job, at in held.items() if job in still}, **{str(job): now for job in job_ids}}}, sort_keys=True))


def _since(seconds: float) -> str:
    return (datetime.now(timezone.utc) - timedelta(seconds=float(seconds))).strftime(STAMP)


def _claimable(repo, which: str, params: tuple, *, older_than: float, order: str | None = None, limit: int | None = None, also: str = "") -> list[dict]:
    from graph_scale_dynamics.db.lane_yield import not_held
    from graph_scale_dynamics.db.repo_jobs import SMALLER_SIZES_ENDED
    from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES, runnable_candidate_sql
    free, held = not_held(repo)
    return _rows(
        repo, "SELECT j.job_id, j.campaign_id, j.candidate_id, j.n, j.seed, j.requested_by, j.created_utc, j.lease_generation"
        f"{also} FROM jobs j JOIN campaigns c ON c.campaign_id=j.campaign_id JOIN campaign_candidates cc ON "
        "cc.campaign_id=j.campaign_id AND cc.candidate_id=j.candidate_id WHERE j.kind='simulate' AND j.status='queued' "
        f"AND c.status='active' AND c.workers_target IS DISTINCT FROM 0 AND {runnable_candidate_sql('cc.state')} "
        f"AND (j.next_attempt_utc IS NULL OR j.next_attempt_utc<=?) AND j.created_utc<=? AND {free} AND {which} AND {SMALLER_SIZES_ENDED} "
        + ("" if order is None else f"ORDER BY {order}") + ("" if limit is None else f" LIMIT {int(limit)}"),
        (*TERMINAL_STATES, utc_now(), _since(older_than), *held, *params))


def waiting(repo, *, older_than: float = 0.0, campaigns: tuple[str, ...] | None = None, times: PressTimes | None = None) -> list[dict]:
    from graph_scale_dynamics.scheduling import longer_runs
    from graph_scale_dynamics.scheduling.work_groups import BEHIND
    if campaigns is not None:
        not_now = f"AND {longer_runs.not_longer_sql(repo)}" if campaigns and longer_runs.full(repo) else ""
        return _claimable(repo, f"{NOT_PRESSED_SQL.replace('requested_by', 'j.requested_by')} AND j.priority<{int(BEHIND)} "
                          f"AND j.campaign_id IN ({','.join('?' for _ in campaigns) or 'NULL'}) {not_now}", tuple(campaigns), older_than=older_than,
                          order="j.created_utc DESC, j.n, j.seed, j.job_id")
    found = _claimable(repo, PRESSED_SQL.replace("requested_by", "j.requested_by"), (), older_than=older_than, also=f", {TURNED_SQL} AS turned",
                       order="turned NULLS FIRST, j.n, j.created_utc, j.seed, j.job_id")
    if not found:
        return []
    times = times or PressTimes(repo)
    return sorted((dict(row, kind=PRESS, asked=times.asked(row)) for row in found), key=lambda row: row["asked"], reverse=True)


def of_file(file: dict) -> tuple[str, tuple[str, ...]]:
    return f"j.campaign_id=? AND j.candidate_id IN ({','.join('?' for _ in file['laws']) or 'NULL'})", (file["campaign"], *file["laws"])


def files_waiting(repo, held: list[dict], *, limit: int, older_than: float = 0.0) -> list[dict]:
    from graph_scale_dynamics.scheduling import longer_runs
    from graph_scale_dynamics.scheduling.work_groups import BEHIND
    if not held or limit <= 0:
        return []
    out: list[dict] = []
    taken: set[tuple[str, str]] = set()
    not_now = f"AND {longer_runs.not_longer_sql(repo)}" if longer_runs.full(repo) else ""
    for file in held:
        which, params = of_file(dict(file, laws=[law for law in file["laws"] if (file["campaign"], law) not in taken]))
        taken |= {(file["campaign"], law) for law in file["laws"]}
        out += [dict(row, kind=FILE, asked=file["asked"]) for row in _claimable(
            repo, f"{NOT_PRESSED_SQL.replace('requested_by', 'j.requested_by')} AND j.priority<{int(BEHIND)} AND {which} {not_now}", params,
            older_than=older_than, limit=limit - len(out))]
        if len(out) >= limit:
            break
    return out


def order(repo) -> list[dict]:
    times = PressTimes(repo)
    presses: dict[str, list[dict]] = {}
    for row in waiting(repo, times=times):
        presses.setdefault(row["asked"], []).append(row)
    found = [{"kind": PRESS, "asked": asked, "runs": rows} for asked, rows in presses.items()]
    found += [{"kind": PUSH, **times.lead}] if times.lead is not None else []
    found += [{"kind": FILE, **file} for file in times.files]
    return sorted(found, key=lambda one: (one["asked"], RANK[one["kind"]]), reverse=True)


def has_work(repo, one: dict) -> bool:
    return bool(one["runs"] if one["kind"] == PRESS else pushed_waiting(repo) if one["kind"] == PUSH else files_waiting(repo, [one], limit=1))


def pushed_waiting(repo, *, older_than: float = 0.0) -> list[dict]:
    from graph_scale_dynamics.db.lane_yield import held_runs
    from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES, runnable_candidate_sql
    from graph_scale_dynamics.scheduling import memory_hold
    lead, conn = lead_of(repo), getattr(repo, "conn", None)
    if lead is None or conn is None:
        return []
    hold, away = memory_hold.active(conn), held_runs(repo)
    rows = _rows(
        repo, "SELECT j.job_id, j.campaign_id, j.candidate_id, j.n, j.seed, j.requested_by, j.created_utc, j.lease_generation, j.status FROM jobs j "
        "JOIN campaigns c ON c.campaign_id=j.campaign_id JOIN campaign_candidates cc ON "
        "cc.campaign_id=j.campaign_id AND cc.candidate_id=j.candidate_id WHERE j.kind='simulate' "
        "AND j.status IN ('queued','leased') AND j.candidate_id=? "
        f"AND (j.campaign_id=? OR j.job_id IN ({','.join('?' for _ in lead['twins']) or 'NULL'})) AND c.status='active' "
        f"AND c.workers_target IS DISTINCT FROM 0 AND {runnable_candidate_sql('cc.state')} "
        f"AND {NOT_PRESSED_SQL.replace('requested_by', 'j.requested_by')} "
        "AND (j.status='leased' OR ((j.next_attempt_utc IS NULL OR j.next_attempt_utc<=?) AND j.created_utc<=?)) "
        "ORDER BY j.n, j.created_utc, j.seed, j.job_id",
        (lead["law"], lead["campaign"], *lead["twins"], *TERMINAL_STATES, utc_now(), _since(older_than)))
    if hold and any(str(row["job_id"]) == str(hold.get("job_id")) for row in rows):
        return []
    room = max(0, lead["at_once"] - sum(1 for row in rows if row["status"] == "leased"))
    return [dict(row, kind=PUSH, asked=lead["asked"]) for row in rows if row["status"] == "queued" and str(row["job_id"]) not in away][:room]


def refused_lately(repo, rows: list[dict]) -> set[str]:
    tried = {str(row["job_id"]): int(row["lease_generation"]) for row in rows if int(row.get("lease_generation") or 0) > 0}
    if not tried:
        return set()
    ran = {str(row["job_id"]): int(row["k"]) for row in _rows(
        repo, f"SELECT job_id, COUNT(*) AS k FROM attempts WHERE job_id IN ({','.join('?' for _ in tried)}) GROUP BY job_id", tuple(tried))}
    if all(ran.get(job, 0) >= times for job, times in tried.items()):
        return set()
    return {str(row["job_id"]) for row in _rows(
        repo, "SELECT DISTINCT payload_json::jsonb ->> 'job_id' AS job_id FROM events WHERE topic='memory_admission_deferred' AND created_utc>=?", (_since(REFUSED_SECONDS),))} & set(tried)


def first_pushed(repo) -> tuple[str | None, str | None]:
    from graph_scale_dynamics.operations import modes
    order = modes.pushing(repo)
    if order is None or not order.get("laws"):
        return None, None
    return str(order["campaign"]), str(order["laws"][0])


def running(repo) -> list[dict]:
    return [dict(row) for row in repo.conn.execute(
        "SELECT j.job_id, j.campaign_id, j.candidate_id, j.n, j.requested_by, j.created_utc, "
        "(SELECT MAX(a.started_utc) FROM attempts a WHERE a.job_id=j.job_id) AS started, "
        f"(SELECT MAX(a.started_utc) FROM attempts a WHERE a.job_id=j.job_id AND a.finished_utc IS NULL) AS since, {HAD_SQL} AS had FROM jobs j "
        "WHERE j.kind='simulate' AND j.status='leased'").fetchall()]


def turn_of(row: dict, now: datetime) -> float:
    from graph_scale_dynamics.operations.zone_live import seconds_since
    return float(row.get("had") or 0.0) % TURN_SECONDS + float(seconds_since(row["since"], now) or 0.0) if row.get("since") else 0.0


def next_in_turn(row: dict) -> bool:
    return row["kind"] == PRESS and (row["turned"] is None or str(row["turned"]) <= _since(TURN_SECONDS))


def resting(repo, ahead) -> int:
    from graph_scale_dynamics.db.lane_yield import MODE_YIELD_REST_SECONDS
    now = datetime.now(timezone.utc)
    ahead = tuple(str(campaign) for campaign in ahead) or ("",)
    row = repo.conn.execute(
        "SELECT COUNT(*) AS k FROM jobs WHERE kind='simulate' AND status='queued' AND next_attempt_utc>? AND next_attempt_utc<=? "
        f"AND campaign_id NOT IN ({','.join('?' for _ in ahead)})",
        (now.strftime(STAMP), (now + timedelta(seconds=MODE_YIELD_REST_SECONDS + 1)).strftime(STAMP), *ahead)).fetchone()
    return int(row["k"] or 0) if row is not None else 0


def free_workers(repo, busy: int) -> int:
    from graph_scale_dynamics.operations import push_ladder
    return max(0, push_ladder.workers(repo) - int(busy))


def one_unit(job: dict | None) -> bool:
    from graph_scale_dynamics.operations.central_work import BY as CENTRAL_READINGS
    return str((job or {}).get("requested_by") or "") == CENTRAL_READINGS


def _asks_for_room(repo, times: PressTimes, most: int, victims: list[str | None]) -> list[dict]:
    asked = waiting(repo, older_than=WAIT_SECONDS, times=times)
    refused = refused_lately(repo, asked)
    asked = [row for row in asked if str(row["job_id"]) not in refused] + pushed_waiting(repo, older_than=WAIT_SECONDS)
    held = [file for file in times.files if any(stamp is None or stamp < file["asked"] for stamp in victims)]
    of_files = files_waiting(repo, held, older_than=WAIT_SECONDS, limit=most)
    asked += of_files[:max(0, most - resting(repo, ()))] if of_files else []
    return sorted(asked, key=lambda row: (row["asked"], RANK[row["kind"]]), reverse=True)


def makes_room(repo, *, may_pause_the_push: bool = False) -> list[dict]:
    from graph_scale_dynamics.domain.model import MODE_YIELD_REASON
    from graph_scale_dynamics.operations import law_edges, modes, to_the_end
    first = modes.first_campaigns(modes.here(repo))
    times = PressTimes(repo)
    clock = datetime.now(timezone.utc)
    now = sorted((dict(row, asked=times.asked(row), turn=turn_of(row, clock)) for row in running(repo)), key=lambda row: str(row.get("started") or ""), reverse=True)
    free = free_workers(repo, len(now))
    asked = _asks_for_room(repo, times, len(now) + free, [row["asked"] for row in now])
    campaign, law = first_pushed(repo)
    ahead = set(first) | {str(campaign)}
    beside = [row for row in now if row["asked"] is None and str(row["campaign_id"]) not in ahead and not one_unit(row) and not to_the_end.is_carried(row) and not law_edges.is_its(row)]
    owed = [row for row in waiting(repo, older_than=WAIT_SECONDS, campaigns=first) if times.asked(row) is None] if first and beside else []
    if not asked and not owed:
        return []

    def pushed(row: dict) -> bool:
        return campaign is not None and str(row["campaign_id"]) == campaign and str(row["candidate_id"]) == law

    if may_pause_the_push or any(MAY_PAUSE in str(row.get("requested_by") or "") for row in asked):
        now = [dict(row, asked="") if pushed(row) else row for row in now]
    others = sorted((row for row in now if row["asked"] is None), key=lambda row: 2 if pushed(row) else 1 if one_unit(row) else 0)
    theirs = sorted((row for row in now if row["asked"] is not None), key=lambda row: (row["asked"], -row["turn"]))
    over = [row for row in theirs if is_pressed(row) and row["turn"] >= TURN_SECONDS]
    gives: list[dict] = []
    given: set[str] = set()
    for wants in asked[free:]:
        reason = YIELD_REASON
        found = next((row for row in others if str(row["job_id"]) not in given and not (wants["kind"] == FILE and to_the_end.is_carried(row))), None) or next(
            (row for row in theirs if str(row["job_id"]) not in given and row["asked"] < wants["asked"]), None)
        if found is None and next_in_turn(wants):
            found, reason = next((row for row in over if str(row["job_id"]) not in given and row["asked"] == wants["asked"]), None), TURN_REASON
        if found is not None:
            given.add(str(found["job_id"]))
            gives.append(dict(found, reason=reason))
    after = [row for row in beside if str(row["job_id"]) not in given]
    need = len(owed) - max(0, free - len(asked))
    if need > 0 and after:
        need = min(need, len(now) + free - resting(repo, ahead))
    return gives + [dict(row, reason=MODE_YIELD_REASON) for row in after[:max(0, need)]]


def room_reason(repo, job: dict) -> str | None:
    if str(job.get("kind") or "simulate") != "simulate" or not job.get("job_id") or getattr(repo, "conn", None) is None:
        return None
    return next((row["reason"] for row in makes_room(repo) if str(row["job_id"]) == str(job["job_id"])), None)


def file_of(repo, job: dict) -> dict | None:
    return None if is_pressed(job) else next((file for file in files(repo) if file["campaign"] == str(job.get("campaign_id")) and str(job.get("candidate_id")) in file["laws"]), None)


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
    since = (lead_of(repo) or {}).get("asked") or ""
    if any(row["asked"] > since for row in waiting(repo)):
        return None
    return {"campaign": campaign, "law": law, "running": len(now)}


__all__ = ["BY", "FILE", "FILES_FLAG", "MARK", "MAY_PAUSE", "PRESS", "PUSH", "PUT_FIRST_FLAG", "SAID", "TURN_REASON", "TURN_SECONDS", "WAIT_SECONDS", "YIELD_REASON", "PressTimes", "blocked_by_the_push", "files", "files_waiting",
           "first_pushed", "free_workers", "has_work", "is_pressed", "lead_of", "makes_room", "note_files", "note_put_first", "file_of", "of_file", "one_unit", "order", "pushed_waiting", "put_first",
           "refused_lately", "resting", "room_reason", "running", "turn_of", "waiting"]
