from __future__ import annotations

import collections
import time

CONTRACT = "gsd-proof-rehearsal-1"
CRITERION = "proof_rehearsal_criterion_1.json"
SIZES = (64, 256, 1024)
TOP = 4096
SEEDS = (0, 1, 2)
READ_AT = 1024
UNCLASSED = "no class in 185's record"
IDENTITY = ("analysis_version", "campaign_id", "candidate_id", "law", "n", "here", "hosts", "science", "seed_list",
            "source", "starts", "study", "via", "zone", "chains")


def readings_of(part: dict) -> list[dict]:
    return list(part.get("rungs") or [])


def designed(tree) -> set[str]:
    from graph_scale_dynamics.operations import study_design as SD
    return set(SD.designed_studies(tree))


def same(found, stored, digits: int | None) -> bool:
    import math
    if digits is None or not all(isinstance(v, float) for v in (found, stored)):
        return found == stored
    return math.isclose(found, stored, rel_tol=10.0 ** -digits, abs_tol=10.0 ** -digits)


def sources_of(part: dict, tree, study: str | None = None) -> dict[str, dict]:
    studies = designed(tree) if study is None else {str(study)} & designed(tree)
    chains = collections.defaultdict(set)
    for row in part.get("chains") or []:
        if row.get("ran", True) and row.get("run"):
            chains[(str(row["law"]), str(row.get("source")))].add((int(row["n"]), int(row["seed"])))
    wanted = {(n, seed) for n in SIZES for seed in SEEDS} | {(TOP, 0)}
    out = {}
    for row in readings_of(part):
        law, source = str(row.get("law")), str(row.get("source"))
        if (int(row.get("n") or 0) != READ_AT or int(row.get("seeds") or 0) != len(SEEDS)
                or str(row.get("study")) not in studies or law in out):
            continue
        if wanted <= chains.get((law, source), set()):
            out[law] = {"source": source, "study": str(row["study"]), "campaign_id": str(row.get("campaign_id"))}
    return out


def chosen(part: dict, tree, record: dict, count: int = 20, study: str | None = None) -> list[str]:
    usable = sources_of(part, tree, study)
    by_class: dict[str, list[str]] = collections.defaultdict(list)
    for law in sorted(usable):
        by_class[((record.get("laws") or {}).get(law) or {}).get("class_916") or UNCLASSED].append(law)
    order = sorted(by_class, key=lambda name: (name == UNCLASSED, -len(by_class[name]), name))
    out: list[str] = []
    depth = 0
    while len(out) < count and any(depth < len(by_class[name]) for name in order):
        for name in order:
            if depth < len(by_class[name]) and len(out) < count:
                out.append(by_class[name][depth])
        depth += 1
    return out


def longest_runs(jobs: list[dict], executions: dict) -> dict[str, str]:
    best: dict[str, tuple[int, str]] = {}
    for job in jobs:
        if int(job["n"]) != TOP:
            continue
        sweeps = int(((executions.get(job["run"]) or {}).get("execution") or {}).get("sweeps_multiplier") or 0)
        held = best.get(job["law"])
        if held is None or (sweeps, str(job["run"])) > held:
            best[job["law"]] = (sweeps, str(job["run"]))
    return {law: run for law, (_sweeps, run) in best.items()}


def at_the_top(job: dict, longest: dict[str, str] | None) -> bool:
    if longest is None:
        return job["seed"] == 0
    return str(job["run"]) == longest.get(job["law"])


def jobs_of(part: dict, laws: list[str], usable: dict[str, dict], *, longer: bool = False) -> tuple[dict, list[dict]]:
    from graph_scale_dynamics.operations import zone_bench
    spec = {"laws": {}, "executions": {}, "jobs": []}
    for law in laws:
        found = zone_bench.spec_of(part, law=law, to_n=TOP, source=usable[law]["source"])
        spec["laws"].update(found["laws"])
        spec["executions"].update(found["executions"])
        longest = longest_runs(found["jobs"], found["executions"]) if longer else None
        spec["jobs"] += [job for job in found["jobs"]
                         if (job["n"] in SIZES and job["seed"] in SEEDS) or (job["n"] == TOP and at_the_top(job, longest))]
    return spec, spec["jobs"]


