from __future__ import annotations

import json

from graph_scale_dynamics.db.repo import heartbeat_interval_seconds
from graph_scale_dynamics.domain.cadence import ticks
from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.observability import live_panel
from graph_scale_dynamics.scheduling import rung_eta

ALIVE_WITHIN_SECONDS = 2 * heartbeat_interval_seconds() + ticks(1)
FILM_FIELDS = ("attempt", "n", "start", "seed", "started_utc", "left", "expected")
LIMITS_FIELDS = ("attempt", "n", "start", "seed", "phase", "runs", "share", "started_utc")


def committing_jobs(repo) -> dict[str, str]:
    found = {}
    for row in repo.conn.execute("SELECT service,sampled_utc,detail_json FROM service_heartbeats WHERE detail_json LIKE ?",
                                 ('%"phase": "committing"%',)):
        if live_panel.age_seconds(row["sampled_utc"]) > ALIVE_WITHIN_SECONDS:
            continue
        try:
            detail = json.loads(row["detail_json"] or "{}")
        except (TypeError, ValueError):
            continue
        if detail.get("phase") == "committing" and detail.get("job"):
            found[str(row["service"])] = str(detail["job"])
    return found


def phase_of(job: dict, committing: dict | None) -> dict:
    return {"phase": "committing"} if committing and committing.get(str(job.get("lease_owner"))) == str(job.get("job_id")) else {}


def run_of(job: dict) -> dict:
    return {"n": int(job["n"]), "start": job["start"], "seed": None if job["sealed"] else job["seed"], "sealed": bool(job["sealed"])}


def _running(job: dict, base: set, spec: dict, samples: dict, own: dict, medians: dict, committing: dict) -> dict:
    started = job.get("started_utc") or job.get("updated_utc")
    lane, age = live_panel.lane_and_budget(job, base), live_panel.age_seconds(started)
    ran = age + float(lane.get("resumed_seconds") or 0.0)
    return {**run_of(job), "job_id": str(job["job_id"]), "owner": job["lease_owner"], "stage": str(job.get("stage") or ""), **lane, **phase_of(job, committing),
            "started_utc": started, "since_s": round(age, 1), "elapsed_s": round(ran, 1),
            "eta": rung_eta.estimate_for_job(samples, spec, job, ran, own_by_rung=own, population_median_by_rung=medians)}


def _at_work(repo, films: list[dict]) -> dict[str, list[str]]:
    now, out = utc_now(), {}
    for row in repo.conn.execute(
            "SELECT campaign_id,candidate_id FROM jobs WHERE status='leased' AND kind='simulate' "
            "UNION SELECT campaign_id,candidate_id FROM analysis_queue WHERE status='leased' AND lease_expires_utc>=? "
            "UNION SELECT campaign_id,candidate_id FROM candidate_evidence_rebuilds WHERE status='leased' AND lease_expires_utc>=? "
            "ORDER BY campaign_id,candidate_id", (now, now)):
        out.setdefault(str(row["campaign_id"]), []).append(str(row["candidate_id"]))
    for film in films:
        held = out.setdefault(str(film["campaign"]), [])
        if str(film["law"]) not in held:
            held.append(str(film["law"]))
    return out


def _probing(repo, campaign_id: str, marks: str, laws: list[str], base: set) -> dict[str, list[dict]]:
    now, out = utc_now(), {}
    for row in repo.conn.execute(
            f"SELECT candidate_id,n,start,seed,status,updated_utc FROM analysis_queue WHERE campaign_id=? AND candidate_id IN ({marks}) "
            "AND status='leased' AND lease_expires_utc>=?", (campaign_id, *laws, now)):
        out.setdefault(str(row["candidate_id"]), []).extend(live_panel.probe_rows([dict(row)], base))
    for row in repo.conn.execute(
            f"SELECT candidate_id,updated_utc FROM candidate_evidence_rebuilds WHERE campaign_id=? AND candidate_id IN ({marks}) "
            "AND status='leased' AND lease_expires_utc>=?", (campaign_id, *laws, now)):
        out.setdefault(str(row["candidate_id"]), []).append({"n": None, "start": None, "seed": None, "joins": True, "started_utc": row["updated_utc"],
                                                             "since_s": round(live_panel.age_seconds(row["updated_utc"]), 1)})
    return out


def _of_a_campaign(repo, campaign_id: str, laws: list[str], committing: dict) -> list[dict]:
    spec = (repo.campaign(campaign_id) or {}).get("spec") or {}
    base = live_panel.base_sizes_set(spec, [int(n) for n in spec.get("ladder") or []])
    marks = ",".join("?" for _ in laws)
    timing, probing = repo.dashboard_live_candidate_timing(campaign_id, laws), _probing(repo, campaign_id, marks, laws, base)
    samples, medians = repo.rung_attempt_durations(campaign_id), rung_eta.population_median_by_rung(timing["seconds_a_seed"])
    out = []
    for row in repo.conn.execute(
            f"SELECT candidate_id,spec_json,state FROM candidates WHERE campaign_id=? AND candidate_id IN ({marks}) ORDER BY candidate_id",
            (campaign_id, *laws)):
        law, terms = str(row["candidate_id"]), (json.loads(row["spec_json"]) or {}).get("terms") or []
        out.append({"campaign_id": campaign_id, "candidate_id": law, "state": row["state"], "terms": terms,
                    "running": [_running(job, base, spec, samples, timing["seconds_a_seed"].get((law, str(job["start"]))) or {}, medians, committing)
                                for job in timing["current_by_candidate"].get(law) or [] if job["status"] == "leased"],
                    "probing": probing.get(law) or [], "filming": [], "limits": [],
                    "rungs": [{"n": n, "elapsed_s": round(spent["seconds"], 1), "runs": spent["runs"]}
                              for (of, n), spent in sorted(timing["rungs"].items()) if of == law],
                    "compute_seconds": round(timing["compute_by_candidate"].get(law, 0.0), 1)})
    return out


def _pushed_as(repo, rows: list[dict]) -> None:
    from graph_scale_dynamics.operations import focus, push, push_ladder
    pushes = {cid: push_ladder.is_push((repo.campaign(cid) or {}).get("spec")) for cid in {row["campaign_id"] for row in rows}}
    if not any(pushes.values()):
        return
    state = focus.load(repo)
    for row in rows:
        home = push.home_of(state, row["candidate_id"]) if pushes[row["campaign_id"]] else None
        if home:
            row["pushed_as"] = home


def laws(repo, making: list[dict] | None = None) -> list[dict]:
    from graph_scale_dynamics.operations import films as F
    committing, films = committing_jobs(repo), [film for film in making or [] if film.get("status") == F.RUNNING]
    rows = [row for campaign_id, at_work in _at_work(repo, films).items() for row in _of_a_campaign(repo, campaign_id, at_work, committing)]
    for film in films:
        limits = film.get("kind") == "limits"
        next(row for row in rows if (row["campaign_id"], row["candidate_id"]) == (str(film["campaign"]), str(film["law"])))["limits" if limits else "filming"].append(
            {name: film.get(name) for name in (LIMITS_FIELDS if limits else FILM_FIELDS)} | {"since_s": round(live_panel.age_seconds(film.get("started_utc")), 1)})
    _pushed_as(repo, rows)
    return rows


__all__ = ["ALIVE_WITHIN_SECONDS", "committing_jobs", "laws", "phase_of", "run_of"]
