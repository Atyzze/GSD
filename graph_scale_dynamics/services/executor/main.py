from __future__ import annotations

import argparse
import os
import signal
import threading
import time

from graph_scale_dynamics.observability.child_diagnostics import is_no_space
from graph_scale_dynamics.operations import let_go
from graph_scale_dynamics.operations.scratch_relief import room as scratch_room

from graph_scale_dynamics.domain.cadence import ticks
from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.services.analyzer import main as analyzer
from graph_scale_dynamics.services.worker import main as worker
from graph_scale_dynamics.artifact_store.blobstore import BlobStore
from graph_scale_dynamics.db.connection import DatabaseOperationalError
from graph_scale_dynamics.db.repo import Repo, retryable_db_error
from graph_scale_dynamics.db.write_outcome import give_back_unseen_claims
from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
from graph_scale_dynamics.domain.version import DEPLOYMENT_FENCE_EXIT_CODE, DeploymentProvenanceFence
from graph_scale_dynamics.observability.log import Log


_STOP_REQUESTED = threading.Event()


def _terminate_children() -> None:
    worker.terminate_current_child()
    analyzer.terminate_current_child()


def _request_stop(signum, frame) -> None:
    _STOP_REQUESTED.set()


_SCRATCH_NOTED = [0.0]


def _scratch_short(log: Log, kind: str, reason: str | None) -> None:
    now = time.monotonic()
    if now - _SCRATCH_NOTED[0] >= 60.0:
        _SCRATCH_NOTED[0] = now
        log.write("scratch_short", kind=kind, reason=str(reason or "")[:200])


def _tried(detail: dict | None, what: str) -> None:
    if detail is not None:
        detail["tried"] = {"what": str(what)[:200], "at": utc_now()}


def _run_simulation_once(repo: Repo, blobs: BlobStore, log: Log, owner: str, detail: dict | None = None, *,
                         claim=None) -> bool:
    fits, reason = scratch_room(blobs.volatile_root, kind="simulation")
    if not fits:
        _scratch_short(log, "simulation", reason)
        _tried(detail, f"nothing: the scratch is short ({reason})")
        return False
    why: dict = {}
    job = (claim or worker.claim_simulation_for_owner)(repo, owner, why)
    if job is None:
        _tried(detail, why.get("claim") or "nothing claimed")
        return False
    if _STOP_REQUESTED.is_set():
        repo.release_job(job["job_id"], owner, int(job["lease_generation"]))
        _tried(detail, "nothing: the slot is stopping")
        return False
    _tried(detail, why.get("claim") or "a seed")
    try:
        worker.run_one(repo, blobs, log, owner, job, stop_requested=_STOP_REQUESTED.is_set)
    except OSError as exc:
        if not is_no_space(exc):
            raise
        repo.release_job(job["job_id"], owner, int(job["lease_generation"]))
        _scratch_short(log, "simulation", f"{type(exc).__name__}: {exc}")
        return False
    _probe_what_it_grew(repo, blobs, log, owner, job)
    return True


def _film_once(repo: Repo, blobs: BlobStore, log: Log, owner: str, detail: dict | None = None, *, video=None) -> bool:
    from graph_scale_dynamics.domain.version import BUILD_NUMBER
    from graph_scale_dynamics.operations import films
    beat = dict(detail or {}, role="film", worked=True)
    with let_go.at_a_stop():
        made = films.one_if_asked(repo, blobs, owner, stop_requested=_STOP_REQUESTED.is_set, build=int(BUILD_NUMBER),
                                  heartbeat=lambda said: repo.heartbeat(owner, beat | said), video=video)
    if made is None:
        return False
    _tried(detail, f"a film: {made['status']}")
    log.write("film", attempt=str(made["attempt"]), status=str(made["status"]))
    return True


def _side_work_once(repo: Repo, log: Log, owner: str, detail: dict) -> bool:
    from graph_scale_dynamics.domain.version import BUILD_NUMBER
    from graph_scale_dynamics.operations import limit_sweeps, temperature_profiles
    for work, role, said in ((temperature_profiles, "temperature", "a law's temperature"), (limit_sweeps, "limits", "a law's limits")):
        beat = dict(detail, role=role, worked=True)
        with let_go.at_a_stop():
            made = work.one_if_owed(repo, owner, slots=int((detail.get("allocation") or {}).get("total_slots") or 1), stop_requested=_STOP_REQUESTED.is_set,
                                    build=int(BUILD_NUMBER), heartbeat=lambda told, beat=beat: repo.heartbeat(owner, beat | told))
        if made is not None:
            _tried(detail, f"{said}: {made['status']}")
            log.write(role, attempt=str(made["attempt"]), status=str(made["status"]))
            return True
    return False


def _asked_for_once(repo: Repo, blobs: BlobStore, log: Log, owner: str, detail: dict, *, video=None) -> bool:
    return (_run_simulation_once(repo, blobs, log, owner, detail, claim=worker.claim_pressed_for_owner)
            or _film_once(repo, blobs, log, owner, detail, video=video))


def _films_kept(repo: Repo, blobs: BlobStore, log: Log, video) -> list[str]:
    from graph_scale_dynamics.operations import films
    try:
        written = films.keep_every_film_once(repo, blobs, video)
    except Exception as exc:  # noqa: BLE001
        log.write("films_not_kept", error=f"{type(exc).__name__}: {exc}"[:300])
        return []
    if written:
        log.write("films_kept", video=str(video), files=len(written))
    return written


