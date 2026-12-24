from __future__ import annotations

from datetime import datetime, timezone

CONTRACT = "gsd-run-times-1"
SAID = ("a mean time counts every run, the ones still going too: the seconds of all of them, over how many have ended, so one seed that runs for hours is in it from its first minute. "
        "A run past the mean is told to go on as long again as it has gone")


def running(repo, *, campaign: str | None = None, law: str | None = None, now: datetime | None = None) -> list[dict]:
    if getattr(repo, "conn", None) is None:
        return []
    from graph_scale_dynamics.operations.zone_live import seconds_since
    now = now or datetime.now(timezone.utc)
    asked = [(name, value) for name, value in (("j.campaign_id", campaign), ("j.candidate_id", law)) if value is not None]
    rows = repo.conn.execute(
        "SELECT j.job_id, j.candidate_id, j.n, j.start, j.seed, "
        "(SELECT COALESCE(SUM(a.wall_seconds),0) FROM attempts a WHERE a.job_id=j.job_id AND a.finished_utc IS NOT NULL) AS before, "
        "(SELECT MAX(a.started_utc) FROM attempts a WHERE a.job_id=j.job_id AND a.finished_utc IS NULL) AS since "
        "FROM jobs j WHERE j.kind='simulate' AND j.status='leased'" + "".join(f" AND {name}=?" for name, _value in asked), tuple(str(value) for _name, value in asked)).fetchall()
    return [{"job": str(row["job_id"]), "law": str(row["candidate_id"]), "n": int(row["n"]), "start": str(row["start"]), "seed": int(row["seed"]),
             "seconds": round(float(row["before"] or 0.0) + (seconds_since(row["since"], now) or 0.0), 1)} for row in rows]


def mean(ended, going=()) -> float | None:
    ended, going = [float(value) for value in ended], [float(value) for value in going]
    if ended:
        return (sum(ended) + sum(going)) / len(ended)
    return 2.0 * sum(going) / len(going) if going else None


def left_of(seconds: float, usual: float | None) -> float | None:
    if usual is None:
        return None
    return float(usual) - float(seconds) if float(seconds) <= float(usual) else float(seconds)


__all__ = ["CONTRACT", "SAID", "left_of", "mean", "running"]
