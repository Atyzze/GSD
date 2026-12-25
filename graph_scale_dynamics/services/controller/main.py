from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from graph_scale_dynamics.db import control_documents
from graph_scale_dynamics.db.connection import DatabaseOperationalError
from graph_scale_dynamics.db.repo import Repo, retryable_db_error
from graph_scale_dynamics.domain.cadence import idle_backoff, ticks
from graph_scale_dynamics.decisions.engine import is_engine_campaign
from graph_scale_dynamics.domain.model import TERMINAL_CANDIDATE_STATES, utc_now
from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
from graph_scale_dynamics.observability.log import Log
from graph_scale_dynamics.operations import class_rest, focus, told_ahead, push_ladder, scouts, study_map
from graph_scale_dynamics.operations.lifecycle_recovery import decided_by_no_engine
from graph_scale_dynamics.services.controller.engine_campaign import run_engine_campaign

TERMINAL = TERMINAL_CANDIDATE_STATES
IDLE_REST_CEILING_SECONDS = ticks(4)
STUDY_LOCK_SAID_EVERY = ticks(15)


_FINISHED = {"done", "failed", "cancelled", "lost"}
_DECISION_TABLES = {"jobs", "analysis_queue", "candidate_evidence_rebuilds"}


def decision_relevant(payload: str | None) -> bool:
    try:
        note = json.loads(payload or "{}")
    except ValueError:
        return True
    if not isinstance(note, dict):
        return True
    if note.get("key") == "paused":
        return True
    return note.get("table") in _DECISION_TABLES and note.get("status") in _FINISHED


def campaign_complete(repo: Repo, campaign: dict, *, empty_done: bool = False) -> bool:
    candidates = repo.candidates(campaign["campaign_id"])
    if (not candidates and not empty_done) or any(candidate["state"] not in TERMINAL for candidate in candidates):
        return False
    return not repo.campaign_pending_work(campaign["campaign_id"])


def _completion(repo: Repo, log: Log, campaign: dict, may_rest: set[str] | frozenset = frozenset()) -> None:
    stored = campaign["spec"]
    campaign_id = str(campaign["campaign_id"])
    resting = campaign_id in may_rest
    if ((stored.get("mode", "bounded") == "continuous" and not resting)
            or not campaign_complete(repo, campaign, empty_done=resting)):
        return
    repo.set_campaign_status(campaign_id, "completed")
    repo.emit("campaign_closed", {"campaign_id": campaign_id,
                                  "reason": class_rest.AT_REST if resting else "all candidates terminal"})
    log.write("campaign_rested" if resting else "campaign_complete", campaign=campaign_id[:17])


def timings_of_a_campaign_no_engine_pass_reads(repo: Repo, log: Log, campaign_id: str) -> int:
    from graph_scale_dynamics.observability import kappa_seconds
    try:
        return kappa_seconds.scan(repo, str(campaign_id))
    except Exception as exc:  # noqa: BLE001
        log.write("kappa_seconds_scan_failed", campaign=str(campaign_id)[:17], error=f"{type(exc).__name__}: {exc}")
        return 0


def dex_pass(repo: Repo, log: Log, root: Path | None, blobs: Path | None) -> None:
    from graph_scale_dynamics.operations import ticks
    if root is None:
        return
    ticks.run(repo, log, ticks.DEX, lambda: _dex_pass(repo, log, root, blobs), event="dex_failed")


