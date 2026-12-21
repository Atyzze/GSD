from __future__ import annotations

import json

CONTRACT = "gsd-kept-runs-1"
TAKEN = ("done", "queued", "leased")
KEPT_HERE = ("done", "leased")
SAID = ("a start's seed a law already ran at a size in another campaign, the same chain as the push would run there (the "
        "same law, engine, seed, start multiplier, run policy and budget in work), is counted toward the push's three "
        "and never run again")


def chains_key(job_spec: dict | str | None) -> str | None:
    spec = json.loads(job_spec) if isinstance(job_spec, str) else (job_spec or {})
    if not spec or not spec.get("candidate_spec"):
        return None
    return json.dumps({"candidate_spec": spec["candidate_spec"], "engine_version": spec.get("engine_version"),
                       "execution": spec.get("execution") or {}, "record_points": spec.get("record_points")},
                      sort_keys=True)


def wanted_spec(campaign_spec: dict, law: str, candidate_spec: dict, n: int, start: str = "empty") -> dict:
    from graph_scale_dynamics.scheduling.job_creation import (ENGINE_VERSION, initial_sweeps_multiplier, of_one_start,
                                                              one_shot_policy)
    return {"candidate_spec": candidate_spec, "engine_version": ENGINE_VERSION, "record_points": 240,
            "execution": {"sweeps_multiplier": max(1, initial_sweeps_multiplier(campaign_spec, int(n))),
                          "one_shot": of_one_start(one_shot_policy(campaign_spec, int(n), str(law), candidate_spec), start)}}


def wanted_key(campaign_spec: dict, law: str, candidate_spec: dict, n: int, start: str = "empty") -> str | None:
    return chains_key(wanted_spec(campaign_spec, law, candidate_spec, n, start))


def elsewhere(repo, campaign_id: str, law: str, *, in_flight: bool = False) -> dict[int, list[dict]]:
    campaign_of, candidate_of = getattr(repo, "campaign", None), getattr(repo, "candidate", None)
    if not callable(campaign_of) or not callable(candidate_of):
        return {}
    campaign = campaign_of(str(campaign_id)) or {}
    candidate = candidate_of(str(law), str(campaign_id)) or {}
    if not campaign.get("spec") or not isinstance(candidate.get("spec"), dict):
        return {}
    statuses = TAKEN if in_flight else TAKEN[:1]
    marks = ",".join("?" for _ in statuses)
    reach = served(repo) if in_flight else None
    mine = KEPT_HERE if in_flight else TAKEN[:1]
    own = {(int(row["n"]), int(row["seed"]), str(row["start"])) for row in repo.conn.execute(
        "SELECT n, seed, start FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate' "
        f"AND status IN ({','.join('?' for _ in mine)}) AND seed IS NOT NULL",
        (str(campaign_id), str(law), *mine)).fetchall()}
    wanted: dict[tuple[int, str], str | None] = {}
    found: dict[int, dict[tuple[int, str], dict]] = {}
    for row in repo.conn.execute(
            "SELECT job_id, campaign_id, n, seed, start, status, spec_json FROM jobs WHERE candidate_id=? AND campaign_id<>? "
            f"AND kind='simulate' AND status IN ({marks}) AND seed IS NOT NULL "
            "ORDER BY n, seed, start, CASE status WHEN 'done' THEN 0 ELSE 1 END, campaign_id",
            (str(law), str(campaign_id), *statuses)).fetchall():
        n, seed, start = int(row["n"]), int(row["seed"]), str(row["start"])
        if (n, seed, start) in own or (seed, start) in found.get(n, {}):
            continue
        if reach is not None and str(row["status"]) == "queued" and str(row["campaign_id"]) not in reach:
            continue
        if (n, start) not in wanted:
            wanted[n, start] = wanted_key(campaign["spec"], str(law), candidate["spec"], n, start)
        if wanted[n, start] is None or chains_key(row["spec_json"]) != wanted[n, start]:
            continue
        found.setdefault(n, {})[seed, start] = {"job_id": str(row["job_id"]), "campaign": str(row["campaign_id"]),
                                                "seed": seed, "start": start, "status": str(row["status"])}
    return {n: [found[n][key] for key in sorted(found[n])] for n in sorted(found)}


