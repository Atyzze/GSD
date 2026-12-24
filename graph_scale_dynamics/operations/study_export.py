from __future__ import annotations

import argparse
import json
import time
from datetime import datetime
from pathlib import Path

from graph_scale_dynamics.domain import clock
from graph_scale_dynamics.operations import helper_program

CONTRACT = "gsd-study-export-1"
MODULE = "graph_scale_dynamics.operations.study_export"
FLAG, LOG, BY_ITSELF = "study_export", "study_export.log", "--by-itself"
SAID = ("the log, every row of this folder in one archive: its laws, runs, readings, decisions and draws, and how it ran; read in one "
        "snapshot while the fleet runs on, and kept in the folder's export/. The folder keeps one by itself: an hour or more after the last, once a run "
        "has ended since, it is made again and takes the place of the one before; one made by a press stays")
SLOWER_AT_MOST = 20.0
EVERY_SECONDS, SHARE_AT_MOST, LOOK_SECONDS = 3600.0, 0.05, 60.0
_LOOKED: dict[str, float] = {}
STOPPED, LOST = "stopped here", "its program ended without a word: see var/log/study_export.log"


def _kept(repo) -> dict | None:
    try:
        found = json.loads(repo.get_flag(FLAG, "") or "null")
    except (TypeError, ValueError):
        return None
    return found if isinstance(found, dict) else None


def state(repo) -> dict:
    found = _kept(repo)
    if found and found.get("state") == "making" and helper_program.gone(found.get("by")):
        found = dict(found, state="failed", why=LOST)
    return dict(found or {"state": "none"}, contract=CONTRACT, said=SAID)


def timed(now: dict, logs: list[dict], *, clock=time.time) -> dict:
    last = next((one for one in logs if one.get("seconds")), None)
    if last is None:
        return now
    said = dict(now, last_seconds=last["seconds"])
    if now.get("state") != "making":
        return said
    took = {str(step["step"]): float(step["seconds"]) for step in last.get("steps") or [] if step.get("seconds") is not None}
    step = now.get("step") or {}
    done = {str(one["step"]): float(one["seconds"]) for one in step.get("done") or []}
    before, spent = sum(took.get(name, 0.0) for name in done), sum(done.values())
    slower = min(SLOWER_AT_MOST, max(1.0, spent / before)) if before >= 1.0 else 1.0
    here = max(0.0, clock() - float(step.get("at") or now.get("started") or clock()))
    to_come = sum(seconds for name, seconds in took.items() if name not in done and name != step.get("step")) if took else max(0.0, last["seconds"] - spent)
    return dict(said, left_seconds=round(slower * to_come + max(0.0, slower * took.get(str(step.get("step")), 0.0) - here), 1))


def request(repo, action: str, *, db: str, root: Path) -> tuple[dict, int]:
    now = state(repo)
    if action == "cancel":
        if now["state"] != "making":
            return {"error": "no export is being made"}, 409
        helper_program.stop(MODULE, now.get("by"))
        repo.set_flag(FLAG, json.dumps({"state": "stopped", "at": time.time(), "why": STOPPED}))
        return state(repo), 200
    if action != "start":
        return {"error": "action must be start or cancel"}, 400
    if now["state"] == "making":
        return {"error": "an export is being made already", **now}, 409
    _started(repo, db, Path(root))
    return state(repo), 202


def _started(repo, db: str, root: Path, *more: str) -> dict:
    by = helper_program.start(MODULE, ["--db", db, "--root", root, *more], root, log=LOG)
    repo.set_flag(FLAG, json.dumps({"state": "making", "started": time.time(), "by": by}))
    return by


def a_run_ended_since(repo, utc: str | None) -> bool:
    return repo.conn.execute("SELECT 1 AS one FROM jobs WHERE kind='simulate' AND status IN ('done','failed') AND updated_utc>? LIMIT 1", (utc or "",)).fetchone() is not None


def keep(repo, root: Path, *, now: float | None = None) -> dict | None:
    from graph_scale_dynamics.db.connection import service_database_reference
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.reporting import study_bundle
    at = time.time() if now is None else float(now)
    if at - _LOOKED.get(str(root), -1e18) < LOOK_SECONDS:
        return None
    _LOOKED[str(root)] = at
    held = state(repo)
    if held["state"] == "making" or focus.load(repo) is None:
        return None
    last = next(iter(study_bundle.listed(Path(root) / "var" / "reports")), {})
    built = datetime.fromisoformat(last["built_utc"].replace("Z", "+00:00")).timestamp() if last else 0.0
    rest = max(EVERY_SECONDS, float(last.get("seconds") or 0.0) / SHARE_AT_MOST)
    if at - max(built, float(held.get("at") or 0.0)) < rest or not a_run_ended_since(repo, last.get("built_utc")):
        return None
    return _started(repo, service_database_reference(repo.db_target), Path(root), BY_ITSELF)


def make(repo, own, root: Path, *, by_itself: bool = False) -> dict:
    from graph_scale_dynamics.reporting import study_bundle
    started, by = time.time(), helper_program.mark()

    def told(step: dict) -> None:
        own.set_flag(FLAG, json.dumps({"state": "making", "started": started, "by": by, "step": dict(step, at=time.time())}))
    try:
        with repo.one_snapshot():
            made = study_bundle.build(Path(root) / "var", repo, on_step=told, by_itself=by_itself)
    except Exception as exc:  # noqa: BLE001
        own.set_flag(FLAG, json.dumps({"state": "failed", "at": time.time(), "why": f"{type(exc).__name__}: {exc}"[:300]}))
        raise
    own.set_flag(FLAG, json.dumps({"state": "made", "at": time.time(), "took": round(time.time() - started, 1),
                                    "filename": made["filename"], "bytes": made["bytes"]}))
    return made


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog=MODULE)
    parser.add_argument("--db", required=True)
    parser.add_argument("--root", required=True)
    parser.add_argument(BY_ITSELF, action="store_true")
    args = parser.parse_args(argv)
    from graph_scale_dynamics.db.repo import Repo
    from graph_scale_dynamics.operations.process_ownership import die_with_owner
    from graph_scale_dynamics.operations.subprocesses import yield_to_the_fleet
    die_with_owner()
    yield_to_the_fleet()
    with Repo(args.db) as repo, Repo(args.db) as own:
        made = make(repo, own, Path(args.root), by_itself=args.by_itself)
    print(f"{clock.line_stamp()} study exported: {made['filename']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
