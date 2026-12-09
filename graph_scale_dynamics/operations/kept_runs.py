from __future__ import annotations

import json

CONTRACT = "gsd-kept-runs-1"
TAKEN = ("done", "queued", "leased")
KEPT_HERE = ("done", "leased")
SAID = ("a seed a law already ran at a size in another campaign, the same chains as the push would run there (the "
        "same law, engine, seed, start multiplier, run policy and budget in work), is counted toward the push's three "
        "and never run again")


def chains_key(job_spec: dict | str | None) -> str | None:
    spec = json.loads(job_spec) if isinstance(job_spec, str) else (job_spec or {})
    if not spec or not spec.get("candidate_spec"):
        return None
    return json.dumps({"candidate_spec": spec["candidate_spec"], "engine_version": spec.get("engine_version"),
                       "execution": spec.get("execution") or {}, "record_points": spec.get("record_points")},
                      sort_keys=True)


def wanted_spec(campaign_spec: dict, law: str, candidate_spec: dict, n: int) -> dict:
    from graph_scale_dynamics.scheduling.job_creation import ENGINE_VERSION, initial_sweeps_multiplier, one_shot_policy
    execution = {"sweeps_multiplier": max(1, initial_sweeps_multiplier(campaign_spec, int(n)))}
    one_shot = one_shot_policy(campaign_spec, int(n), str(law), candidate_spec)
    if one_shot is not None:
        execution["one_shot"] = one_shot
    return {"candidate_spec": candidate_spec, "engine_version": ENGINE_VERSION, "execution": execution,
            "record_points": 240}


def wanted_key(campaign_spec: dict, law: str, candidate_spec: dict, n: int) -> str | None:
    return chains_key(wanted_spec(campaign_spec, law, candidate_spec, n))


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
    mine = KEPT_HERE if in_flight else TAKEN[:1]
    own = {(int(row["n"]), int(row["seed"])) for row in repo.conn.execute(
        "SELECT n, seed FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate' "
        f"AND status IN ({','.join('?' for _ in mine)}) AND seed IS NOT NULL",
        (str(campaign_id), str(law), *mine)).fetchall()}
    wanted: dict[int, str | None] = {}
    found: dict[int, dict[int, dict]] = {}
    for row in repo.conn.execute(
            "SELECT job_id, campaign_id, n, seed, status, spec_json FROM jobs WHERE candidate_id=? AND campaign_id<>? "
            f"AND kind='simulate' AND status IN ({marks}) AND seed IS NOT NULL "
            "ORDER BY n, seed, CASE status WHEN 'done' THEN 0 ELSE 1 END, campaign_id",
            (str(law), str(campaign_id), *statuses)).fetchall():
        n, seed = int(row["n"]), int(row["seed"])
        if (n, seed) in own or seed in found.get(n, {}):
            continue
        if n not in wanted:
            wanted[n] = wanted_key(campaign["spec"], str(law), candidate["spec"], n)
        if wanted[n] is None or chains_key(row["spec_json"]) != wanted[n]:
            continue
        found.setdefault(n, {})[seed] = {"job_id": str(row["job_id"]), "campaign": str(row["campaign_id"]),
                                         "seed": seed, "status": str(row["status"])}
    return {n: [found[n][seed] for seed in sorted(found[n])] for n in sorted(found)}


__all__ = ["CONTRACT", "KEPT_HERE", "SAID", "TAKEN", "chains_key", "elsewhere", "wanted_key", "wanted_spec"]