KEPT, KEPT_FROM = "kept", "kept_from"
SWEEP_SECONDS, SWEEP_MOST = 60.0, 2000
TWIN_WAIT_SECONDS, TWIN_QUEUED_MOST_SECONDS = 600, 7200
IN_FLIGHT, UNMEASURED = ("queued", "leased"), "done, not yet measured"
RULE = ("a seed is run once whichever campaign asks: a run of the same law, size, seed and replicate with the same "
        "chains (law, engine, seed, start multiplier, run policy and budget in work) done and measured in another "
        "campaign is written into the campaign that asks as its own, its chains and its measurement with it, and "
        "never run again; a run asked for while its twin is still queued or running is kept once the twin is "
        "measured, if no worker has taken it by then; until then it waits while its twin runs or is measured, and of two "
        "twins only queued the one the fleet's order serves later waits, for at most two hours; a twin only queued in a "
        "campaign the fleet's mode serves no run of is never waited for: the campaign that asks runs the seed, and "
        "the twin is kept from it once it is measured")
_SWEPT: dict[str, float] = {}


def _version() -> str:
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    return ANALYSIS_VERSION


def _measured(repo, job_id: str, version: str) -> bool:
    return repo.conn.execute(
        "SELECT 1 FROM jobs j JOIN measurements m ON m.campaign_id=j.campaign_id AND m.input_artifact=j.result_artifact "
        "WHERE j.job_id=? AND j.status='done' AND m.analysis_version=? LIMIT 1", (str(job_id), str(version))
    ).fetchone() is not None


def twins(repo, campaign_id: str, law: str, n: int, seed: int, replicate: int, spec: dict | str | None) -> list[str]:
    if not callable(getattr(repo, "keep_job", None)) or getattr(repo, "conn", None) is None:
        return []
    key = chains_key(spec)
    if key is None:
        return []
    found = []
    for row in repo.conn.execute(
            "SELECT j.job_id, j.spec_json FROM seed_chains s JOIN jobs j ON j.job_id=s.job_id "
            "WHERE s.candidate_id=? AND s.n=? AND s.seed=? AND s.replicate=? AND s.campaign_id<>? "
            "AND j.status='done' ORDER BY s.created_utc, s.job_id",
            (str(law), int(n), int(seed), int(replicate), str(campaign_id))).fetchall():
        if chains_key(row["spec_json"]) == key:
            found.append(str(row["job_id"]))
    return found


def _stamp(seconds: float) -> str:
    import time
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(seconds))


def in_flight(repo, campaign_id: str, law: str, n: int, seed: int, replicate: int,
              spec: dict | str | None) -> dict | None:
    if not callable(getattr(repo, "wait_for_twin", None)) or getattr(repo, "conn", None) is None:
        return None
    key = chains_key(spec)
    if key is None:
        return None
    others = [str(row["campaign_id"]) for row in repo.conn.execute(
        "SELECT campaign_id FROM campaigns WHERE campaign_id<>?", (str(campaign_id),)).fetchall()]
    if not others:
        return None
    version, found = _version(), None
    for row in repo.conn.execute(
            "SELECT job_id, campaign_id, status, spec_json, created_utc FROM jobs "
            f"WHERE campaign_id IN ({','.join('?' for _ in others)}) "
            "AND candidate_id=? AND kind='simulate' AND n=? AND seed=? AND replicate=? "
            "AND status IN ('queued','leased','done') ORDER BY created_utc, job_id",
            (*others, str(law), int(n), int(seed), int(replicate))).fetchall():
        if chains_key(row["spec_json"]) != key:
            continue
        twin = {"job_id": str(row["job_id"]), "campaign_id": str(row["campaign_id"]), "status": str(row["status"]),
                "created_utc": str(row["created_utc"] or "")}
        if twin["status"] == "done":
            if not _measured(repo, twin["job_id"], version):
                return dict(twin, status=UNMEASURED)
            continue
        if twin["status"] == "leased":
            return twin
        found = found or twin
    return found


