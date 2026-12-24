from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from graph_scale_dynamics.domain import clock
from graph_scale_dynamics.operations import helper_program

CONTRACT = "gsd-study-export-1"
MODULE = "graph_scale_dynamics.operations.study_export"
FLAG, LOG = "study_export", "study_export.log"
SAID = ("the log, every row of this folder in one archive: its laws, runs, readings, decisions and draws, and how it ran; read in one "
        "snapshot while the fleet runs on, and kept in the folder's export/")
SLOWER_AT_MOST = 20.0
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
    by = helper_program.start(MODULE, ["--db", db, "--root", root], Path(root), log=LOG)
    repo.set_flag(FLAG, json.dumps({"state": "making", "started": time.time(), "by": by}))
    return state(repo), 202


def make(repo, own, root: Path) -> dict:
    from graph_scale_dynamics.reporting import study_bundle
    started, by = time.time(), helper_program.mark()

    def told(step: dict) -> None:
        own.set_flag(FLAG, json.dumps({"state": "making", "started": started, "by": by, "step": dict(step, at=time.time())}))
    try:
        with repo.one_snapshot():
            made = study_bundle.build(Path(root) / "var", repo, on_step=told)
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
    args = parser.parse_args(argv)
    from graph_scale_dynamics.db.repo import Repo
    from graph_scale_dynamics.operations.process_ownership import die_with_owner
    from graph_scale_dynamics.operations.subprocesses import yield_to_the_fleet
    die_with_owner()
    yield_to_the_fleet()
    with Repo(args.db) as repo, Repo(args.db) as own:
        made = make(repo, own, Path(args.root))
    print(f"{clock.line_stamp()} study exported: {made['filename']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
