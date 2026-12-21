from __future__ import annotations

from graph_scale_dynamics.domain import chain_list as CL
from graph_scale_dynamics.observability import meeting_reading

CONTRACT = "gsd-seed-of-starts-1"
SAID = ("a seed as every reading takes it: the runs of its starts, each a job of its own, put side by side; what is said of the seed as a "
        "whole (its probes, its degrees, its ending) is said of its run from empty, each start's own ending stands under its name, every "
        "check says whose it is, and whether another start agrees with empty is read here, from the late half of each run, and asked of none")
NOT_RUN = {"valid": False, "refusal": "NOT_RUN", "reason": "no run from empty at this seed"}
BY_START = ("chain_probes", "census", "curvature", "move_accounting", "accepted_moves")
ENDS = ("ended_at_cap", "ended_at_its_room")


def metrics_of_run(envelope: dict, *, seed: int, analyzer=None) -> tuple[dict, dict]:
    from graph_scale_dynamics.observability.chain_mixing import seed_chain_moments
    from graph_scale_dynamics.observability.chains_course import seed_chains_course
    from graph_scale_dynamics.scaleflow.one_shot import analyze_one_shot_envelope
    metrics, curves = analyze_one_shot_envelope(envelope, seed=int(seed), analyzer=analyzer)
    metrics["chain_mixing"] = seed_chain_moments(envelope)
    metrics["meeting_side"] = meeting_reading.side_of_run(envelope, metrics.get("census"))
    metrics["chains_course"] = seed_chains_course(envelope)
    return metrics, curves


def start_of_metrics(metrics: dict | None) -> str | None:
    found = (((metrics or {}).get("health") or {}).get("rung_terminal") or {}).get("start")
    return None if found is None else str(found)


def multiplier_of(row: dict) -> int:
    health = (row.get("metrics") or {}).get("health") or {}
    return int((health.get("equilibration") or {}).get("sweeps_multiplier") or health.get("sweeps_multiplier") or 1)


def _certificates(parts: dict[str, dict]) -> dict | None:
    found = {name: ((metrics.get("health") or {}).get("equilibration")) for name, metrics in parts.items()}
    held = {name: cert for name, cert in found.items() if isinstance(cert, dict)}
    if not held:
        return None
    base = dict(held.get(CL.FROM_EMPTY) or next(iter(held.values())))
    base["chains"] = {name: chain for cert in held.values() for name, chain in (cert.get("chains") or {}).items()}
    base["decide"] = [name for cert in held.values() for name in cert.get("decide") or []]
    base["left_out"] = {name: why for cert in held.values() for name, why in (cert.get("left_out") or {}).items()}
    return base


def _rest(parts: dict[str, dict]) -> dict | None:
    held = {name: (metrics.get("health") or {}).get("at_rest") for name, metrics in parts.items()}
    held = {name: rest for name, rest in held.items() if isinstance(rest, dict)}
    if not held:
        return None
    base = dict(held.get(CL.FROM_EMPTY) or next(iter(held.values())))
    base["chains"] = {name: row for rest in held.values() for name, row in (rest.get("chains") or {}).items()}
    return base


def _checks(parts: dict[str, dict]) -> list[dict]:
    rows = [dict(row, start=name) for name, metrics in parts.items()
            for row in (metrics.get("health") or {}).get("sampling_checkpoints") or [] if isinstance(row, dict)]
    return sorted(rows, key=lambda row: (float(row.get("cumulative_sweeps") or 0.0), row["start"]))


def joined_metrics(parts: dict[str, dict]) -> dict:
    lead = parts.get(CL.FROM_EMPTY)
    out = dict(lead) if lead is not None else {
        "analysis_version": next(iter(parts.values())).get("analysis_version"),
        "health": dict((next(iter(parts.values())).get("health") or {})),
        **{probe: dict(NOT_RUN) for probe in ("d_V", "d_s", "d_B", "d_w")}}
    for key in BY_START:
        if any(key in metrics for metrics in parts.values()):
            out[key] = {name: value for metrics in parts.values() for name, value in (metrics.get(key) or {}).items()}
    for key in ENDS:
        found = sorted({name for metrics in parts.values() for name in metrics.get(key) or []})
        out.pop(key, None)
        if found:
            out[key] = found
    mixing = [metrics.get("chain_mixing") or {} for metrics in parts.values()]
    out["chain_mixing"] = {**{key: value for found in mixing for key, value in found.items()},
                           "chain_seconds": {name: seconds for found in mixing for name, seconds in (found.get("chain_seconds") or {}).items()}}
    if any("chains_course" in metrics for metrics in parts.values()):
        out["chains_course"] = {key: value for name, metrics in parts.items()
                                for key, value in (metrics.get("chains_course") or {}).items() if key == name or key not in parts}
    out["work"] = sum(int(metrics.get("work") or 0) for metrics in parts.values())
    out["work_parts"] = {key: sum(int((metrics.get("work_parts") or {}).get(key) or 0) for metrics in parts.values())
                         for key in sorted({key for metrics in parts.values() for key in metrics.get("work_parts") or {}})}
    descents = [metrics.get("descent") for metrics in parts.values() if isinstance(metrics.get("descent"), dict)]
    if descents:
        out["descent"] = dict(descents[0], chains={name: row for found in descents for name, row in (found.get("chains") or {}).items()})
    health = dict(out.get("health") or {})
    health["equilibration"], health["at_rest"], health["sampling_checkpoints"] = _certificates(parts), _rest(parts), _checks(parts)
    health["starts"] = {name: {"rung_terminal": (metrics.get("health") or {}).get("rung_terminal"),
                               "sweeps_multiplier": (metrics.get("health") or {}).get("sweeps_multiplier"),
                               "structural_trend": (metrics.get("health") or {}).get("structural_trend")}
                        for name, metrics in parts.items()}
    out["health"] = health
    out.pop("meeting_side", None)
    out.update(meeting_reading.of_starts({name: metrics.get("meeting_side") for name, metrics in parts.items()}))
    out["probe_seconds"] = {key: round(sum(float((metrics.get("probe_seconds") or {}).get(key) or 0.0) for metrics in parts.values()), 6)
                            for key in sorted({key for metrics in parts.values() for key in metrics.get("probe_seconds") or {}})}
    return out


def joined(rows: list[dict]) -> list[dict]:
    out, seeds = [], {}
    for row in rows:
        start = row.get("start")
        if start is None:
            out.append(row)
            continue
        held = seeds.setdefault((row.get("candidate_id"), int(row["n"]), int(row["seed"])), {})
        if start not in held or multiplier_of(row) >= multiplier_of(held[start]):
            held[start] = row
    for held in seeds.values():
        lead = held.get(CL.FROM_EMPTY) or next(iter(held.values()))
        out.append(dict(lead, metrics=joined_metrics({name: row["metrics"] for name, row in held.items()}), start=None,
                        starts={name: {key: row.get(key) for key in ("analysis_id", "input_artifact", "curves_artifact", "created_utc")}
                                for name, row in held.items()}))
    return sorted(out, key=lambda row: (int(row["n"]), int(row["seed"])))


__all__ = ["CONTRACT", "SAID", "joined", "joined_metrics", "metrics_of_run", "start_of_metrics"]