def run_job(spec: dict, job: dict, engine: str, *, analyse: bool) -> dict:
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.measurements.analysis import analyze_envelope
    from graph_scale_dynamics.operations import zone_bench
    from graph_scale_dynamics.scaleflow.one_shot import analyze_one_shot_envelope, run_one_shot
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    held = spec["executions"][job["run"]]
    execution = held["execution"]
    one_shot = dict(execution["one_shot"])
    from graph_scale_dynamics.scaleflow.one_shot import PastBudgetBeforeAWholeChunk
    began = time.monotonic()
    try:
        envelope = run_one_shot(spec["laws"][job["law"]], int(job["n"]), int(job["seed"]), one_shot=one_shot,
                                initial_multiplier=int(execution.get("sweeps_multiplier") or 1),
                                record_points=int(held.get("record_points") or 240),
                                proposal_locality=float(execution.get("proposal_locality") or 0.0),
                                engine_contract_version=ENGINE_VERSION, simulate=simulate_of(engine))
    except PastBudgetBeforeAWholeChunk as exc:
        return {"law": job["law"], "n": int(job["n"]), "seed": int(job["seed"]), "chains": len(job["recorded"]),
                "to_the_bit": False, "apart": [], "refused": str(exc)[:300],
                "seconds": round(time.monotonic() - began, 3), "recorded_seconds": job.get("recorded_seconds"),
                "metrics": None}
    read = zone_bench.digests_of(envelope, int(job["n"]), (one_shot.get("work_unit") or {}).get("weights"))
    apart = []
    for start, recorded in sorted(job["recorded"].items()):
        mine = read.get(start) or {}
        for name in zone_bench.DIGEST:
            if recorded.get(name) is not None and recorded.get(name) != mine.get(name):
                apart.append({"start": start, "what": name, "recorded": recorded.get(name), "read": mine.get(name)})
    metrics = (analyze_one_shot_envelope(envelope, seed=int(job["seed"]), analyzer=analyze_envelope)[0]
               if analyse else None)
    return {"law": job["law"], "n": int(job["n"]), "seed": int(job["seed"]), "chains": len(job["recorded"]),
            "to_the_bit": not apart, "apart": apart[:12], "seconds": round(time.monotonic() - began, 3),
            "recorded_seconds": job.get("recorded_seconds"), "metrics": metrics}


def rung_apart(found: dict, stored: dict, digits: int | None = None) -> list[dict]:
    keys = sorted((set(found) & set(stored)) - set(IDENTITY))
    return [{"what": key, "recorded": stored[key], "read": found[key]} for key in keys
            if not same(found[key], stored[key], digits)]


def rungs_of(part: dict, usable: dict[str, dict], results: list[dict], digits: int | None = None) -> list[dict]:
    import math

    from graph_scale_dynamics.reporting import study_tables as T
    from graph_scale_dynamics.scaleflow.flow import rung_summary
    stored = {(str(row["law"]), int(row["n"]), str(row.get("source"))): row for row in readings_of(part)}
    by_rung: dict[tuple, list[dict]] = collections.defaultdict(list)
    for result in results:
        if result["metrics"] is not None:
            by_rung[(result["law"], result["n"])].append(result)
    out = []
    for (law, n), held in sorted(by_rung.items()):
        held = sorted(held, key=lambda result: result["seed"])
        row = stored.get((law, n, usable[law]["source"]))
        summary = rung_summary([result["metrics"] for result in held])
        mine = {key: (None if isinstance(value, float) and not math.isfinite(value) else value)
                for key, value in T.rung_row(usable[law]["campaign_id"], law, n, "", summary).items()}
        apart = ([{"what": "stored reading", "recorded": None, "read": "none"}] if row is None
                 else rung_apart(mine, row, digits))
        out.append({"law": law, "n": n, "seeds": [result["seed"] for result in held],
                    "compared": 0 if row is None else len((set(mine) & set(row)) - set(IDENTITY)),
                    "to_the_last_digit": not apart, "apart": apart[:12]})
    return out


def named_of(usable: dict[str, dict], prefixes: list[str]) -> tuple[list[str], list[str]]:
    laws = [law for law in sorted(usable) if any(law.startswith(str(prefix)) for prefix in prefixes)]
    missing = [str(prefix) for prefix in prefixes if not any(law.startswith(str(prefix)) for law in usable)]
    return laws, missing


def top_read(part: dict, results: list[dict], record: dict) -> list[dict]:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.observability import two_chains
    by_run: dict[tuple, list[dict]] = collections.defaultdict(list)
    for result in results:
        if int(result["n"]) == TOP and result.get("metrics") is not None:
            by_run[(result["law"], str(result.get("run")))].append(result)
    out = []
    for (law, run), held in sorted(by_run.items()):
        held = sorted(held, key=lambda result: result["seed"])
        entry = (part.get("laws") or {}).get(law) or {}
        rows = [{"n": TOP, "seed": result["seed"], "metrics": result["metrics"]} for result in held]
        found = S.enriched("916", two_chains.chains_per_rung(rows), TOP, wanted=C.wanted_degree(entry.get("spec")))
        mine = (found or {}).get("numbers") or {}
        stored = (entry.get("conditions") or {}).get("numbers") or {}
        apart = [{"start": start, "recorded": stored.get(start), "read": mine.get(start)}
                 for start in sorted(set(stored) | set(mine)) if stored.get(start) != mine.get(start)]
        line = {"law": law, "run": run, "seeds": [result["seed"] for result in held],
                "chains_to_the_bit": all(result["to_the_bit"] for result in held),
                "starts": len(set(stored) | set(mine)), "numbers_the_dex_s": bool(stored) and not apart,
                "numbers_apart": apart[:8]}
        held_words = ((record.get("laws") or {}).get(law) or {}).get("words")
        if found and held_words:
            read = "".join(record["letters"].get(str((found["starts"].get(name) or {}).get("state")), "?")
                           for name in C.ORDER)
            line["words"] = {"read": read, "record": held_words, "the_record_s": read == held_words}
        out.append(line)
    return out


