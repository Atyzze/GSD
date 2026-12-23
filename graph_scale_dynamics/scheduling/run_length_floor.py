from __future__ import annotations

import json
import math
import os
from pathlib import Path

CONTRACT = "gsd-run-length-floor-4"
KEY = "run_length_floor_from"
OF = "run_length_floor_of"
RESTED = "rested"
FILE_NAME = "floor.json"
ENDED_BELOW_IT = ("budget", "frozen", "mean_degree_cap")
AUDIT = ("ended as the floor allows", "never certified", "ran before its floor was recorded", "missed")
EVERY_SECONDS = 15.0
RULE = ("from the size a design names, a seed of a start ends no lower in its moves a node than the most any seed of "
        "that start of the law ran at a smaller size from that size on, read where the run ends: when its certificate "
        "passes, the run asks the floor of that start's simulations that have ended (their moves, recorded when each "
        "run's result is committed, in any campaign), not of the analysis and not when its job is made. A run the "
        "certificate passes below its floor runs its next doubling, and so does one while a smaller size of its start "
        "from that size is still queued or running, but a seed that was pressed for, which goes before whatever was not, waits only for what runs "
        "or was pressed for too (1135: the wait held it to the end of its budget); a frozen chain still ends; a seed whose budget in work ends it "
        "below its floor ends at its budget, and says so. A design may have the floor read the runs that came to rest alone "
        "(limits.run_length_floor_of, rested, 1135): one that its budget ended still moving says nothing of the length a start needs; and a run that passed its checks is at rest where its budget ends "
        "before the floor, which its record says (under_its_floor). "
        "A design that names no size runs as before")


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
    of = {OF: RESTED} if ((spec or {}).get("limits") or {}).get(OF) == RESTED else {}
    return {KEY: start, **of} if start is not None and n is not None and int(n) > start else {}


def floored(one_shot: dict | None, floor: int | None) -> dict | None:
    if one_shot is None or not floor:
        return one_shot
    return dict(one_shot, min_sweeps_multiplier=int(floor),
                max_sweeps_multiplier=max(int(one_shot.get("max_sweeps_multiplier") or 1), int(floor)))


def moves_a_node(chains_json, n: int, rested: bool = False) -> float | None:
    try:
        chains = json.loads(chains_json) if isinstance(chains_json, str) else (chains_json or [])
    except ValueError:
        return None
    moves = [float(((chain or {}).get("parts") or {}).get("moves") or 0.0) for chain in chains
             if isinstance(chain, dict) and (not rested or chain.get("certified"))]
    most = max(moves, default=0.0)
    return most / float(n) if most > 0 and int(n) > 0 else None


def floor_now(repo, law: str, n: int, smallest: int, declared_sweeps: int, start: str, *, rested: bool = False,
              pressed_for: bool = False) -> dict:
    conn = getattr(repo, "conn", None)
    if conn is None or int(n) <= int(smallest):
        return {"floor": None, "moves_a_node": None, "waiting": 0}
    most = None
    for row in conn.execute("SELECT n, chains_json FROM seed_chains WHERE candidate_id=? AND start=? AND n>=? AND n<?",
                            (str(law), str(start), int(smallest), int(n))).fetchall():
        found = moves_a_node(row["chains_json"], int(row["n"]), rested)
        if found is not None and (most is None or found > most):
            most = found
    from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES, runnable_candidate_sql
    from graph_scale_dynamics.scheduling import pressed
    ahead = f"AND {pressed.PRESSED_SQL.replace('requested_by', 'j.requested_by')} " if pressed_for else ""
    waiting = conn.execute(
        "SELECT COUNT(*) AS c FROM jobs j JOIN campaigns c ON c.campaign_id=j.campaign_id JOIN campaign_candidates cc "
        "ON cc.campaign_id=j.campaign_id AND cc.candidate_id=j.candidate_id WHERE j.candidate_id=? AND j.start=? AND j.kind='simulate' "
        "AND j.n>=? AND j.n<? AND (j.status='leased' OR (j.status='queued' AND c.status='active' "
        f"{ahead}"
        f"AND c.workers_target IS DISTINCT FROM 0 AND {runnable_candidate_sql('cc.state')}))",
        (str(law), str(start), int(smallest), int(n), *TERMINAL_STATES)).fetchone()
    floor = None if most is None else max(1, int(math.ceil(most / max(1, int(declared_sweeps)) - 1e-9)))
    return {"floor": floor, "moves_a_node": None if most is None else round(most, 3),
            "waiting": int((waiting or {"c": 0})["c"] or 0)}


