from __future__ import annotations

import json
import time

from graph_scale_dynamics.db.control_documents import ControlDocument, study_mutation
from graph_scale_dynamics.scheduling.pressed import MARK

CONTRACT = "gsd-to-the-end-2"
FLAG = "to_the_end"
BY = "run on to its end"
BY_PRESS = f"{BY}, {MARK}"
SHARE, SHARES = 0.25, (0.0, 0.125, 0.25, 0.5, 1.0)
LOOKED_EVERY_SECONDS = 60.0
AS_LONG, MORE_WORK, NO_LENGTH = 2, 8, 2 ** 40
SAID = ("no chain is given up: a run that ended before its chain had settled goes on, on the same seed, until it has, or until it hits the degree cap. It goes on in rounds, each with eight times "
        "the work of the one before, and after a round it stands behind every chain that has had less, so one that takes days keeps no other waiting. What ends it is what is seen of it "
        "alone (`scaleflow/settled.py`). It is the same chain, only longer, and stands in place of the short one wherever the law is read, the dex too; the short one stays recorded. A chain "
        "goes on once no first run of the same start waits for it (a larger size takes its length from the smaller ones), seeds pressed for first, and no more than the share of the workers "
        "chosen here do so at a time")
AT_REST, AT_THE_CAP = '%"certified":true%', '%"run_ended":"mean_degree_cap"%'
CUT = """
WITH cut AS (
  SELECT s.candidate_id, s.n, s.start, s.seed, MIN(s.created_utc) AS since
  FROM seed_chains s GROUP BY s.candidate_id, s.n, s.start, s.seed
  HAVING NOT BOOL_OR(s.chains_json LIKE ?) AND NOT BOOL_OR(s.chains_json LIKE ?))
SELECT c.candidate_id AS law, c.n, c.start, c.seed, c.since, l.spec_json, r.work, r.pressed, r.runs
FROM cut c JOIN candidate_specs l ON l.candidate_id=c.candidate_id JOIN LATERAL (
  SELECT MAX((j.spec_json::jsonb #>> '{execution,one_shot,work_budget}')::numeric) AS work, BOOL_OR(COALESCE(j.requested_by,'') LIKE ?) AS pressed, COUNT(*) AS runs
  FROM seed_chains s JOIN jobs j ON j.job_id=s.job_id WHERE s.candidate_id=c.candidate_id AND s.n=c.n AND s.start=c.start AND s.seed=c.seed) r ON TRUE
WHERE NOT EXISTS (SELECT 1 FROM jobs j WHERE j.candidate_id=c.candidate_id AND j.start=c.start AND (c.n>=? OR j.n=c.n) AND j.kind='simulate' AND j.status IN ('queued','leased')
                  AND COALESCE(j.requested_by,'')<>?)
  AND NOT EXISTS (SELECT 1 FROM jobs j WHERE j.candidate_id=c.candidate_id AND j.n=c.n AND j.start=c.start AND j.seed=c.seed AND j.kind='simulate' AND j.requested_by=? AND j.status NOT IN ('cancelled','done'))
ORDER BY r.pressed DESC, r.work, c.n, c.since, c.candidate_id, c.start, c.seed
"""
_SEEN: dict[str, tuple[float, list[dict]]] = {}


def is_carried(job: dict | None) -> bool:
    return str((job or {}).get("requested_by") or "") == BY


def document(repo) -> dict:
    found = ControlDocument(repo, FLAG, default={}).read()
    return found if isinstance(found, dict) and found.get("contract") == CONTRACT else {"contract": CONTRACT, "share": SHARE}


def share_of(repo) -> float:
    return float(document(repo)["share"])


def at_once(repo, share: float | None = None) -> int:
    from graph_scale_dynamics.operations import push_ladder
    share = share_of(repo) if share is None else float(share)
    return max(1, int(share * push_ladder.workers(repo))) if share > 0 else 0


def _sizes_under_way(repo) -> dict[tuple[str, str], int]:
    return {(str(row["candidate_id"]), str(row["start"])): int(row["n"]) for row in repo.conn.execute(
        "SELECT candidate_id, start, n FROM jobs WHERE requested_by=? AND kind='simulate' AND status IN ('queued','leased')", (BY,)).fetchall()}


def _counts(repo) -> dict[str, int]:
    return {str(row["status"]): int(row["k"]) for row in repo.conn.execute(
        "SELECT status, COUNT(*) AS k FROM jobs WHERE requested_by=? AND kind='simulate' GROUP BY status", (BY,)).fetchall()}


def waiting(repo) -> list[str]:
    if getattr(repo, "conn", None) is None:
        return []
    found = repo.conn.execute("SELECT job_id FROM jobs WHERE requested_by=? AND kind='simulate' AND status='queued' ORDER BY priority, created_utc, job_id", (BY,))
    fetch = getattr(found, "fetchall", None)
    return [str(row["job_id"]) for row in fetch()] if callable(fetch) else []


