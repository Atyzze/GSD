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
