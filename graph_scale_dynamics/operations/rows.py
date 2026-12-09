from __future__ import annotations

import json

CHAIN_COLUMNS = ("job_id", "campaign_id", "candidate_id", "n", "seed", "replicate", "sweeps_multiplier",
                 "execution_key", "start", "init", "ran", "ended_at_cap", "termination", "final_edges",
                 "peak_edges", "max_degree", "moves", "accepted_moves", "seconds", "work_parts")
READING_COLUMNS = ("campaign_id", "candidate_id", "n", "seed", "analysis_version", "start", "d_s", "d_s_se", "d_v",
                   "d_v_se", "d_b", "d_b_se", "d_w", "d_w_se", "half_volume_radius")
RUNG_COLUMNS = ("campaign_id", "candidate_id", "n", "analysis_version", "start", "d_s", "d_s_se", "d_v", "d_v_se",
                "d_b", "d_b_se", "d_w", "d_w_se", "mean_degree", "giant_fraction")


def _where(law: str | None, campaign: str | None, n: int | None) -> tuple[str, tuple]:
    parts, values = [], []
    for column, value in (("candidate_id", law), ("campaign_id", campaign), ("n", n)):
        if value is not None:
            parts.append(f"{column}=?")
            values.append(value)
    return (" WHERE " + " AND ".join(parts)) if parts else "", tuple(values)


def _rows(repo, view: str, columns, law, campaign, n, order: str) -> list[dict]:
    where, values = _where(law, campaign, n)
    found = repo.conn.execute(f"SELECT {','.join(columns)} FROM {view}{where} ORDER BY {order}", values).fetchall()
    out = []
    for row in found:
        entry = dict(row)
        if isinstance(entry.get("work_parts"), str):
            entry["work_parts"] = json.loads(entry["work_parts"])
        out.append(entry)
    return out


def chain_runs(repo, *, law: str | None = None, campaign: str | None = None, n: int | None = None) -> list[dict]:
    return _rows(repo, "chain_runs", CHAIN_COLUMNS, law, campaign, n, "candidate_id,n,seed,job_id,start")


def readings(repo, *, law: str | None = None, campaign: str | None = None, n: int | None = None) -> list[dict]:
    return _rows(repo, "readings", READING_COLUMNS, law, campaign, n, "candidate_id,n,seed,start")


def rung_readings(repo, *, law: str | None = None, campaign: str | None = None, n: int | None = None) -> list[dict]:
    return _rows(repo, "rung_readings", RUNG_COLUMNS, law, campaign, n, "candidate_id,n,start")


def seeds(repo, *, law: str | None = None) -> list[dict]:
    where, values = _where(law, None, None)
    where = where.replace("candidate_id", "law")
    return [dict(row) for row in repo.conn.execute(
        f"SELECT law,n,seed,replicate,execution_key,runs,first_utc FROM seeds{where} ORDER BY law,n,seed",
        values).fetchall()]


RUN_COLUMNS = ("job_id", "campaign_id", "candidate_id", "n", "seed", "status", "requested_by", "created_utc", "number",
               "started_utc", "finished_utc", "wall_seconds", "user_cpu_seconds", "error_class")


def runs(repo, *, since: str | None = None) -> list[dict]:
    near, values = "", ()
    if since is not None:
        near = (" AND (j.status='queued' OR j.created_utc>=? OR EXISTS (SELECT 1 FROM attempts b WHERE "
                "b.job_id=j.job_id AND (b.finished_utc IS NULL OR b.finished_utc>=?)))")
        values = (since, since)
    return [dict(row) for row in repo.conn.execute(
        "SELECT j.job_id, j.campaign_id, j.candidate_id, j.n, j.seed, j.status, j.requested_by, j.created_utc, "
        "a.number, a.started_utc, a.finished_utc, a.wall_seconds, a.user_cpu_seconds, a.error_class "
        f"FROM jobs j LEFT JOIN attempts a ON a.job_id=j.job_id WHERE j.kind='simulate'{near} "
        "ORDER BY j.created_utc, j.job_id, a.number", values).fetchall()]


ZONE_COLUMNS = ("zone", "label", "batch", "kind", "stage", "class", "role", "central_law", "centre", "held_to",
                "ended_utc")
EDGE_COLUMNS = ("zone", "label", "edge", "param", "sign", "lo", "hi", "lo_law", "hi_law", "held", "changed")
CLASS_COLUMNS = ("name", "words", "laws", "zones", "projection_916", "outcomes")
OUTCOME_COLUMNS = ("name", "readings", "laws", "starts")
JSON_COLUMNS = ("words", "zones", "projection_916", "outcomes", "starts")


def _read(repo, view: str, columns, order: str) -> list[dict]:
    out = []
    for row in repo.conn.execute(f"SELECT {','.join(columns)} FROM {view} ORDER BY {order}").fetchall():
        entry = dict(row)
        for column in JSON_COLUMNS:
            if isinstance(entry.get(column), str):
                entry[column] = json.loads(entry[column])
        out.append(entry)
    return out


def zones(repo) -> list[dict]:
    return _read(repo, "zones", ZONE_COLUMNS, "zone,label")


def zone_edges(repo) -> list[dict]:
    return _read(repo, "zone_edges", EDGE_COLUMNS, "zone,label,edge")


def classes(repo) -> list[dict]:
    return _read(repo, "classes", CLASS_COLUMNS, "laws DESC,name")


def law_class(repo) -> dict[str, str]:
    return {str(row["law"]): str(row["class"]) for row in
            repo.conn.execute("SELECT law, class FROM law_class ORDER BY law").fetchall()}


def outcomes(repo) -> list[dict]:
    return _read(repo, "outcomes", OUTCOME_COLUMNS, "readings DESC,name")
