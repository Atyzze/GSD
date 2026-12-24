from __future__ import annotations

KEY, CONTRACT = "one_run", "gsd-one-run-1"
NO_LENGTH, NO_LIMIT = 2 ** 40, 2 ** 60
SAID = ("a seed is one run, from its start to the point where its graph has settled or hits the degree cap; no length and no amount of work ends it, so no run is recorded unsettled and none is made twice. "
        "One that takes long gives its place up to others, its state saved, and goes on from that very move later")


def asked(spec: dict | None) -> bool:
    return ((spec or {}).get("limits") or {}).get(KEY) == CONTRACT


def without_end(spec: dict | None, policy: dict) -> dict:
    return dict(policy, max_sweeps_multiplier=NO_LENGTH, work_budget=NO_LIMIT) if asked(spec) else policy


def has_no_limit(units) -> bool:
    return isinstance(units, (int, float)) and not isinstance(units, bool) and units >= NO_LIMIT


def problems(limits: dict) -> list[str]:
    from graph_scale_dynamics.scaleflow import settled
    if limits.get(KEY) is None:
        return []
    if limits[KEY] != CONTRACT:
        return [f"limits.{KEY} is {CONTRACT} in this build"]
    return [] if limits.get(settled.KEY) == settled.CONTRACT else [f"limits.{KEY} needs limits.{settled.KEY}: a run with no limit ends only where its graph has settled"]


__all__ = ["CONTRACT", "KEY", "NO_LENGTH", "NO_LIMIT", "SAID", "asked", "has_no_limit", "problems", "without_end"]