def _dex_pass(repo: Repo, log: Log, root: Path, blobs: Path | None) -> None:
    from graph_scale_dynamics.domain.version import BUILD_NUMBER
    from graph_scale_dynamics.operations import bottom_up, dex, dex_check, dex_groups, dex_level, engine_bench, hosts, imports
    noted = hosts.note(repo) if hosts.due(repo) and focus.load(repo) is not None else None
    if noted is not None:
        log.write("host_noted", host=noted["id"], cpu=str(noted["host"].get("cpu"))[:120])
    for found in imports.settle(repo, root / imports.FOLDER):
        did = next((word for word in ("let_go", "replaced", "taken_again") if found.get(word)), "read_in")
        log.write("import_settled", did=did, bundle=str(found.get("bundle"))[:80], laws=found.get("laws_added"),
                  standing=found.get("laws_standing"), runs_let_go=found.get("runs_let_go"), refused=found.get("refused"), scan=found.get("scan"), said=found.get("said"))
    level = dex_level.keep(repo)
    if level and (level["set"] or level["let_go"] or level["opened"]):
        log.write("dex_level", n=level["n"], queued_let_go=level["let_go"], judged_again=level["again"], opened=level["opened"])
    benched = engine_bench.keep(repo)
    if benched:
        log.write("engine_bench", queued=benched)
    turn = bottom_up.keep(repo)
    if turn and turn["opened"]:
        log.write("dex_size_opened", n=turn["opened"], held=turn["held"], by=turn["by"])
    checked = dex_check.keep(repo, root, blobs=blobs)
    if checked and (checked["checked"] or checked["chosen"] or checked["none"]):
        log.write("dex_checked", checked=checked["checked"], owed=checked["owed"], zone=checked["chosen"],
                  no_zone=checked["none"])
    dex_check.note_scores(repo, focus.load(repo))
    grouped = dex_groups.keep(repo, root)
    if grouped:
        log.write("dex_grouped", laws=grouped["laws"], zones=grouped["zones"], classes=grouped["classes"],
                  alone=grouped["alone"], differs=grouped["differs"], unread=grouped["unread"])
    written = dex.keep(repo, root, blobs=blobs, build=BUILD_NUMBER, write=dex.started)
    if written is not None:
        log.write("dex_write_started", pid=written.get("pid"), why=str((dex.writing(repo) or {}).get("words"))[:200])