def order_of(repo) -> dict[str, int]:
    from graph_scale_dynamics.operations import modes
    return {str(campaign): place for place, campaign in enumerate((modes.here(repo) or {}).get("campaigns") or [])}


def served(repo) -> set[str] | None:
    order = order_of(repo)
    return set(order) if order else None


def served_first(order: dict[str, int], twin: dict, campaign_id: str, created_utc: str) -> bool:
    last = len(order)
    return ((order.get(str(twin["campaign_id"]), last), str(twin.get("created_utc") or ""), twin["job_id"])
            <= (order.get(str(campaign_id), last), str(created_utc or ""), "~"))


def waits(repo, twin: dict | None, campaign_id: str, created_utc: str, order: dict[str, int] | None = None) -> bool:
    if twin is None:
        return False
    if twin["status"] in ("leased", UNMEASURED):
        return True
    return served_first(order_of(repo) if order is None else order, twin, campaign_id, created_utc)


def wait(repo, job_id: str, *, now: float | None = None) -> bool:
    import time
    clock = time.time() if now is None else float(now)
    return bool(repo.wait_for_twin(str(job_id), _stamp(clock + TWIN_WAIT_SECONDS)))


def asked(repo, job_id: str, campaign_id: str, law: str, n: int, seed: int, replicate: int, spec: dict) -> str | None:
    import time
    twin = in_flight(repo, campaign_id, law, n, seed, replicate, spec)
    if twin is None:
        return None
    if waits(repo, twin, campaign_id, _stamp(time.time() + 1)):
        return str(job_id) if wait(repo, job_id) else None
    return twin["job_id"] if wait(repo, twin["job_id"]) else None


def keep(repo, *, job_id: str, campaign_id: str, law: str, stage: str, n: int, seed: int, replicate: int,
         spec: dict, priority: int, requested_by: str | None, start: str = "empty") -> str | None:
    version = _version()
    for twin in twins(repo, campaign_id, law, n, seed, replicate, spec):
        if not _measured(repo, twin, version):
            continue
        if repo.keep_job(job_id=str(job_id), campaign_id=str(campaign_id), candidate_id=str(law), stage=str(stage),
                         n=int(n), seed=int(seed), start=str(start), replicate=int(replicate), spec=dict(spec), priority=int(priority),
                         requested_by=requested_by, twin_job=twin, analysis_version=version):
            return twin
    return None


