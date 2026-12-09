from __future__ import annotations

import collections
import gzip
import hashlib
import json
import math
from pathlib import Path

CONTRACT = "gsd-certificate-audit-1"
DESIGN = "study_187_design.json"
CRITERION = "certificate_audit_criterion_1.json"
LAWS = "certificate_audit_1_laws.json"
RUNS = "certificate_audit_1_runs.json"
CAPS = (64, 256)
LAST_CHUNK = "last_chunk"
LATE_RUN = "late_run"
WINDOWS = (LAST_CHUNK, LATE_RUN)
ABSOLUTE = "absolute"
SPREAD = "spread"
STRUCTURES = (ABSOLUTE, SPREAD)
LAG_ONE = "lag_one"
BY_TAU = "tau"
DRIFTS = (LAG_ONE, BY_TAU)
STRUCTURE = ("mean_degree", "connected_fraction", "two_core_fraction", "largest_component_cycle_rank_density")


def spec_187() -> dict:
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.resources import committed
    raw = committed.path(DESIGN).read_bytes()
    design = dict(json.loads(raw), sha256=hashlib.sha256(raw).hexdigest(),
                  path=f"graph_scale_dynamics/resources/readings/{DESIGN}")
    return SD.campaign_spec(design, control.shipped_spec(), design["campaigns"][0], 0)


def er_c0(n: int, mean_degree: float) -> float:
    return math.log((n - 1) / float(mean_degree) - 1.0)


