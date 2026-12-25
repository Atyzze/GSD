from __future__ import annotations

from graph_scale_dynamics.db.control_documents import ControlDocument, mutation_lock
from graph_scale_dynamics.db.lane_yield import ENDED_REASON, HELD_FLAG, ended_by_hand, held_runs
from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.scheduling import pressed

CONTRACT = "gsd-held-runs-1"
PUT_FIRST = "put first"
ALL_ELSEWHERE = "every worker makes a video or reads a graph: it starts once one of them is free"
WAITS, RUNS_NOW, PAUSED, SAVING, ENDED, OVER = "waiting", "running", "paused", "saving", "ended", "over"
UNFINISHED = ("queued", "leased")


def _run(repo, job_id: str) -> dict:
    row = repo.conn.execute("SELECT job_id, candidate_id, n, start, seed, status, error, priority, requested_by FROM jobs WHERE job_id=? AND kind='simulate'",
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


def _asked_by(by: str | None) -> str:
    return str(by) if pressed.is_pressed({"requested_by": by}) else f"{by or PUT_FIRST}, {pressed.MARK}"


def _timed_beside_others(by: str | None) -> bool:
    from graph_scale_dynamics.operations import engine_bench
    return str(by or "").startswith(engine_bench.BY) and not pressed.is_pressed({"requested_by": by})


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
            return _answer(run, f"{_named(run)} is over: there is nothing to stop", state, False)
        if state in (PAUSED, SAVING):
            return _answer(run, f"{_named(run)} is stopped already", state, False)
        _write(repo, {**_still_unfinished(repo, held), str(run["job_id"]): utc_now()})
        if repo.put_away(run["job_id"]):
            return _answer(run, f"{_named(run)} is stopped: no worker takes it until you start it", PAUSED, True)
        return _answer(run, f"{_named(run)} is stopped: it saves where it stands and gives its worker up within seconds; "
                            "it goes on from that very move when you start it", SAVING, True)


def go_on(repo, job_id: str) -> dict:
    with mutation_lock(repo, HELD_FLAG):
        run, held = _run(repo, job_id), held_runs(repo)
        state = _state(run, held)
        if state == OVER:
            return _answer(run, f"{_named(run)} is over: there is nothing to go on with", state, False)
        if state in (WAITS, RUNS_NOW):
            return _answer(run, f"{_named(run)} is not stopped: it is {state}", state, False)
        held.pop(str(run["job_id"]), None)
        _write(repo, _still_unfinished(repo, held))
        if state == ENDED:
            repo.requeue_cancelled_job(str(run["job_id"]), int(run["priority"]))
            return _answer(run, f"{_named(run)} is taken up again: it goes on from what was saved of it when its turn comes", WAITS, True)
        repo.bring_back(run["job_id"])
        return _answer(run, f"{_named(run)} goes on from where it was saved, as soon as its turn comes", WAITS, True)


def keeps_it_waiting(repo, job_id: str) -> str | None:
    from graph_scale_dynamics.db.repo_jobs import SMALLER_SIZES_ENDED
    from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES, runnable_candidate_sql
    row = repo.conn.execute(
        f"SELECT (c.status='active' AND c.workers_target IS DISTINCT FROM 0) AS taken_from, {runnable_candidate_sql('cc.state')} AS runs, {SMALLER_SIZES_ENDED} AS its_turn "
        "FROM jobs j JOIN campaigns c ON c.campaign_id=j.campaign_id JOIN campaign_candidates cc ON cc.campaign_id=j.campaign_id AND cc.candidate_id=j.candidate_id WHERE j.job_id=?",
        (*TERMINAL_STATES, str(job_id))).fetchone()
    if row is None or not row["runs"]:
        return "its law is not run in this folder any more"
    if not row["taken_from"]:
        return "the campaign it belongs to is paused"
    return None if row["its_turn"] else "a smaller size of its law has not ended yet, and how long this one runs is read from that"


def _a_worker_comes(repo, runs: list[dict]) -> bool:
    from graph_scale_dynamics.operations import films
    if runs:
        return True
    probes = int(repo.conn.execute("SELECT COUNT(*) AS c FROM analysis_queue WHERE status='leased'").fetchone()["c"])
    others = int(repo.conn.execute("SELECT COUNT(*) AS c FROM auxiliary_attempts WHERE status='running'").fetchone()["c"])
    return films.slots(repo) > probes + others


def in_line(repo, job_id: str) -> dict | None:
    since = pressed.put_first(repo).get(str(job_id))
    if since is None:
        return None
    times = pressed.PressTimes(repo)
    runs = [dict(row, asked=times.asked(row)) for row in pressed.running(repo)]
    ahead = any(row["asked"] is not None and row["asked"] >= since for row in runs) or any(
        any(str(row["job_id"]) != str(job_id) for row in one["runs"]) if one["kind"] == pressed.PRESS else pressed.has_work(repo, one)
        for one in pressed.order(repo) if one["asked"] >= since)
    return {"first": not ahead, "but": keeps_it_waiting(repo, job_id) or (None if _a_worker_comes(repo, runs) else ALL_ELSEWHERE)}


def to_the_front(repo, job_id: str) -> dict:
    with mutation_lock(repo, HELD_FLAG):
        run, held = _run(repo, job_id), held_runs(repo)
        state = _state(run, held)
        if state in (OVER, RUNS_NOW):
            return _answer(run, f"{_named(run)} is over: there is nothing to start" if state == OVER else f"{_named(run)} is running already", state, False)
        if _timed_beside_others(run["requested_by"]):
            raise ValueError(f"{_named(run)} belongs to a bench of the engines, which times its runs side by side: it keeps its turn")
        if held.pop(str(run["job_id"]), None) is not None:
            _write(repo, _still_unfinished(repo, held))
        if state == ENDED:
            repo.requeue_cancelled_job(str(run["job_id"]), int(run["priority"]))
        repo.put_first(run["job_id"], _asked_by(run["requested_by"]))
        pressed.note_put_first(repo, [run["job_id"]])
    but = in_line(repo, job_id)["but"]
    return _answer(run, f"{_named(run)} is first in line: " + (f"but {but}" if but else "a worker takes it within seconds. With none free, another run saves itself, gives up its place and goes on later"), WAITS, True)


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


__all__ = ["CONTRACT", "ENDED", "OVER", "PAUSED", "RUNS_NOW", "SAVING", "WAITS", "end", "end_all", "go_on", "in_line", "keeps_it_waiting", "pause", "paused", "state_of", "to_the_front", "waits_said"]