def _probe_what_it_grew(repo: Repo, blobs: BlobStore, log: Log, owner: str, job: dict) -> int:
    if _STOP_REQUESTED.is_set():
        return 0
    fits, reason = scratch_room(blobs.volatile_root, kind="analysis")
    if not fits:
        _scratch_short(log, "analysis", reason)
        return 0
    probed = int(analyzer.process_new(repo, blobs, log, owner, max_jobs=1, stop_requested=_STOP_REQUESTED.is_set,
                                      producer_job=str(job["job_id"])) or 0)
    log.write("probed_where_grown" if probed else "probing_left_to_the_queue", job=str(job["job_id"])[:16])
    return probed


def _analysis_once(repo: Repo, blobs: BlobStore, log: Log, owner: str) -> bool:
    fits, reason = scratch_room(blobs.volatile_root, kind="analysis")
    if not fits:
        _scratch_short(log, "analysis", reason)
        return False
    return bool(analyzer.process_new(repo, blobs, log, owner, max_jobs=1, stop_requested=_STOP_REQUESTED.is_set))


def _role(snapshot: dict, slot: int) -> str | None:
    if snapshot.get("paused"):
        return None
    analysis_slots = int(snapshot.get("analysis_slots", 0))
    simulation_slots = int(snapshot.get("simulation_slots", 0))
    if slot < analysis_slots:
        return "analysis"
    if slot < analysis_slots + simulation_slots:
        return "simulation"
    return None


def _takes_what_is_asked(snapshot: dict, slot: int) -> bool:
    return not snapshot.get("paused") and slot < int(snapshot.get("total_slots", 0)) and _role(snapshot, slot) != "analysis"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    parser.add_argument("--blobs", required=True)
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--var", default="var")
    parser.add_argument("--poll", type=float, default=ticks(1))
    parser.add_argument("--slot", type=int, required=True)
    parser.add_argument("--total-slots", type=int, required=True)
    parser.add_argument("--max-analyzers", type=int, required=True)
    args = parser.parse_args(argv)

    _STOP_REQUESTED.clear()
    signal.signal(signal.SIGTERM, _request_stop)
    signal.signal(signal.SIGINT, _request_stop)
    if threading.current_thread() is threading.main_thread():
        let_go.listen()
    owner = f"executor-{args.slot}-{os.getpid()}"
    repo = Repo(args.db)
    blobs = BlobStore(args.blobs)
    log = Log(args.var, owner)
    log.write("start", slot=args.slot, total_slots=args.total_slots,
              max_analyzers=args.max_analyzers, analysis_version=ANALYSIS_VERSION)
    from graph_scale_dynamics.operations import films
    video = films.video_of(args.var)
    _films_kept(repo, blobs, log, video)

    unseen = False
    try:
        while not _STOP_REQUESTED.is_set():
            try:
                if unseen:
                    given = give_back_unseen_claims(repo, owner)
                    unseen = False
                    if any(given.values()):
                        log.write("unseen_claims_given_back", **given)
                snapshot = repo.scheduler_snapshot()
                if snapshot is None:
                    repo.wait_for_work(0.5)
                    continue
                role = _role(snapshot, args.slot)
                did_work = False
                detail = {"slot": args.slot, "role": role or "idle",
                          "allocation": snapshot}

                detail["memory_reservation"] = "aggregate-leased-rss"
                if _takes_what_is_asked(snapshot, args.slot):
                    did_work = _asked_for_once(repo, blobs, log, owner, detail, video=video)
                if role == "analysis":
                    did_work = _analysis_once(repo, blobs, log, owner)
                    if not did_work and int(snapshot.get("queued_simulations", 0)) > 0:
                        did_work = _run_simulation_once(repo, blobs, log, owner, detail)
                elif role == "simulation" and not did_work:
                    did_work = _side_work_once(repo, log, owner, detail) or _run_simulation_once(repo, blobs, log, owner, detail)
                    if not did_work and int(snapshot.get("analysis_backlog", 0)) > 0:
                        did_work = _analysis_once(repo, blobs, log, owner)

                if _STOP_REQUESTED.is_set():
                    break
                repo.heartbeat(owner, detail | {"worked": did_work})
                if not repo.fleet_has_work(ANALYSIS_VERSION):
                    log.write("exit", reason="no active campaigns, analysis backlog, or control events remain")
                    return 0
                if not did_work:
                    repo.wait_for_work(max(0.1, args.poll))
            except DeploymentProvenanceFence as exc:
                log.write("exit", reason="deployment provenance fence", error=str(exc)[:300])
                return DEPLOYMENT_FENCE_EXIT_CODE
            except DatabaseOperationalError as exc:
                if not retryable_db_error(exc):
                    raise
                unseen = unseen or bool(getattr(exc, "outcome_unknown", False))
                log.write("database_retry", error=str(exc)[:240], outcome_unknown=bool(unseen))
                time.sleep(0.5)
            except OSError as exc:
                if not is_no_space(exc):
                    raise
                _scratch_short(log, "any", f"{type(exc).__name__}: {exc}")
                time.sleep(max(1.0, args.poll))
    finally:
        _terminate_children()
        repo.close()


if __name__ == "__main__":
    from graph_scale_dynamics.operations.process_ownership import die_with_owner
    die_with_owner()
    raise SystemExit(main())