def er_law(c0: float) -> dict:
    return {"dsl_version": 1, "init": "empty",
            "dynamics": {"kind": "equilibrium", "beta": 1.0, "sweeps": 12,
                         "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}},
            "terms": [{"op": "edge_count", "params": {}, "coeff": {"c0": round(float(c0), 6), "scale": "one"}}]}


def er_known(n: int, c0: float) -> dict:
    p = 1.0 / (1.0 + math.exp(float(c0)))
    pairs = n * (n - 1) / 2.0
    return {"p": p, "mean_degree": (n - 1) * p, "sd": 2.0 * math.sqrt(pairs * p * (1.0 - p)) / n}


def policy(spec: dict, n: int, law: dict, cap: int, window: str = LAST_CHUNK, structure: str = ABSOLUTE,
           drift: str = LAG_ONE) -> dict:
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    return dict(one_shot_policy(spec, int(n), dsl.fingerprint(law), law), work_budget=10 ** 15,
                max_sweeps_multiplier=int(cap), certificate_window=window,
                cycle_density_from_spread=structure == SPREAD, drift_widening=drift)


def _chain_end(envelope: dict, name: str) -> dict:
    from graph_scale_dynamics.domain import chain_list as CL
    final = CL.record(envelope, name).get("final") or {}
    out = {key: final.get(key) for key in ("mean_degree", "edge_count", "connected_fraction", "two_core_fraction",
                                           "energy") if isinstance(final.get(key), (int, float))}
    energy = CL.block(envelope, name).get("energy")
    if isinstance(energy, (int, float)):
        out["energy"] = energy
    return out


def _check(row: dict) -> dict:
    cert = row.get("certificate") or {}
    chains = {name: {"effective_samples": (value or {}).get("effective_samples"),
                     "tau_int_sweeps": (value or {}).get("tau_int_sweeps"),
                     "stationarity_drift": (value or {}).get("stationarity_drift")}
              for name, value in (cert.get("chains") or {}).items()}
    rest = ((cert.get("at_rest") or {}).get("chains") or {})
    return {"multiplier": row.get("multiplier"), "passed": bool(row.get("passed")),
            "codes": sorted(collections.Counter(str(f.get("code")) for f in row.get("failures") or []).items()),
            "details": [str(f.get("detail"))[:200] for f in (row.get("failures") or [])][:12],
            "chains": chains, "structural_split": cert.get("structural_split"),
            "rest": {name: {key: value.get(key) for key in ("at_rest", "late_descent_share", "late_descent",
                                                            "whole_descent", "decreases_per_node",
                                                            "late_accepted_per_node")}
                     for name, value in rest.items()}}


def run_once(law: dict, n: int, seed: int, cap: int, spec: dict, simulate, *, window: str = LAST_CHUNK,
             structure: str = ABSOLUTE, drift: str = LAG_ONE) -> dict:
    from graph_scale_dynamics.domain import chain_list as CL
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    envelope = run_one_shot(law, int(n), int(seed), one_shot=policy(spec, n, law, cap, window, structure, drift),
                            initial_multiplier=4, simulate=simulate)
    terminal = envelope.get("rung_terminal") or {}
    names = [CL.FROM_EMPTY, CL.GIVEN, *CL.more_names(envelope)]
    return {"n": int(n), "seed": int(seed), "cap": int(cap), "window": window, "structure": structure, "drift": drift,
            "reason": terminal.get("reason"),
            "classification": terminal.get("classification"), "passes": terminal.get("passes_in_a_row"),
            "final_multiplier": terminal.get("final_multiplier"),
            "checks": [_check(row) for row in envelope.get("sampling_checkpoints") or []],
            "ends": {str(name): _chain_end(envelope, name) for name in names},
            "alone": each_start_alone(envelope, names)}


def each_start_alone(envelope: dict, names: list) -> dict:
    from graph_scale_dynamics.scaleflow import certified
    from graph_scale_dynamics.scaleflow.one_shot import cut_alone_of
    metrics = {"health": {"rung_terminal": envelope.get("rung_terminal"),
                          "sampling_checkpoints": envelope.get("sampling_checkpoints")},
               **({"ended_at_its_room": sorted(cut_alone_of(envelope))} if cut_alone_of(envelope) else {})}
    rows = [row for row in envelope.get("sampling_checkpoints") or [] if isinstance(row, dict)]
    out = {}
    for name in names:
        found = certified.chain_alone(metrics, str(name))
        codes = {str(f.get("code")) for row in rows[-certified.PASSES_REQUIRED:]
                 for f in certified.failing(row.get("failures"), str(name))}
        out[str(name)] = {"certified": bool(found["certified"]), "checks": len(rows),
                          **({"why": sorted(codes)} if not found["certified"] else {})}
    return out


def _rows(raw: bytes):
    for line in gzip.decompress(raw).decode("utf-8").splitlines():
        if line.strip():
            yield json.loads(line)


def sample_from_bundle(bundle: Path, *, n: int, count: int) -> dict:
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.research import certified_census as C
    found = D.files(Path(bundle), ("study.json", "tables/laws.ndjson.gz", "tables/decisions.ndjson.gz"))
    laws = {str(row["candidate_id"]): row for row in _rows(found["tables/laws.ndjson.gz"])}
    sizes = C.latest_sizes(_rows(found["tables/decisions.ndjson.gz"]))
    out = {}
    for regime in ("equilibrium", "zero_temperature"):
        held = sorted((hashlib.sha256(law.encode("utf-8")).hexdigest(), law) for (law, size), row in sizes.items()
                      if size == int(n) and (laws.get(law) or {}).get("regime") == regime
                      and row["ends"] and all(end == "ceiling" for end in row["ends"]))
        out[regime] = [{"law": law, "code": laws[law].get("code"), "spec": laws[law].get("spec"),
                        "ends_in_187": sizes[(law, int(n))]["ends"]} for _, law in held[:int(count)]]
    return {"contract": CONTRACT, "bundle": Path(bundle).name, "n": int(n),
            "drawn": "every law of the regime whose latest record at this size has every seed at the ceiling, in the "
                     "order of the sha256 of its id, the first of each regime", "laws": out}


__all__ = ["ABSOLUTE", "BY_TAU", "CAPS", "DRIFTS", "LAG_ONE", "CONTRACT", "LAST_CHUNK", "LATE_RUN", "SPREAD", "STRUCTURES", "WINDOWS", "CRITERION", "LAWS", "RUNS", "STRUCTURE", "er_c0", "er_known", "er_law", "policy",
           "run_once", "sample_from_bundle", "spec_187"]
