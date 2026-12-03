from __future__ import annotations

import collections
import gzip
import json
from pathlib import Path

CONTRACT = "gsd-islands-effect-1"
DIGEST = ("termination", "final_edges", "peak_edges", "max_degree", "moves", "accepted_moves", "work_units")


def _rows(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def coupled(root: Path, *, at_most_n: int) -> list[dict]:
    jobs: dict[str, dict] = {}
    for row in _rows(Path(root) / "tables" / "chains.ndjson.gz"):
        if int(row.get("n") or 0) > int(at_most_n) or row.get("evidence") not in (None, "compact"):
            continue
        job = jobs.setdefault(str(row["job_id"]), {
            "job_id": str(row["job_id"]), "campaign_id": str(row["campaign_id"]), "law": str(row["candidate_id"]),
            "n": int(row["n"]), "seed": int(row["seed"]), "replicate": int(row.get("replicate") or 0),
            "multiplier": int(row.get("sweeps_multiplier") or 1), "recorded": {}, "skipped": [], "capped": False})
        if row.get("ran"):
            job["recorded"][str(row["chain"])] = {name: row.get(name) for name in DIGEST}
        else:
            job["skipped"].append(str(row["chain"]))
        if row["chain"] == "empty" and row.get("ended_at_cap"):
            job["capped"] = True
    return sorted((job for job in jobs.values() if job["capped"] and job["skipped"]),
                  key=lambda job: (job["n"], job["campaign_id"], job["law"], job["seed"]))


def chosen(found: list[dict], per_size: int) -> list[dict]:
    out, laws = [], collections.defaultdict(set)
    for job in found:
        if len(laws[job["n"]]) >= int(per_size) or job["law"] in laws[job["n"]]:
            continue
        laws[job["n"]].add(job["law"])
        out.append(job)
    return out


def campaigns_of(root: Path) -> dict[str, int]:
    study = json.loads((Path(root) / "study.json").read_text(encoding="utf-8"))
    return {str(c["campaign_id"]): int((c.get("study_design") or {})["campaign"])
            for c in study.get("campaigns") or [] if (c.get("study_design") or {}).get("campaign") is not None}


def specs_of(root: Path, laws: set[str]) -> dict[str, dict]:
    return {str(row["candidate_id"]): row["spec"] for row in _rows(Path(root) / "tables" / "laws.ndjson.gz")
            if str(row["candidate_id"]) in laws and row.get("spec")}


def run_one(law: dict, job: dict, campaign_spec: dict, engine: str, policy: str | None) -> dict:
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.operations import zone_bench
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    one_shot = one_shot_policy(campaign_spec, job["n"], job["law"], law)
    if policy is not None:
        one_shot["seed_policy"] = policy
    envelope = run_one_shot(law, job["n"], job["seed"], one_shot=one_shot, initial_multiplier=job["multiplier"],
                            record_points=240, engine_contract_version=ENGINE_VERSION, simulate=simulate_of(engine))
    return zone_bench.digests_of(envelope, job["n"], (one_shot.get("work_unit") or {}).get("weights"))


def one(job: dict, law: dict, campaign_spec: dict, engine: str) -> dict:
    tied = run_one(law, job, campaign_spec, engine, None)
    alone = run_one(law, job, campaign_spec, engine, "islands")
    to_the_bit = all(tied.get(name) == recorded for name, recorded in job["recorded"].items())
    same = sorted(name for name in job["recorded"] if alone.get(name) == tied.get(name))
    ran = {name: alone[name] for name in job["skipped"] if alone.get(name) and alone[name].get("moves")}
    return {key: job[key] for key in ("job_id", "campaign_id", "law", "n", "seed", "multiplier", "skipped")} | {
        "recorded": sorted(job["recorded"]), "tied_to_the_bit": to_the_bit, "tied_skipped": sorted(name for name in job["skipped"]
                                                               if not (tied.get(name) or {}).get("moves")),
        "the_same_as_islands": same, "run_as_islands": sorted(ran), "new": ran}


def measured(root: Path, tree: Path, *, at_most_n: int, per_size: int, engine: str) -> dict:
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study_design as SD
    root = Path(root)
    found = coupled(root, at_most_n=at_most_n)
    picked = chosen(found, per_size)
    index = campaigns_of(root)
    design = SD.design_for(Path(tree), str(json.loads((root / "study.json").read_text(encoding="utf-8"))["study_id"]))
    laws = specs_of(root, {job["law"] for job in picked})
    results = []
    for job in picked:
        place = index.get(job["campaign_id"])
        if place is None or job["law"] not in laws:
            continue
        spec = SD.campaign_spec(design, control.shipped_spec(), design["campaigns"][place], place)
        results.append(one(job, laws[job["law"]], spec, engine))
    return {"contract": CONTRACT, "bundle": root.name, "engine": engine, "at_most_n": int(at_most_n),
            "coupled_seeds": len(found), "by_size": {str(n): c for n, c in
                                                     sorted(collections.Counter(j["n"] for j in found).items())},
            "run": len(results), "tied_to_the_bit": sum(1 for r in results if r["tied_to_the_bit"]),
            "recorded_chains": sum(len(r["recorded"]) for r in results),
            "recorded_chains_the_same": sum(len(r["the_same_as_islands"]) for r in results),
            "chains_skipped_tied": sum(len(r["skipped"]) for r in results),
            "chains_run_only_as_islands": sum(len(r["run_as_islands"]) for r in results), "results": results}
