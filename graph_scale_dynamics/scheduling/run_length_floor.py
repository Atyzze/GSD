from __future__ import annotations

import json
import math
import os
from pathlib import Path

CONTRACT = "gsd-run-length-floor-2"
KEY = "run_length_floor_from"
FILE_NAME = "floor.json"
EVERY_SECONDS = 15.0
RULE = ("from the size a design names, a seed of a law ends no lower in its moves a node than the most any of the "
        "law's seeds ran at a smaller size from that size on, read where the run ends: when its certificate passes, "
        "the run asks the floor of the law's simulations that have ended (their chains' moves, recorded when each "
        "run's result is committed, in any campaign), not of the analysis and not when its job is made. A run the "
        "certificate passes below its floor runs its next doubling, and so does one while a smaller size of its law "
        "from that size is still queued or running; a frozen chain still ends; a seed whose budget in work ends it "
        "below its floor ends at its budget, and says so. A design that names no size runs as before")


def armed_from(spec: dict | None) -> int | None:
    value = ((spec or {}).get("limits") or {}).get(KEY)
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        return None
    return int(value)


def asked_from(one_shot: dict | None) -> int | None:
    value = (one_shot or {}).get(KEY)
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        return None
    return int(value)


def of_policy(spec: dict | None, n) -> dict:
    start = armed_from(spec)
    return {KEY: start} if start is not None and n is not None and int(n) > start else {}


def floored(one_shot: dict | None, floor: int | None) -> dict | None:
    if one_shot is None or not floor:
        return one_shot
    return dict(one_shot, min_sweeps_multiplier=int(floor),
                max_sweeps_multiplier=max(int(one_shot.get("max_sweeps_multiplier") or 1), int(floor)))


def moves_a_node(chains_json, n: int) -> float | None:
    try:
        chains = json.loads(chains_json) if isinstance(chains_json, str) else (chains_json or [])
    except ValueError:
        return None
    moves = [float(((chain or {}).get("parts") or {}).get("moves") or 0.0) for chain in chains if isinstance(chain, dict)]
    most = max(moves, default=0.0)
    return most / float(n) if most > 0 and int(n) > 0 else None


def floor_now(repo, law: str, n: int, start: int, declared_sweeps: int) -> dict:
    conn = getattr(repo, "conn", None)
    if conn is None or int(n) <= int(start):
        return {"floor": None, "moves_a_node": None, "waiting": 0}
    most = None
    for row in conn.execute("SELECT n, chains_json FROM seed_chains WHERE candidate_id=? AND n>=? AND n<?",
                            (str(law), int(start), int(n))).fetchall():
        found = moves_a_node(row["chains_json"], int(row["n"]))
        if found is not None and (most is None or found > most):
            most = found
    from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES, runnable_candidate_sql
    waiting = conn.execute(
        "SELECT COUNT(*) AS c FROM jobs j JOIN campaigns c ON c.campaign_id=j.campaign_id JOIN campaign_candidates cc "
        "ON cc.campaign_id=j.campaign_id AND cc.candidate_id=j.candidate_id WHERE j.candidate_id=? AND j.kind='simulate' "
        "AND j.n>=? AND j.n<? AND (j.status='leased' OR (j.status='queued' AND c.status='active' "
        f"AND c.workers_target IS DISTINCT FROM 0 AND {runnable_candidate_sql('cc.state')}))",
        (str(law), int(start), int(n), *TERMINAL_STATES)).fetchone()
    floor = None if most is None else max(1, int(math.ceil(most / max(1, int(declared_sweeps)) - 1e-9)))
    return {"floor": floor, "moves_a_node": None if most is None else round(most, 3),
            "waiting": int((waiting or {"c": 0})["c"] or 0)}


def file_for(job_file) -> Path:
    return Path(job_file).parent / FILE_NAME


def write(path, found: dict) -> None:
    path = Path(path)
    spare = path.with_name(path.name + ".part")
    spare.write_text(json.dumps(found, sort_keys=True), encoding="utf-8")
    os.replace(spare, path)


def read(path) -> dict | None:
    try:
        found = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return found if isinstance(found, dict) else None


def keep(repo, job: dict, job_file) -> dict | None:
    one_shot = ((job.get("spec") or {}).get("execution") or {}).get("one_shot") or {}
    start = asked_from(one_shot)
    if start is None:
        return None
    sweeps = int((((job.get("spec") or {}).get("candidate_spec") or {}).get("dynamics") or {}).get("sweeps") or 1)
    found = dict(floor_now(repo, str(job["candidate_id"]), int(job["n"]), start, sweeps), contract=CONTRACT, start=start)
    write(file_for(job_file), found)
    return found


def asker(path):
    def ask() -> dict | None:
        found = read(path)
        if found is None:
            return {"floor": None, "waiting": 0, "unread": True}
        return {"floor": found.get("floor"), "waiting": int(found.get("waiting") or 0)}
    return ask


__all__ = ["CONTRACT", "EVERY_SECONDS", "FILE_NAME", "KEY", "RULE", "armed_from", "asked_from", "asker", "file_for",
           "floor_now", "floored", "keep", "moves_a_node", "of_policy", "read", "write"]
