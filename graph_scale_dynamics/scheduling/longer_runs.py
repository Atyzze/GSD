from __future__ import annotations

from graph_scale_dynamics.scheduling.job_labels import LONGER_STAGE

LONG_SECONDS, TIMES_THE_FIRST, TURN_SECONDS, LEAST_TURN_SECONDS = 600.0, 3.0, 3600.0, 120.0
YIELD_REASON = "gave its place to other runs after a long turn: it goes on from here later"
OTHER_STAGE_SQL = f"j.stage NOT LIKE '{LONGER_STAGE}%'"
BEFORE_SQL = "COALESCE((SELECT SUM(a.wall_seconds) FROM attempts a WHERE a.job_id=j.job_id AND a.finished_utc IS NOT NULL),0)"
SAID = ("a chain run longer than its size's first run may take hours, and so may a run with no limit once it has gone on for ten minutes and three times what its size is usually given: no more "
        "of these run at a time than the share of the workers that carries chains on, while anything else can be taken; the one that has run least goes first, and after an hour's turn one "
        "gives its place to another that has run less")


def long_from(repo) -> dict[int, float]:
    from graph_scale_dynamics.scheduling import one_run
    from graph_scale_dynamics.scheduling.limits import estimated_seconds
    found: dict[int, float] = {}
    for row in repo.active_campaigns() if callable(getattr(repo, "active_campaigns", None)) else ():
        spec = row.get("spec") or {}
        for n in spec.get("ladder") or [] if one_run.asked(spec) else ():
            found[int(n)] = max(found.get(int(n), LONG_SECONDS), TIMES_THE_FIRST * float(estimated_seconds(spec, int(n)) or 0.0))
    return found


def not_longer_sql(repo) -> str:
    sizes = long_from(repo)
    if not sizes:
        return OTHER_STAGE_SQL
    limit = "CASE j.n " + " ".join(f"WHEN {n} THEN {seconds:.1f}" for n, seconds in sorted(sizes.items())) + f" ELSE {max(sizes.values()):.1f} END"
    return f"({OTHER_STAGE_SQL} AND (j.lease_generation=0 OR {BEFORE_SQL}<{limit}))"


def running(repo) -> list[dict]:
    from graph_scale_dynamics.operations import run_times
    if getattr(repo, "conn", None) is None:
        return []
    sizes = long_from(repo)
    staged = {str(row["job_id"]) for row in repo.conn.execute(f"SELECT j.job_id FROM jobs j WHERE j.kind='simulate' AND j.status='leased' AND NOT ({OTHER_STAGE_SQL})").fetchall()}
    if not sizes:
        return [{"job": job, "seconds": 0.0} for job in sorted(staged)]
    return [row for row in run_times.running(repo) if row["job"] in staged or row["seconds"] >= sizes.get(row["n"], max(sizes.values()))]


def most(repo) -> int:
    from graph_scale_dynamics.operations import to_the_end
    return max(1, to_the_end.at_once(repo))


def full(repo) -> bool:
    return (found := len(running(repo))) > 0 and found >= most(repo)


def _claimable(repo, which: str, columns: str, tail: str, file: dict | None = None) -> list[dict]:
    from graph_scale_dynamics.db.lane_yield import not_held
    from graph_scale_dynamics.db.repo_jobs import SMALLER_SIZES_ENDED
    from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES, runnable_candidate_sql
    from graph_scale_dynamics.domain.model import utc_now
    from graph_scale_dynamics.scheduling import pressed
    (free, held), (of_file, params) = not_held(repo), pressed.of_file(file) if file is not None else ("TRUE", ())
    return [dict(row) for row in repo.conn.execute(
        f"SELECT {columns} FROM jobs j JOIN campaigns c ON c.campaign_id=j.campaign_id JOIN campaign_candidates cc ON cc.campaign_id=j.campaign_id AND cc.candidate_id=j.candidate_id "
        f"WHERE j.kind='simulate' AND j.status='queued' AND c.status='active' AND c.workers_target IS DISTINCT FROM 0 AND {runnable_candidate_sql('cc.state')} "
        f"AND (j.next_attempt_utc IS NULL OR j.next_attempt_utc<=?) AND {free} AND {of_file} AND {which} AND {SMALLER_SIZES_ENDED} {tail}",
        (*TERMINAL_STATES, utc_now(), *held, *params)).fetchall()]


def others_waiting(repo, at_most: int = 1, file: dict | None = None) -> int:
    return len(_claimable(repo, not_longer_sql(repo), "j.job_id", f"LIMIT {int(at_most)}", file))


def held_back(repo) -> bool:
    return full(repo) and others_waiting(repo) > 0


def waiting(repo, file: dict | None = None) -> list[dict]:
    if getattr(repo, "conn", None) is None or not long_from(repo):
        return []
    return _claimable(repo, f"{OTHER_STAGE_SQL} AND NOT {not_longer_sql(repo)}", f"j.job_id, {BEFORE_SQL} AS seconds", "ORDER BY 2, j.created_utc, j.job_id", file)


def reading(repo) -> dict | None:
    if not long_from(repo):
        return None
    now, behind = sorted(running(repo), key=lambda row: -row["seconds"]), waiting(repo)
    return {"said": SAID, "running": len(now), "waiting": len(behind), "most": most(repo), "longest": [{key: row.get(key) for key in ("law", "n", "start", "seed", "seconds")} for row in now[:3] if row.get("law")]}


def makes_way(repo, job: dict) -> str | None:
    if getattr(repo, "conn", None) is None or not job.get("job_id"):
        return None
    from datetime import datetime, timezone
    from graph_scale_dynamics.operations.zone_live import seconds_since
    from graph_scale_dynamics.scheduling import pressed
    if not long_from(repo):
        return None
    own = repo.conn.execute(f"SELECT {BEFORE_SQL} AS before, (SELECT MAX(a.started_utc) FROM attempts a WHERE a.job_id=j.job_id AND a.finished_utc IS NULL) AS since "
                            "FROM jobs j WHERE j.job_id=?", (str(job["job_id"]),)).fetchone()
    turn = (seconds_since(own["since"], datetime.now(timezone.utc)) if own is not None else None) or 0.0
    if turn < LEAST_TURN_SECONDS or turn + float(own["before"] or 0.0) < LONG_SECONDS:
        return None
    now = sorted(running(repo), key=lambda row: (-row["seconds"], row["job"]))
    at = next((at for at, row in enumerate(now) if row["job"] == str(job["job_id"])), None)
    over = len(now) - most(repo)
    if at is None or over < 0:
        return None
    file = pressed.file_of(repo, job)
    if over > 0 and at < over and at < others_waiting(repo, over, file) - free_workers(repo):
        return YIELD_REASON
    behind = [row for row in waiting(repo, file) if float(row["seconds"]) < now[at]["seconds"]] if turn >= TURN_SECONDS else []
    return YIELD_REASON if at < len(behind) - free_workers(repo) else None


def free_workers(repo) -> int:
    from graph_scale_dynamics.operations import push_ladder
    busy = repo.conn.execute("SELECT COUNT(*) AS k FROM jobs WHERE kind='simulate' AND status='leased'").fetchone()
    return max(0, push_ladder.workers(repo) - int(busy["k"] or 0))


__all__ = ["LEAST_TURN_SECONDS", "LONG_SECONDS", "OTHER_STAGE_SQL", "SAID", "TIMES_THE_FIRST", "TURN_SECONDS", "YIELD_REASON", "free_workers", "full", "held_back", "long_from", "makes_way", "most", "not_longer_sql", "others_waiting", "reading", "running", "waiting"]