def measured(part: dict, tree, record: dict, *, count: int = 20, engine: str = "rust", log=None,
             study: str | None = None, digits: int | None = None, named: list[str] | None = None,
             longer: bool = False) -> dict:
    from graph_scale_dynamics.operations import zone_bench
    part = zone_bench.rebuilt(part, tree)
    usable = sources_of(part, tree, study)
    laws, missing = named_of(usable, named) if named else (chosen(part, tree, record, count, study), [])
    spec, jobs = jobs_of(part, laws, usable, longer=longer)
    results = []
    for index, job in enumerate(jobs, start=1):
        result = run_job(spec, job, engine, analyse=job["n"] in SIZES or (longer and job["n"] == TOP))
        result["run"] = job["run"]
        results.append(result)
        if log is not None:
            log(f"{index}/{len(jobs)} law {job['law'][:12]} N={job['n']:,} seed {job['seed']}: "
                f"{'to the bit' if result['to_the_bit'] else 'apart'} in {result['seconds']:.1f} s")
    rungs = rungs_of(part, usable, [result for result in results if result["n"] in SIZES], digits)
    top = top_read(part, results, record) if longer else []
    for result in results:
        result.pop("metrics", None)
    return {"contract": CONTRACT, "engine": engine, "study": study, "digits": digits, "named": list(named or []),
            "named_not_runnable": missing, "longer": longer,
            "laws": [{"law": law, "class_916": ((record.get("laws") or {}).get(law) or {}).get("class_916"),
                      **usable[law]} for law in laws],
            "usable_laws": len(usable), "jobs": len(results), "chains": sum(r["chains"] for r in results),
            "jobs_to_the_bit": sum(1 for r in results if r["to_the_bit"]),
            "rungs": len(rungs), "rungs_to_the_last_digit": sum(1 for r in rungs if r["to_the_last_digit"]),
            "seconds": round(sum(r["seconds"] for r in results), 1),
            "recorded_seconds": round(sum(float(r.get("recorded_seconds") or 0.0) for r in results), 1),
            "results": results, "rung_results": rungs, "top": top}


def repeated(jobs: list[dict]) -> set[tuple]:
    seen = collections.Counter((job["law"], job["n"], job["seed"]) for job in jobs)
    return {key for key, count in seen.items() if count > 1}


def again(found: dict, part: dict, tree, *, engine: str = "rust", log=None) -> dict:
    from graph_scale_dynamics.operations import zone_bench
    part = zone_bench.rebuilt(part, tree)
    usable = {law["law"]: {key: law[key] for key in ("source", "study", "campaign_id")} for law in found["laws"]}
    spec, jobs = jobs_of(part, [law["law"] for law in found["laws"]], usable)
    twice = repeated(jobs)
    if any(n in SIZES for _law, n, _seed in twice):
        raise ValueError("a seed run twice below the read size: its rung would have to be read again")
    kept = [result for result in found["results"] if (result["law"], result["n"], result["seed"]) not in twice]
    redone = []
    for index, job in enumerate([job for job in jobs if (job["law"], job["n"], job["seed"]) in twice], start=1):
        result = run_job(spec, job, engine, analyse=False)
        result.pop("metrics", None)
        result["run"] = job["run"]
        redone.append(result)
        if log is not None:
            log(f"again {index}: law {job['law'][:12]} N={job['n']:,} seed {job['seed']} run {job['run'][:8]}: "
                f"{'to the bit' if result['to_the_bit'] else 'apart'} in {result['seconds']:.1f} s")
    results = kept + redone
    return dict(found, results=results, jobs=len(results), chains=sum(r["chains"] for r in results),
                jobs_to_the_bit=sum(1 for r in results if r["to_the_bit"]),
                seeds_run_twice=sorted([law, n, seed] for law, n, seed in twice), run_again=len(redone),
                pairing=("each run paired with its own record (operations/zone_bench.spec_of keys a job by its "
                         "execution since 952): a seed run twice under two executions is two runs, each against "
                         "its own chains"))


def judged(found: dict, criterion: dict) -> dict:
    holds = {"R1": found["jobs"] > 0 and found["jobs_to_the_bit"] == found["jobs"],
             "R2": found["rungs"] > 0 and found["rungs_to_the_last_digit"] == found["rungs"]}
    return dict({key: value for key, value in found.items() if key not in ("results", "rung_results")},
                criterion=criterion["contract"], holds=holds, passes=all(holds.values()),
                apart=[r for r in found["results"] if not r["to_the_bit"]][:20],
                rungs_apart=[r for r in found["rung_results"] if not r["to_the_last_digit"]][:20],
                rung_results=[{k: r[k] for k in ("law", "n", "seeds", "compared", "to_the_last_digit")}
                              for r in found["rung_results"]])