def finish_pass(repo: Repo, log: Log, active: list[dict], *, root: Path | None = None,
                blobs: Path | None = None) -> None:
    from graph_scale_dynamics.operations import ticks
    held = focus.load(repo)
    may_rest = class_rest.may_rest(held)
    for campaign in active:
        if is_engine_campaign(campaign["spec"]) or str(campaign["campaign_id"]) in may_rest:
            _completion(repo, log, campaign, may_rest)
    woken = class_rest.wake_owed(repo, held)
    if woken:
        log.write("campaigns_woken", campaigns=[c[:17] for c in woken])
    mapped = study_map.step(repo)
    if mapped and (mapped["added"] or mapped["entered"]):
        log.write("study_map", added=mapped["added"], entered=mapped["entered"], mapping=mapped["mapping"],
                  known=mapped["known"])
    focused = None
    try:
        focused = focus.step(repo)
    except (ValueError, KeyError, TypeError, IndexError) as exc:
        log.write("study_focus_failed", error=f"{type(exc).__name__}: {exc}"[:400])
    if focused and focused["added"]:
        log.write("study_focus", law=focused["label"], stage=focused["stage"], added=focused["added"])
    pushed = ticks.run(repo, log, ticks.PUSH, lambda: push_ladder.tick(repo), event="push_ladder_failed",
                       errors=(ValueError, KeyError, TypeError, IndexError))
    if pushed and (pushed.get("queued") or pushed.get("ended")):
        log.write("push_ladder", **{k: v for k, v in pushed.items() if k in ("law", "queued", "seeds", "at_once",
                                                                              "passes", "ended")})
    on_paper = ticks.run(repo, log, ticks.PAPER, lambda: told_ahead.tick(repo), event="told_ahead_failed",
                         errors=told_ahead.ERRORS)
    if on_paper and on_paper["wrongs"]:
        log.write("told_ahead", said=on_paper["said"], wrongs=on_paper["wrongs"], last=on_paper["wrong"][-1])
    scouted = ticks.run(repo, log, ticks.SCOUTS, lambda: scouts.tick(repo),
                                              event="scouts_failed", errors=scouts.ERRORS)
    if scouted:
        log.write("scouts", **{key: value for key, value in scouted.items() if isinstance(value, int)})
    from graph_scale_dynamics.operations import kept_runs
    kept = ticks.run(repo, log, ticks.KEPT, lambda: kept_runs.sweep(repo), event="kept_runs_failed")
    if kept and kept.get("kept"):
        log.write("kept_runs", kept=kept["kept"], looked=kept["looked"])
    from graph_scale_dynamics.operations import graph_keep
    marked = ticks.run(repo, log, ticks.GRAPHS, lambda: graph_keep.mark(repo), event="graph_keep_failed")
    if marked and marked.get("changed"):
        log.write("graph_archive_laws", laws=marked["laws"])
    from graph_scale_dynamics.operations import central_work
    central = ticks.run(repo, log, ticks.CENTRAL, lambda: central_work.tick(repo, blobs),
                                              event="central_work_failed")
    if central and central.get("queued_now"):
        log.write("central_work", queued=len(central["queued_now"]), owed=central["owed"])
    from graph_scale_dynamics.operations import behaviour_list
    listed = ticks.run(repo, log, ticks.LIST, lambda: behaviour_list.tick(repo),
                                             event="behaviour_list_failed")
    if listed:
        log.write("behaviour_list", laws=listed["laws"], deepest=max((n for n, k in listed["read_to"].items() if k), default=0))
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.operations import films, hand_crafted
    if root is not None:
        gone = ticks.run(repo, log, ticks.FILMS, lambda: films.removed(repo, root / films.VIDEO_FOLDER, None if blobs is None else BlobStore.reader(blobs)), event="films_removed_failed")
        if gone:
            log.write("films_removed", files=gone[:20], count=len(gone))
    ready = ticks.run(repo, log, ticks.DUE, lambda: films.due(repo), event="films_due_failed")
    if ready:
        log.write("films_due", films=ready[:20], count=len(ready))
    filmed = ticks.run(repo, log, ticks.CRAFTED, lambda: hand_crafted.keep(repo), event="hand_crafted_failed")
    joined = None if root is None else ticks.run(repo, log, ticks.JOINED, lambda: hand_crafted.join(repo, root), event="hand_crafted_join_failed")
    if joined:
        log.write("hand_crafted_judged", laws=joined)
    if filmed:
        log.write("hand_crafted", films_asked=filmed)
    from graph_scale_dynamics.operations import own_films
    alike = ticks.run(repo, log, ticks.OWN_FILMS, lambda: own_films.tick(repo, None if blobs is None else BlobStore.reader(blobs)), event="own_films_failed")
    if alike and alike.get("asked"):
        log.write("own_films", asked=alike["asked"], laws=alike["laws"])
    from graph_scale_dynamics.operations import law_edges
    walked = ticks.run(repo, log, ticks.EDGES, lambda: law_edges.tick(repo, None if blobs is None else BlobStore.reader(blobs), folder=str(root)), event="law_edges_failed")
    if walked and (walked["queued"] or walked["turned"] or walked["given_up"]):
        log.write("law_edges", **walked)
    from graph_scale_dynamics.operations import to_the_end
    carried = ticks.run(repo, log, ticks.TO_THE_END, lambda: to_the_end.tick(repo), event="to_the_end_failed")
    if carried:
        log.write("to_the_end", asked=carried["asked"], waiting=carried["waiting"])
    dex_pass(repo, log, root, blobs)
    from graph_scale_dynamics.operations import study_export
    logged = None if root is None else ticks.run(repo, log, ticks.OWN_LOG, lambda: study_export.keep(repo, root), event="own_log_failed")
    if logged:
        log.write("own_log_started", pid=logged["pid"])


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--blobs")
    parser.add_argument("--var", default="var")
    parser.add_argument("--poll", type=float, default=ticks(1))
    args = parser.parse_args(argv)
    repo = Repo(args.db)
    service = "controller"
    log = Log(args.var, service)
    lock_name = "gsd:controller"
    while not repo.acquire_service_lock(lock_name):
        log.write("standby", reason="another PostgreSQL controller holds the advisory lock")
        repo.wait_for_work(max(1.0, args.poll))
    log.write("start", home=args.campaign, backend=repo.backend)
    from graph_scale_dynamics.operations.study import make_import_folder
    make_import_folder(args.var)
    refused: set[str] = set()
    rest = max(0.1, args.poll)
    wakes = {"notified": 0, "rest_ran_out": 0}
    passes_total = passes_idle = 0
    last_work: dict = {}
    lock_spans: list[dict] = []
    lock_said = time.monotonic()
    try:
        while True:
            try:
                if repo.get_flag("paused", "0") == "1":
                    repo.heartbeat(service, {"paused": True})
                    repo.wait_for_work(30.0)
                    continue
                active = repo.active_campaigns()
                passes = {}
                started = time.monotonic()
                for campaign in active:
                    campaign_id = str(campaign["campaign_id"])
                    if decided_by_no_engine(campaign["spec"]):
                        timings_of_a_campaign_no_engine_pass_reads(repo, log, campaign_id)
                        continue
                    if not is_engine_campaign(campaign["spec"]):
                        if campaign_id not in refused:
                            refused.add(campaign_id)
                            log.write("campaign_refused", campaign=campaign_id[:17],
                                      reason="its spec declares no decision engine, the only mechanism that decides "
                                             "which laws get compute")
                        continue
                    passes[campaign_id] = run_engine_campaign(repo, log, campaign)
                did_work = any(p.get("admitted") or p.get("decisions") for p in passes.values())
                passes_total += 1
                passes_idle += 0 if did_work else 1
                if did_work:
                    last_work = {"utc": utc_now(), "passes": passes}
                rest = idle_backoff(rest, did_work, floor=max(0.1, args.poll),
                                    ceiling=IDLE_REST_CEILING_SECONDS)
                repo.heartbeat(service, {"active_campaigns": len(active), "refused_campaigns": sorted(refused),
                                         "engine_passes": passes,
                                         "pass_seconds": round(time.monotonic() - started, 3),
                                         "rest_seconds": rest, "wakes": dict(wakes),
                                         "passes_total": passes_total, "passes_idle": passes_idle,
                                         "last_working_pass": last_work})
                with control_documents.patient_pass(
                        lambda: repo.heartbeat(service, {"waiting_for": "the study's state"})) as spans:
                    finish_pass(repo, log, active, root=Path(args.var).resolve().parent,
                                blobs=Path(args.blobs) if args.blobs else None)
                lock_spans.extend(spans)
                if lock_spans and time.monotonic() - lock_said >= STUDY_LOCK_SAID_EVERY:
                    log.write("study_lock", **control_documents.summed(lock_spans))
                    lock_spans.clear()
                    lock_said = time.monotonic()
                if not repo.fleet_has_work(ANALYSIS_VERSION):
                    log.write("exit", reason="no active campaigns, analysis backlog, or control events remain")
                    return 0
                wakes["notified" if repo.wait_for_work(rest, decision_relevant) else "rest_ran_out"] += 1
            except DatabaseOperationalError as exc:
                if not retryable_db_error(exc):
                    raise
                log.write("database_busy", error=str(exc)[:200])
                try:
                    repo.conn.rollback_if_open()
                except Exception:  # noqa: BLE001
                    pass
                repo.wait_for_work(max(1.0, args.poll))
    finally:
        repo.release_service_lock(lock_name)
        repo.close()


if __name__ == "__main__":
    from graph_scale_dynamics.operations.process_ownership import die_with_owner
    die_with_owner()
    raise SystemExit(main())
