from __future__ import annotations

from graph_scale_dynamics.infrastructure.json_values import normalize_json as _finite

from array import array
from collections import Counter

from graph_scale_dynamics.domain import chain_list as CL


COMPACT_SCHEMA = "compact-simulation-evidence-v3"
COMPACT_SCHEMAS = ("compact-simulation-evidence-v1", "compact-simulation-evidence-v2", COMPACT_SCHEMA)
TERMINAL_KEPT = ("reason", "classification", "passes_in_a_row", "passes_required", "final_multiplier", "branch",
                 "floor", "under_its_floor", "floor_read", "quiet")


def along_points(checks) -> dict | None:
    from graph_scale_dynamics.observability.along import points_of
    found = points_of(checks)
    return found or None


def kept_terminal(terminal) -> dict | None:
    if not isinstance(terminal, dict) or not terminal:
        return None
    kept = {key: terminal[key] for key in TERMINAL_KEPT if key in terminal}
    codes = [{"code": str(f.get("code")), **({"chains": [str(c) for c in f["chains"]]}
                                             if isinstance(f.get("chains"), list) else {})}
             for f in terminal.get("failures") or [] if isinstance(f, dict) and f.get("code")]
    cut = sorted(str(name) for name in ((terminal.get("work") or {}).get("cut_alone") or {}))
    return dict(kept, **({"failures": codes} if codes else {}), **({"cut_alone": cut} if cut else {}))


def degree_histogram(n: int, edges, *, compact: bool = False) -> dict[str, int]:
    if compact:
        degrees = array("I" if n <= 0xFFFFFFFF else "Q", [0]) * n
    else:
        degrees = [0] * n
    for u, v in edges or []:
        degrees[int(u)] += 1
        degrees[int(v)] += 1
    return {str(k): int(v) for k, v in sorted(Counter(degrees).items())}


def compact_payload(envelope: dict, histograms: dict[str, dict]) -> dict:
    return _finite({
        "schema": COMPACT_SCHEMA,
        "source_schema": envelope.get("schema"),
        "engine_version": envelope.get("engine_version"),
        "producer_engine_version": envelope.get("producer_engine_version"),
        "job_id": envelope.get("job_id"),
        "candidate_id": envelope.get("candidate_id"),
        "candidate_fingerprint": envelope.get("candidate_fingerprint"),
        "execution_spec_hash": envelope.get("execution_spec_hash"),
        "n": int(envelope["n"]),
        "seed": envelope.get("seed"),
        "sweeps": envelope.get("sweeps"),
        "cumulative_sweeps": envelope.get("cumulative_sweeps", envelope.get("sweeps")),
        "sweeps_multiplier": envelope.get("sweeps_multiplier", 1),
        "continued_from_sweeps": envelope.get("continued_from_sweeps", 0),
        "dynamics_declared": envelope.get("dynamics_declared"),
        "proposal_model": envelope.get("proposal_model"),
        "random_streams": envelope.get("random_streams"),
        "chains": [dict(record, degree_histogram=histograms.get(record.get("start"))) for record in
                   CL.records(envelope)],
        "trajectory_diagnostics": envelope.get("trajectory_diagnostics"),
        "provenance": envelope.get("provenance"),
        "execution_provenance": envelope.get("execution_provenance"),
        "wall_seconds": envelope.get("wall_seconds"),
        "rung_terminal": kept_terminal(envelope.get("rung_terminal")),
        "along": along_points(envelope.get("sampling_checkpoints")),
        "course": envelope.get("course") if isinstance(envelope.get("course"), dict) else None,
        "discarded_raw_fields": ["sampling_checkpoint"],
    })


CHAIN_FINAL = ("edge_count", "peak_edge_count", "max_degree", "mean_degree", "energy")


def chain_summaries(compact: dict, timing: dict | None = None) -> list[dict]:
    from graph_scale_dynamics.observability.course import looks_of_chain
    from graph_scale_dynamics.scaleflow import certified
    terminal, whole = compact.get("rung_terminal") or {}, (timing or {}).get("chain_seconds") or {}
    out = []
    for chain in compact.get("chains") or []:
        final = chain.get("final") if isinstance(chain.get("final"), dict) else {}
        termination = chain.get("termination")
        out.append(_finite({
            "start": chain.get("start"), "init": chain.get("init"), "skipped": bool(chain.get("skipped")),
            "ended": bool(chain.get("ended")),
            "termination": termination.get("reason") if isinstance(termination, dict) else termination,
            "accepted_moves": chain.get("accepted_moves"), "seconds": chain.get("seconds"),
            "whole_seconds": whole.get(str(chain.get("start"))), "run_ended": terminal.get("reason"),
            "certified": certified.refusal_of(terminal) is None, "looks": looks_of_chain(compact, chain.get("start")),
            "final": {key: final.get(key) for key in CHAIN_FINAL if key in final},
            "parts": (chain.get("accounting") or {}).get("parts")}))
    return out


def compact_raw_envelope(envelope: dict) -> dict:
    n = int(envelope["n"])
    return compact_payload(envelope, {block.get("start"): degree_histogram(n, block.get("edge_list"))
                                      for block in CL.blocks(envelope)})