def floors_from(repo) -> int:
    from graph_scale_dynamics.scheduling import run_length_floor
    return min((size for row in repo.all_campaigns() if (size := run_length_floor.armed_from(row.get("spec"))) is not None), default=NO_LENGTH)


def owed(repo) -> list[dict]:
    from graph_scale_dynamics.scheduling import pressed
    return [dict(row) for row in repo.conn.execute(CUT, (AT_REST, AT_THE_CAP, f"%{pressed.MARK}%", floors_from(repo), BY, BY)).fetchall()]


def _owed_lately(repo, clock) -> list[dict]:
    now, held = clock(), _SEEN.get(CONTRACT)
    if held is None or now - held[0] >= LOOKED_EVERY_SECONDS:
        held = _SEEN[CONTRACT] = (now, owed(repo))
        _note(repo, owed=len(held[1]))
    return held[1]


def _note(repo, **what) -> dict:
    held = dict(document(repo), **what)
    ControlDocument(repo, FLAG).write(held, sort_keys=True)
    return held


def reached(repo, row: dict, sweeps: int) -> int:
    from graph_scale_dynamics.scheduling.run_length_floor import moves_a_node
    ran = [moves_a_node(held["chains_json"], int(row["n"])) or 0.0 for held in repo.conn.execute(
        "SELECT chains_json FROM seed_chains WHERE candidate_id=? AND n=? AND start=? AND seed=?", (row["law"], int(row["n"]), row["start"], int(row["seed"]))).fetchall()]
    return max(1, int(max(ran, default=0.0) // max(1, int(sweeps))))


def one_shot(campaign_spec: dict, n: int, law: str, spec: dict, *, ran: int = 0, cooling: dict | None = None) -> dict:
    from graph_scale_dynamics.scaleflow import settled
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    from graph_scale_dynamics.services.worker import cooled
    return cooled.with_cooling(dict(one_shot_policy(campaign_spec, n, law, spec), max_sweeps_multiplier=NO_LENGTH, **{settled.KEY: settled.CONTRACT},
                                    **({"min_sweeps_multiplier": AS_LONG * int(ran)} if ran else {})), cooling, spec)


def _ask(repo, campaign: str, store, row: dict) -> int:
    from graph_scale_dynamics.operations import push_ladder
    from graph_scale_dynamics.scaleflow import settled
    from graph_scale_dynamics.scheduling.job_labels import LONGER_STAGE
    from graph_scale_dynamics.scheduling.limits import work_budget
    from graph_scale_dynamics.services.worker import cooled
    law, n, spec = str(row["law"]), int(row["n"]), json.loads(row["spec_json"])
    push_ladder._held(repo, campaign, law, spec, operator=True)
    ran, cooling = reached(repo, row, int((spec.get("dynamics") or {}).get("sweeps") or 1)), cooled.of_the_run(repo, law, n, str(row["start"]), int(row["seed"]))
    carried = {"stage_prefix": f"{LONGER_STAGE}_r{int(row['runs'])}", "sweeps_multiplier": max(1, ran // 2 ** settled.DOUBLINGS, cooled.first_look(cooling, spec)),
               "execution_overrides": {"one_shot": one_shot(store.spec, n, law, spec, ran=ran, cooling=cooling)}}
    return int(store.enqueue_seeds(campaign, law, n, seeds=1, queue_order=0, named=[int(row["seed"])], starts=[str(row["start"])], by=BY,
                                   budget_scale=max(1.0, MORE_WORK * float(row["work"]) / work_budget(store.spec, n)), carried=carried) or 0)


@study_mutation
def finish(repo, *, law: str, n: int, start: str, seed: int) -> int:
    from graph_scale_dynamics.operations import focus, push_ladder
    from graph_scale_dynamics.scheduling import one_run
    from graph_scale_dynamics.scheduling.job_labels import LONGER_STAGE
    from graph_scale_dynamics.services.worker import cooled
    state = focus.load(repo)
    held = repo.conn.execute("SELECT spec_json FROM candidate_specs WHERE candidate_id=?", (str(law),)).fetchone()
    if state is None or held is None or repo.conn.execute(
            "SELECT 1 FROM jobs WHERE candidate_id=? AND n=? AND start=? AND seed=? AND kind='simulate' AND status IN ('queued','leased')", (str(law), int(n), str(start), int(seed))).fetchone():
        return 0
    row, spec = {"law": str(law), "n": int(n), "start": str(start), "seed": int(seed)}, json.loads(held["spec_json"])
    runs = int(repo.conn.execute("SELECT COUNT(*) AS k FROM seed_chains WHERE candidate_id=? AND n=? AND start=? AND seed=?", (str(law), int(n), str(start), int(seed))).fetchone()["k"])
    campaign = push_ladder.campaign(repo, state)
    focus.save(repo, state)
    push_ladder._held(repo, campaign, str(law), spec, operator=True)
    store = push_ladder._store(repo, campaign)
    ran, cooling = reached(repo, row, int((spec.get("dynamics") or {}).get("sweeps") or 1)), cooled.of_the_run(repo, str(law), int(n), str(start), int(seed))
    return int(store.enqueue_seeds(campaign, str(law), int(n), seeds=1, queue_order=0, named=[int(seed)], starts=[str(start)], by=BY_PRESS, carried={
        "stage_prefix": f"{LONGER_STAGE}_r{runs}", "sweeps_multiplier": cooled.first_look(cooling, spec),
        "execution_overrides": {"one_shot": dict(one_shot(store.spec, int(n), str(law), spec, ran=ran, cooling=cooling), work_budget=one_run.NO_LIMIT)}}) or 0)


@study_mutation
def tick(repo, *, clock=time.monotonic) -> dict | None:
    from graph_scale_dynamics.operations import focus, push_ladder
    state, most = focus.load(repo), at_once(repo)
    if state is None or most <= 0:
        return None
    counts = _counts(repo)
    room = most - counts.get("queued", 0) - counts.get("leased", 0)
    if room <= 0:
        return None
    behind = _owed_lately(repo, clock)
    if not behind:
        return None
    campaign = push_ladder.campaign(repo, state)
    focus.save(repo, state)
    store, made, size = push_ladder._store(repo, campaign), 0, _sizes_under_way(repo)
    for row in list(behind):
        if made >= room:
            break
        if size.setdefault((str(row["law"]), str(row["start"])), int(row["n"])) == int(row["n"]):
            behind.remove(row)
            made += _ask(repo, campaign, store, row)
    _note(repo, owed=len(behind))
    return {"asked": made, "waiting": len(behind)} if made else None


@study_mutation
def press(repo, share) -> dict:
    from graph_scale_dynamics.domain.model import utc_now
    if isinstance(share, bool) or not isinstance(share, (int, float)) or not 0.0 <= float(share) <= 1.0:
        raise ValueError("the share of the workers that carry runs on to their end is a number from 0 to 1")
    _note(repo, share=float(share), chosen_utc=utc_now())
    let_go = 0
    if not share:
        let_go = int(repo.conn.execute("UPDATE jobs SET status='cancelled',updated_utc=?,error=COALESCE(error,?) WHERE requested_by=? AND kind='simulate' AND status='queued'",
                                       (utc_now(), "carrying runs on to their end was turned off", BY)).rowcount or 0)
    return dict(reading(repo), let_go=let_go)


def ended(repo) -> dict[str, int]:
    row = repo.conn.execute(
        "SELECT COUNT(*) AS chains, COUNT(*) FILTER (WHERE rest) AS rest, COUNT(*) FILTER (WHERE cap AND NOT rest) AS cap, COALESCE(SUM(rounds),0) AS rounds FROM ("
        "SELECT BOOL_OR(s.chains_json LIKE ?) AS rest, BOOL_OR(s.chains_json LIKE ?) AS cap, COUNT(*) AS rounds FROM jobs j JOIN seed_chains s ON s.job_id=j.job_id "
        "WHERE j.requested_by=? AND j.kind='simulate' AND j.status='done' GROUP BY s.candidate_id, s.n, s.start, s.seed) carried", (AT_REST, AT_THE_CAP, BY)).fetchone()
    chains, rest, cap = (int(row[key] or 0) for key in ("chains", "rest", "cap"))
    return {"chains": chains, "at_rest": rest, "at_the_cap": cap, "not_yet": chains - rest - cap, "rounds": int(row["rounds"] or 0)}


def reading(repo) -> dict:
    from graph_scale_dynamics.scheduling import longer_runs
    held, counts = document(repo), _counts(repo)
    share, long_runs = float(held["share"]), longer_runs.reading(repo)
    return {"contract": CONTRACT, "said": SAID, "share": share, "shares": list(SHARES), "at_once": at_once(repo, share), "running": counts.get("leased", 0),
            "queued": counts.get("queued", 0), "failed": counts.get("failed", 0), "owed": int(held.get("owed") or 0), "ended": ended(repo), **({"long": long_runs} if long_runs else {})}


def words(found: dict) -> str:
    done, long_runs = found["ended"], found.get("long")
    if long_runs:
        return f"every seed is one run to its end: {long_runs['running']} long ones running, at most {long_runs['most']} while others wait, {long_runs['waiting']} waiting for their turn"
    return (f"{found['running']} running, {found['queued'] + found['owed']} waiting, at most {found['at_once']} at once; {done['chains']} chains carried on so far in {done['rounds']} rounds: "
            f"{done['at_rest']} have settled, {done['at_the_cap']} hit the degree cap, {done['not_yet']} go on in a later round")


def command(repo, share: float | None) -> tuple[int, str]:
    try:
        found = reading(repo) if share is None else press(repo, share)
    except ValueError as exc:
        return 2, f"refused: {exc}"
    return 0, f"share of the workers: {found['share']:g}\n{words(found)}"


__all__ = ["BY", "BY_PRESS", "CONTRACT", "FLAG", "SAID", "SHARE", "SHARES", "at_once", "command", "document", "ended", "finish", "is_carried", "one_shot", "owed", "press", "reached", "reading", "share_of", "tick", "waiting", "words"]
