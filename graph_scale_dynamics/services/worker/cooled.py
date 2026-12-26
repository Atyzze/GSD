from __future__ import annotations

import json
import math
from collections.abc import Callable

from graph_scale_dynamics.domain.seeds import is_cooled
from graph_scale_dynamics.dsl import dsl

KEY = "cooling"
MOST_SWEEPS = 100_000
AS_LONG_AGAIN = 2
SAID = ("a run may begin hotter than its law and cool, by equal steps of beta, to the law's own temperature, which it then keeps. That is how it is run and no part of the law: its name stays the same, and with "
        "it the random numbers a seed draws. Such a run is not ended before it has gone on for as long again at the law's own temperature, stands apart among the law's runs, and has no say in its class")


def of(one_shot: dict | None) -> dict | None:
    return (one_shot or {}).get(KEY) or None


def asked(given, spec: dict, sizes=()) -> dict | None:
    if not given:
        return None
    if not isinstance(given, dict) or set(given) != {"from_beta", "over_sweeps"}:
        raise ValueError("cooling gives the beta it begins at and the sweeps it takes, and nothing else")
    beta, over, law = given["from_beta"], given["over_sweeps"], spec["dynamics"]
    lowest = min([dsl.beta_at(spec, n) for n in sizes], default=float(law["beta"]))
    if law.get("zero_temperature"):
        raise ValueError("a law at zero temperature cannot be cooled: it is as cold as it gets")
    if isinstance(beta, bool) or not isinstance(beta, (int, float)) or not math.isfinite(float(beta)) or not 0 < float(beta) < lowest:
        raise ValueError(f"cooling begins hotter than the law: at a beta above 0 and below {lowest:g}")
    if isinstance(over, bool) or not isinstance(over, int) or not 1 <= over <= MOST_SWEEPS:
        raise ValueError(f"cooling takes 1 to {MOST_SWEEPS:,} sweeps")
    return {"from_beta": float(f"{float(beta):.12g}"), "over_sweeps": int(over)}


def first_look(cooling: dict | None, spec: dict) -> int:
    return 1 if not cooling else math.ceil(AS_LONG_AGAIN * int(cooling["over_sweeps"]) / int(spec["dynamics"]["sweeps"]))


def with_cooling(one_shot: dict, cooling: dict | None, spec: dict) -> dict:
    if not cooling:
        return one_shot
    return dict(one_shot, **{KEY: dict(cooling)}, min_sweeps_multiplier=max(first_look(cooling, spec), int(one_shot.get("min_sweeps_multiplier") or 1)))


def simulation(simulate: Callable, one_shot: dict | None) -> Callable:
    cooling = of(one_shot)
    if cooling is None:
        return simulate

    def run_simulation(candidate_spec: dict, n: int, seed: int, **given) -> dict:
        law = given.pop("identity_fingerprint", None) or dsl.fingerprint(candidate_spec)
        over, begun = int(cooling["over_sweeps"]), int((given.get("resume_checkpoint") or {}).get("cumulative_moves") or 0)
        steady = dict(given, identity_fingerprint=law)
        if begun >= over * int(n):
            return simulate(candidate_spec, n, seed, **steady)
        hot = dict(candidate_spec, dynamics=dict(candidate_spec["dynamics"], cooling=dict(cooling)))
        wanted = int(given.get("target_sweeps") or candidate_spec["dynamics"]["sweeps"])
        envelope = simulate(hot, n, seed, **dict(steady, target_sweeps=min(wanted, over)))
        if wanted <= over or envelope.get("stopped") or (envelope.get("termination") or {}).get("reason") not in (None, "completed"):
            return envelope
        return simulate(candidate_spec, n, seed, **dict(steady, target_sweeps=wanted, resume_checkpoint=envelope["sampling_checkpoint"]))
    return run_simulation


def of_the_run(repo, law: str, n: int, start: str, seed: int) -> dict | None:
    if not is_cooled(seed):
        return None
    row = repo.conn.execute("SELECT spec_json FROM jobs WHERE candidate_id=? AND n=? AND start=? AND seed=? AND kind='simulate' ORDER BY created_utc, job_id LIMIT 1",
                            (str(law), int(n), str(start), int(seed))).fetchone()
    return None if row is None else of((json.loads(row["spec_json"]).get("execution") or {}).get("one_shot"))


def words(cooling: dict | None) -> str:
    return "" if not cooling else f"cooled from beta {cooling['from_beta']:g} over {int(cooling['over_sweeps']):,} sweeps"


__all__ = ["AS_LONG_AGAIN", "KEY", "MOST_SWEEPS", "SAID", "asked", "first_look", "of", "of_the_run", "simulation", "with_cooling", "words"]
