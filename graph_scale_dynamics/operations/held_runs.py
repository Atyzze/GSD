from __future__ import annotations

from graph_scale_dynamics.db.control_documents import ControlDocument, mutation_lock
from graph_scale_dynamics.db.lane_yield import ENDED_REASON, HELD_FLAG, ended_by_hand, held_runs
from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-held-runs-1"
WAITS, RUNS_NOW, PAUSED, SAVING, ENDED, OVER = "waiting", "running", "paused", "saving", "ended", "over"
UNFINISHED = ("queued", "leased")


def _run(repo, job_id: str) -> dict:
    row = repo.conn.execute("SELECT job_id, candidate_id, n, start, seed, status, error, priority FROM jobs WHERE job_id=? AND kind='simulate'",
                            (str(job_id or ""),)).fetchone()
    if row is None:
        raise ValueError(f"no run {str(job_id or '')!r} in this folder")
    return dict(row)


def _named(run: dict) -> str:
    return f"the run of {str(run['candidate_id'])[:12]} at N={int(run['n']):,} from {run['start']}, seed {run['seed']}"


def _state(run: dict, held: dict) -> str:
    status = str(run["status"])
    if status not in UNFINISHED:
        return ENDED if status == "cancelled" and run["error"] == ENDED_REASON else OVER
    if str(run["job_id"]) in held:
        return SAVING if status == "leased" else PAUSED
    return RUNS_NOW if status == "leased" else WAITS


def state_of(repo, job_id: str) -> str:
    return _state(_run(repo, job_id), held_runs(repo))


def paused(repo) -> dict[str, str]:
    return held_runs(repo)


def _still_unfinished(repo, held: dict[str, str]) -> dict[str, str]:
    if not held:
        return {}
    kept = {str(row["job_id"]) for row in repo.conn.execute(
        f"SELECT job_id FROM jobs WHERE status IN ('queued','leased') AND job_id IN ({','.join('?' for _ in held)})", tuple(held)).fetchall()}
    return {job: since for job, since in held.items() if job in kept}


def _write(repo, held: dict[str, str]) -> None:
    ControlDocument(repo, HELD_FLAG).write({"contract": CONTRACT, "runs": held}, sort_keys=True)


def _answer(run: dict, said: str, state: str, changed: bool) -> dict:
    return {"said": said, "job_id": str(run["job_id"]), "state": state, "changed": changed}


def pause(repo, job_id: str) -> dict:
    with mutation_lock(repo, HELD_FLAG):
        run, held = _run(repo, job_id), held_runs(repo)
        state = _state(run, held)
        if state in (ENDED, OVER):
            return _answer(run, f"{_named(run)} is over: there is nothing to pause", state, False)
        if state in (PAUSED, SAVING):
            return _answer(run, f"{_named(run)} is paused already", state, False)
        _write(repo, {**_still_unfinished(repo, held), str(run["job_id"]): utc_now()})
        if repo.put_away(run["job_id"]):
            return _answer(run, f"{_named(run)} is paused: no worker takes it until you let it go on", PAUSED, True)
        return _answer(run, f"{_named(run)} is paused: it saves where it stands and gives its worker up within seconds; "
                            "it goes on from that very move when you say so", SAVING, True)


def go_on(repo, job_id: str) -> dict:
    with mutation_lock(repo, HELD_FLAG):
        run, held = _run(repo, job_id), held_runs(repo)
        state = _state(run, held)
        if state == OVER:
            return _answer(run, f"{_named(run)} is over: there is nothing to go on with", state, False)
        if state in (WAITS, RUNS_NOW):
            return _answer(run, f"{_named(run)} is not paused: it is {state}", state, False)
        held.pop(str(run["job_id"]), None)
        _write(repo, _still_unfinished(repo, held))
        if state == ENDED:
            repo.requeue_cancelled_job(str(run["job_id"]), int(run["priority"]))
            return _answer(run, f"{_named(run)} is taken up again: it goes on from what was saved of it when its turn comes", WAITS, True)
        repo.bring_back(run["job_id"])
        return _answer(run, f"{_named(run)} goes on from where it was saved, as soon as its turn comes", WAITS, True)


def end(repo, job_id: str) -> dict:
    with mutation_lock(repo, HELD_FLAG):
        run, held = _run(repo, job_id), held_runs(repo)
        state = _state(run, held)
        if state in (ENDED, OVER):
            return _answer(run, f"{_named(run)} is over already", state, False)
        ended = repo.end_run(run["job_id"], reason=ENDED_REASON)
        held.pop(str(run["job_id"]), None)
        _write(repo, _still_unfinished(repo, held))
        if not ended:
            return _answer(run, f"{_named(run)} came to its end by itself just now", OVER, False)
        return _answer(run, f"{_named(run)} is ended: it is recorded nowhere, its place is free"
                            + (" within seconds" if state in (RUNS_NOW, SAVING) else "") + "; what was saved of it is kept, and it can still be gone on with", ENDED, True)


def end_all(repo, law: str, n: int) -> dict:
    law, n = str(law or "").strip(), int(n or 0)
    if not law or n < 1:
        raise ValueError("name the law and the size whose runs are to end")
    with mutation_lock(repo, HELD_FLAG):
        waited, ran = repo.end_runs_at(law, n, reason=ENDED_REASON)
        held = held_runs(repo)
        still = _still_unfinished(repo, held)
        if still != held:
            _write(repo, still)
    said = (f"{waited} waiting and {ran} under way at N={n:,} ended: nothing is recorded of them, what was saved is kept, and only a press takes them up again" if waited + ran else
            f"no run of this law waits or runs at N={n:,}: there is nothing to end")
    return {"law": law, "n": n, "waited": waited, "under_way": ran, "said": said}


def waits_said(repo, campaign_id, law: str, decisions) -> str | None:
    n = (decisions[-1] or {}).get("next_n") if decisions else None
    if n is None or not ended_by_hand(repo, campaign_id, law, n) or repo.conn.execute(
            "SELECT 1 FROM jobs WHERE campaign_id=? AND candidate_id=? AND n=? AND kind='simulate' AND status IN ('queued','leased') LIMIT 1", (str(campaign_id), str(law), int(n))).fetchone():
        return None
    return "waits for a press on + or + all: its runs there were ended by hand"


__all__ = ["CONTRACT", "ENDED", "OVER", "PAUSED", "RUNS_NOW", "SAVING", "WAITS", "end", "end_all", "go_on", "pause", "paused", "state_of", "waits_said"]