def _a_node(row: dict) -> float | None:
    try:
        moves, n = float(row.get("moves") or 0.0), int(row.get("n") or 0)
    except (TypeError, ValueError):
        return None
    return moves / n if row.get("ran", True) and moves > 0 and n > 0 else None


def audit(chains, start: int, *, by_start: bool = True) -> dict:
    seeds: dict[tuple, dict] = {}
    ran: dict[tuple[str, str], list[tuple[int, float, str]]] = {}
    for row in chains:
        moves, n = _a_node(row), int(row.get("n") or 0)
        if moves is None or n < int(start):
            continue
        law, at = str(row["candidate_id"]), str(row.get("recorded_utc") or "")
        chain = str(row.get("chain") or "empty") if by_start else "any"
        key = (law, n, chain, str(row.get("campaign_id")), str(row.get("seed")))
        held = seeds.setdefault(key, {"moves": 0.0, "at_cap": False, "ended": row.get("seed_ended"),
                                      "certified": row.get("certified"), "recorded_utc": at})
        if moves > held["moves"]:
            held.update(moves=moves, ended=row.get("seed_ended"), certified=row.get("certified"), recorded_utc=at)
        held["at_cap"] = held["at_cap"] or bool(row.get("ended_at_cap"))
        ran.setdefault((law, chain), []).append((n, moves, at))
    found = {why: 0 for why in AUDIT}
    steps, under = 0, []
    for (law, n, chain, campaign, seed), held in sorted(seeds.items()):
        smaller = [(moves, at) for size, moves, at in ran.get((law, chain)) or () if int(start) <= size < n]
        if not smaller:
            continue
        steps += 1
        floor = max(moves for moves, _at in smaller)
        if held["moves"] >= floor:
            continue
        known = max((moves for moves, at in smaller if at < held["recorded_utc"]), default=0.0)
        if held["at_cap"] or str(held["ended"]) in ENDED_BELOW_IT:
            why = AUDIT[0]
        elif not held["certified"]:
            why = AUDIT[1]
        elif held["moves"] >= known:
            why = AUDIT[2]
        else:
            why = AUDIT[3]
        found[why] += 1
        if why == AUDIT[3]:
            under.append({"law": law, "n": n, "start": chain, "campaign_id": campaign, "seed": seed,
                          "moves_a_node": round(held["moves"], 3), "floor": round(known, 3)})
    return {"from": int(start), "seeds": steps, "under": found, "missed": under}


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
    smallest = asked_from(one_shot)
    if smallest is None:
        return None
    sweeps = int((((job.get("spec") or {}).get("candidate_spec") or {}).get("dynamics") or {}).get("sweeps") or 1)
    from graph_scale_dynamics.scheduling import pressed
    found = dict(floor_now(repo, str(job["candidate_id"]), int(job["n"]), smallest, sweeps, str(job["start"]), rested=one_shot.get(OF) == RESTED,
                           pressed_for=pressed.is_pressed(job)),
                 contract=CONTRACT, smallest=smallest)
    write(file_for(job_file), found)
    return found


def asker(path):
    def ask() -> dict | None:
        found = read(path)
        if found is None:
            return {"floor": None, "waiting": 1, "unread": True}
        return {"floor": found.get("floor"), "waiting": int(found.get("waiting") or 0)}
    return ask


__all__ = ["AUDIT", "CONTRACT", "ENDED_BELOW_IT", "EVERY_SECONDS", "FILE_NAME", "KEY", "OF", "RESTED", "RULE", "armed_from", "asked_from",
           "asker", "audit", "file_for", "floor_now", "floored", "keep", "moves_a_node", "of_policy", "read", "write"]