def sweep(repo, *, now: float | None = None, force: bool = False) -> dict | None:
    import time
    if getattr(repo, "conn", None) is None or not callable(getattr(repo, "keep_job", None)):
        return None
    clock = time.monotonic() if now is None else float(now)
    place = str(getattr(repo, "db_target", "") or id(repo))
    if not force and clock - _SWEPT.get(place, -1e18) < SWEEP_SECONDS:
        return None
    _SWEPT[place] = clock
    kept, looked, held = 0, set(), set()
    for row in repo.conn.execute(
            "SELECT q.job_id, q.campaign_id, q.candidate_id, q.stage, q.n, q.seed, q.start, q.replicate, q.spec_json, "
            "q.priority, q.requested_by FROM jobs q WHERE q.kind='simulate' AND q.status='queued' AND EXISTS ("
            "SELECT 1 FROM seed_chains s WHERE s.candidate_id=q.candidate_id AND s.n=q.n AND s.seed=q.seed AND s.start=q.start "
            "AND s.replicate=q.replicate AND s.campaign_id<>q.campaign_id) ORDER BY q.priority, q.created_utc LIMIT ?",
            (SWEEP_MOST,)).fetchall():
        if str(row["job_id"]) in looked:
            continue
        looked.add(str(row["job_id"]))
        if keep(repo, job_id=str(row["job_id"]), campaign_id=str(row["campaign_id"]), law=str(row["candidate_id"]),
                stage=str(row["stage"]), n=int(row["n"]), seed=int(row["seed"]), start=str(row["start"]),
                replicate=int(row["replicate"] or 0), spec=json.loads(row["spec_json"] or "{}"), priority=int(row["priority"] or 0),
                requested_by=row["requested_by"]):
            kept += 1
            held.add(str(row["job_id"]))
    waited, wall, order = 0, time.time(), order_of(repo)
    for row in repo.conn.execute(
            "SELECT q.job_id, q.campaign_id, q.candidate_id, q.n, q.seed, q.replicate, q.spec_json, q.created_utc "
            "FROM jobs q WHERE q.kind='simulate' AND q.status='queued' AND (q.next_attempt_utc IS NULL OR "
            "(q.next_attempt_utc>? AND q.next_attempt_utc<=?)) AND (EXISTS (SELECT 1 FROM jobs t WHERE "
            "t.kind='simulate' AND t.status IN ('queued','leased') AND t.candidate_id=q.candidate_id "
            "AND t.n=q.n AND t.seed=q.seed AND t.start=q.start AND t.replicate=q.replicate AND t.campaign_id<>q.campaign_id "
            "AND t.stage=q.stage) OR EXISTS (SELECT 1 FROM analysis_queue a WHERE a.status IN ('queued','leased') "
            "AND a.candidate_id=q.candidate_id AND a.n=q.n AND a.seed=q.seed AND a.start=q.start AND a.campaign_id<>q.campaign_id)) "
            "ORDER BY q.priority, q.created_utc LIMIT ?",
            (_stamp(wall), _stamp(wall + TWIN_WAIT_SECONDS), SWEEP_MOST)).fetchall():
        if str(row["job_id"]) in held:
            continue
        twin = in_flight(repo, str(row["campaign_id"]), str(row["candidate_id"]), int(row["n"]), int(row["seed"]),
                         int(row["replicate"] or 0), row["spec_json"])
        young = str(row["created_utc"] or "") >= _stamp(wall - TWIN_QUEUED_MOST_SECONDS)
        if twin is not None and (twin["status"] != "queued" or young) and waits(
                repo, twin, str(row["campaign_id"]), str(row["created_utc"] or ""), order):
            waited += 1 if wait(repo, str(row["job_id"]), now=wall) else 0
    return {"looked": len(looked), "kept": kept, "waiting": waited}


def runs_of(repo, *, law: str | None = None) -> list[dict]:
    where, values = ("AND j.candidate_id=? ", (str(law),)) if law else ("", ())
    out: dict[tuple, dict] = {}
    for row in repo.conn.execute(
            "SELECT j.job_id, j.campaign_id, j.candidate_id, j.n, j.seed, j.start, j.replicate, j.spec_json, "
            "(SELECT COUNT(*) FROM attempts a WHERE a.job_id=j.job_id AND a.exit_code=0) AS ran "
            f"FROM jobs j WHERE j.kind='simulate' AND j.status='done' {where}ORDER BY j.created_utc, j.job_id",
            values).fetchall():
        key = (str(row["candidate_id"]), int(row["n"]), int(row["seed"]), int(row["replicate"] or 0),
               chains_key(row["spec_json"]))
        held = out.setdefault(key, {"law": key[0], "n": key[1], "seed": key[2], "replicate": key[3], "start": str(row["start"]), "jobs": 0,
                                    "runs": 0, "kept": 0, "campaigns": []})
        held["jobs"] += 1
        held["runs"] += 1 if int(row["ran"] or 0) else 0
        held["kept"] += 1 if KEPT_FROM in json.loads(row["spec_json"] or "{}") else 0
        if str(row["campaign_id"]) not in held["campaigns"]:
            held["campaigns"].append(str(row["campaign_id"]))
    return list(out.values())


__all__ = ["CONTRACT", "IN_FLIGHT", "KEPT", "KEPT_FROM", "KEPT_HERE", "RULE", "SAID", "SWEEP_MOST", "SWEEP_SECONDS",
           "TAKEN", "TWIN_QUEUED_MOST_SECONDS", "TWIN_WAIT_SECONDS", "UNMEASURED", "chains_key", "elsewhere",
           "asked", "in_flight", "keep", "order_of", "runs_of", "served", "served_first", "sweep", "twins", "wait", "waits",
           "wanted_key", "wanted_spec"]
