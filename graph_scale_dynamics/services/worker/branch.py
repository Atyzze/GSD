from __future__ import annotations

from graph_scale_dynamics.domain.chain_list import blocks
from graph_scale_dynamics.domain.model import content_hash
from graph_scale_dynamics.dsl.dsl import fingerprint

RESUME_FROM = "resume_from"
BRANCH_CONTRACT = "gsd-branch-in-time-1"
LIVE_BODIES = ("present", "transient")


def execution_spec_hash_of(job: dict) -> str:
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.scaleflow.one_shot import ONE_SHOT_CONTRACT
    from graph_scale_dynamics.services.worker.engine_registry import engine_sources_digest, maker_of, requested_engine
    execution = job.get("execution") or {}
    return content_hash({
        "kind": "simulation-execution-one-shot",
        "candidate_id": fingerprint(job["candidate_spec"]),
        "initial_multiplier": int(execution.get("sweeps_multiplier", 1)),
        "one_shot": {**(execution.get("one_shot") or {}), "contract": ONE_SHOT_CONTRACT},
        "proposal_locality": float(execution.get("proposal_locality", 0.0)),
        "n": int(job["n"]), "seed": int(job["seed"]), "record_points": int(job.get("record_points", 240)),
        "engine_version": ENGINE_VERSION,
        "engine_sources": engine_sources_digest(maker_of(requested_engine(execution), job["seed"])),
    })


def resume_from_of(job: dict) -> dict | None:
    found = (job.get("execution") or {}).get(RESUME_FROM)
    return found if isinstance(found, dict) and found.get("artifact") and found.get("input") else None


def branch_state(payload: dict, prior: dict | None, multiplier: int, origin: dict) -> dict:
    from graph_scale_dynamics.scaleflow.one_shot import RESUME_CONTRACT
    health = (prior or {}).get("health") or {}
    terminal = health.get("rung_terminal") or {}
    return {"contract": RESUME_CONTRACT, "checkpoint": payload["sampling_checkpoint"], "multiplier": int(multiplier),
            "consecutive": int(terminal.get("passes_in_a_row") or 0),
            "history": [dict(row) for row in health.get("sampling_checkpoints") or [] if isinstance(row, dict)],
            "seconds_spent": float(terminal.get("wall_seconds") or 0.0), "attempts": 1,
            "branch": {"contract": BRANCH_CONTRACT, **origin,
                       "from_multiplier": terminal.get("final_multiplier"), "from_reason": terminal.get("reason")}}


def _whole(value) -> int | None:
    return int(value) if isinstance(value, int) and not isinstance(value, bool) else None


def _starts_saved(payload: dict) -> list[str]:
    return [str(block.get("start")) for block in blocks(payload)]


def same_run(payload: dict, job: dict) -> bool:
    return (str(payload.get("candidate_id")) == str(job.get("candidate_id")) and _whole(payload.get("n")) == int(job["n"])
            and _whole(payload.get("seed")) == int(job["seed"]) and _starts_saved(payload) == [str(job["start"])])


def seed_the_branch(repo, blobs, job: dict) -> str | None:
    from graph_scale_dynamics.artifact_store.resume_state import resume_path, save_resume_state
    found = resume_from_of(job)
    if found is None:
        return None
    path = resume_path(blobs.volatile_root, str(job.get("job_id") or ""))
    if path is None:
        return None
    if path.is_file():
        return "it resumes its own saved state"
    try:
        held = repo.conn.execute("SELECT body_state FROM artifact_retention WHERE artifact_hash=?",
                                 (str(found["artifact"]),)).fetchone()
        if held is None or str(held["body_state"]) not in LIVE_BODIES:
            return "its last saved state is no longer kept: the same branch run again from its start"
        payload = blobs.get_json(str(found["artifact"]))
        if not same_run(payload, job):
            return "the saved state named is not this run's: the same branch run again from its start"
        metrics = repo.metrics_of_run(str(found["input"]))
        multiplier = int((job.get("execution") or {}).get("sweeps_multiplier", 1))
        state = branch_state(payload, metrics, multiplier,
                             {"from_artifact": str(found["artifact"]), "from_run": str(found["input"])})
        save_resume_state(path, state, execution_spec_hash=execution_spec_hash_of(job))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return f"its last saved state could not be read ({type(exc).__name__}): the same branch run again from its start"
    return f"continued from its last saved state at x{state['branch'].get('from_multiplier')}"


__all__ = ["BRANCH_CONTRACT", "RESUME_FROM", "branch_state", "execution_spec_hash_of", "resume_from_of",
           "same_run", "seed_the_branch"]
