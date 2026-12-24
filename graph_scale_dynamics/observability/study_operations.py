from __future__ import annotations

from graph_scale_dynamics.observability.fleet_order import GAVE

CONTRACT = "gsd-study-operations-1"
HOURS_BACK = 24
SAID = ("how the folder ran, not what it found: where its core hours went by size, what was run and given up and why, what "
        "stands failed, and how many runs ended in each of the last hours; what the laws do is the dex's to say")
RUNS_SQL = "SELECT n,status,COUNT(*) AS runs FROM jobs WHERE kind='simulate' GROUP BY n,status"
SPENT_SQL = ("SELECT j.n AS n,a.error_class AS ended,COUNT(*) AS runs,COALESCE(SUM(a.wall_seconds),0) AS seconds "
             "FROM attempts a JOIN jobs j ON j.job_id=a.job_id WHERE j.kind='simulate' AND a.finished_utc IS NOT NULL "
             "GROUP BY j.n,a.error_class")
PROBED_SQL = ("SELECT error_class AS ended,COUNT(*) AS runs,COALESCE(SUM(wall_seconds),0) AS seconds FROM analysis_attempts "
              "WHERE finished_utc IS NOT NULL GROUP BY error_class")
FAILED_SQL = ("SELECT a.error_class AS ended,COUNT(DISTINCT j.job_id) AS runs,COUNT(DISTINCT j.candidate_id) AS laws FROM jobs j "
              "JOIN attempts a ON a.job_id=j.job_id AND a.number=j.attempts WHERE j.kind='simulate' AND j.status='failed' "
              "GROUP BY a.error_class")
READINGS_SQL = ("SELECT status,CASE WHEN status='failed' THEN error_class END AS ended,COUNT(*) AS readings,"
                "COUNT(DISTINCT candidate_id) AS laws FROM analysis_queue WHERE status IN ('queued','leased','failed') "
                "GROUP BY 1,2 ORDER BY 3 DESC")
RECENT_SQL = ("SELECT SUBSTR(a.finished_utc,1,13) AS hour,COUNT(*) AS runs,COALESCE(SUM(a.wall_seconds),0) AS seconds "
              "FROM attempts a JOIN jobs j ON j.job_id=a.job_id WHERE j.kind='simulate' AND a.error_class IS NULL "
              "AND a.finished_utc>=? GROUP BY 1 ORDER BY 1")
VIDEO_SQL = ("SELECT candidate_id,status,submitted_utc,started_utc,finished_utc,wall_seconds,metadata_json FROM auxiliary_attempts WHERE work_kind='film' "
             "ORDER BY submitted_utc,auxiliary_attempt_id")
VIDEO_KEYS = ("n", "start", "seed", "own", "gave_way", "lost", "ends", "seconds", "error", "progress")


def _hours(seconds) -> float:
    return round(float(seconds or 0.0) / 3600.0, 3)


def words_of(ended: str | None) -> str:
    return GAVE.get(str(ended), str(ended or "no reason recorded").replace("_", " "))


def videos(repo) -> list[dict]:
    import json
    out = []
    for row in repo.conn.execute(VIDEO_SQL).fetchall():
        held = json.loads(row["metadata_json"] or "{}")
        out.append({"law": row["candidate_id"], **{key: row[key] for key in ("status", "submitted_utc", "started_utc", "finished_utc", "wall_seconds")},
                    **{key: held[key] for key in VIDEO_KEYS if held.get(key) is not None}})
    return out


def reading(repo, *, since: str | None = None) -> dict:
    import datetime as dt
    since = since or (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=HOURS_BACK)).strftime("%Y-%m-%dT%H:00:00Z")
    sizes: dict[int, dict] = {}

    def at(n) -> dict:
        return sizes.setdefault(int(n), {"n": int(n), "done": 0, "leased": 0, "queued": 0, "failed": 0, "cancelled": 0,
                                         "hours": 0.0, "given_up_hours": 0.0})
    for row in repo.conn.execute(RUNS_SQL).fetchall():
        at(row["n"])[str(row["status"])] = int(row["runs"])
    given: dict[str, dict] = {}
    for row in repo.conn.execute(SPENT_SQL).fetchall():
        spent, kept = _hours(row["seconds"]), row["ended"] is None
        at(row["n"])["hours" if kept else "given_up_hours"] += spent
        if not kept:
            one = given.setdefault(str(row["ended"]), {"ended": str(row["ended"]), "words": words_of(row["ended"]), "runs": 0, "hours": 0.0})
            one["runs"] += int(row["runs"])
            one["hours"] = round(one["hours"] + spent, 3)
    probed = [dict(row) for row in repo.conn.execute(PROBED_SQL).fetchall()]
    waiting = [dict(row) for row in repo.conn.execute(READINGS_SQL).fetchall()]
    hours = sum(one["hours"] for one in sizes.values())
    lost = sum(one["given_up_hours"] for one in sizes.values())
    return {"contract": CONTRACT, "said": SAID, "since": since, "hours": round(hours, 2), "given_up_hours": round(lost, 2),
            "probe_hours": _hours(sum(float(row["seconds"]) for row in probed)),
            "given_up_share": round(lost / (hours + lost), 4) if hours + lost else None,
            "sizes": [dict(one, hours=round(one["hours"], 3), given_up_hours=round(one["given_up_hours"], 3))
                      for _n, one in sorted(sizes.items())],
            "given_up": sorted(given.values(), key=lambda one: -one["hours"]),
            "failed": [{"ended": row["ended"], "words": words_of(row["ended"]), "runs": int(row["runs"]), "laws": int(row["laws"])}
                       for row in repo.conn.execute(FAILED_SQL).fetchall()],
            "readings": {**{state: sum(int(row["readings"]) for row in waiting if row["status"] == state) for state in ("queued", "leased")},
                         "failed": [{"ended": row["ended"], "words": words_of(row["ended"]), "runs": int(row["readings"]),
                                     "laws": int(row["laws"])} for row in waiting if row["status"] == "failed"]},
            "by_hour": [{"hour": f"{row['hour']}:00:00Z", "runs": int(row["runs"]), "hours": _hours(row["seconds"])}
                        for row in repo.conn.execute(RECENT_SQL, (since,)).fetchall()]}


__all__ = ["CONTRACT", "HOURS_BACK", "SAID", "reading", "videos", "words_of"]
