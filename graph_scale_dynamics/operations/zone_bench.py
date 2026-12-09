from __future__ import annotations

import hashlib
import json
import time

CONTRACT = "gsd-zone-bench-1"
SPEC_CONTRACT = "gsd-zone-bench-spec-1"
DIGEST = ("termination", "final_edges", "peak_edges", "max_degree", "moves", "accepted_moves", "work_units")
PAGE = 2000


def key_of(execution: dict) -> str:
    raw = json.dumps(execution, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    return hashlib.blake2b(raw, digest_size=10).hexdigest()


def execution_of(job: dict) -> dict:
    return {"execution": dict(job.get("execution") or {}), "record_points": int(job.get("record_points", 240)),
            "engine_version": job.get("engine_version")}


def executions_of(repo, campaign_ids, laws=None) -> tuple[dict[str, str], dict[str, dict]]:
    only = sorted(str(law) for law in laws) if laws is not None else None
    by_job: dict[str, str] = {}
    held: dict[str, dict] = {}
    if only is not None and not only:
        return by_job, held
    among = f"AND candidate_id IN ({','.join('?' for _ in only)}) " if only else ""
    for campaign in campaign_ids:
        after = ""
        while True:
            rows = repo.conn.execute(
                "SELECT job_id, spec_json FROM jobs WHERE campaign_id=? AND kind='simulate' AND status='done' "
                "AND job_id>? " + among + "ORDER BY job_id LIMIT ?",
                (str(campaign), after, *(only or ()), PAGE)).fetchall()
            if not rows:
                break
            for row in rows:
                try:
                    job = json.loads(row["spec_json"] or "{}")
                except (TypeError, ValueError):
                    continue
                if not isinstance(job, dict) or not isinstance(job.get("execution"), dict):
                    continue
                found = execution_of(job)
                key = key_of(found)
                held.setdefault(key, dict(found, key=key))
                by_job[str(row["job_id"])] = key
            after = str(rows[-1]["job_id"])
    return by_job, held


def digest(row: dict) -> dict:
    return {name: row.get(name) for name in DIGEST}


def digests_of(envelope: dict, n: int, weights: dict | None) -> dict[str, dict]:
    from graph_scale_dynamics.artifact_store.retention import compact_raw_envelope
    from graph_scale_dynamics.reporting import study_tables as T
    out = {}
    for chain in compact_raw_envelope(envelope).get("chains") or []:
        final = chain.get("final") if isinstance(chain.get("final"), dict) else {}
        work = T.chain_work(chain, weights)
        out[str(chain.get("start"))] = {"termination": T._termination(chain.get("termination")),
                                        "final_edges": final.get("edge_count"),
                                        "peak_edges": final.get("peak_edge_count"),
                                        "max_degree": final.get("max_degree"), "moves": work["moves"],
                                        "accepted_moves": work["accepted_moves"], "work_units": work["work_units"]}
    return out


def sampled(part: dict, count: int) -> list[str]:
    laws = part.get("laws") or {}
    ran = sorted({str(row["law"]) for row in part.get("chains") or [] if str(row.get("law")) in laws
                  and row.get("run") in (part.get("executions") or {})})
    if count <= 0 or not ran:
        return []
    step = max(1, len(ran) // int(count))
    return ran[::step][:int(count)]


def laws_of(part: dict, *, zone: int | None = None, law: str | None = None, central: bool = False,
            zones=None, sample: int | None = None) -> list[str]:
    laws = part.get("laws") or {}
    if sample is not None:
        found = sampled(part, int(sample))
        if not found:
            raise ValueError("the dex holds no law with a run it records the execution of")
        return found
    if law is not None:
        found = next((name for name in laws if name.startswith(str(law))), str(law))
        if found not in laws:
            raise ValueError(f"the dex holds no law {law}")
        return [found]
    wanted = [int(number) for number in zones] if zones is not None else [int(zone or 0)]
    by_number = {int(z.get("zone") or 0): z for z in part.get("zones") or []}
    chosen: list[str] = []
    for number in wanted:
        held = by_number.get(number)
        if held is None:
            raise ValueError(f"the dex holds no zone {number}")
        centre = str((held.get("central") or {}).get("law") or held.get("centre") or "")
        among = [name for name in (held.get("laws") or {}) if name in laws]
        if centre in laws:
            among = [centre] + [name for name in among if name != centre]
        chosen.extend(name for name in (among[:1] if central else among) if name not in chosen)
    if not chosen:
        raise ValueError(f"zone{'s' if len(wanted) > 1 else ''} {', '.join(map(str, wanted))} hold no law the dex "
                         "has a spec of")
    return chosen


def zones_of_class(document: dict, name: str) -> list[int]:
    found = (document.get("classes") or {}).get("found") or {}
    for entry in found.get("classes") or []:
        if str(entry.get("name")) == str(name):
            return [int(z.get("zone") if isinstance(z, dict) else z) for z in entry.get("zones") or []]
    raise ValueError(f"the dex's register finds no class {name}")


def spec_of(part: dict, *, zone: int | None = None, law: str | None = None, to_n: int | None = None,
            source: str | None = None, central: bool = False, zones=None, of_class: str | None = None,
            sample: int | None = None) -> dict:
    laws = part.get("laws") or {}
    chosen = laws_of(part, zone=zone, law=law, central=central, zones=zones, sample=sample)
    among = set(chosen)
    executions = part.get("executions") or {}
    jobs: dict[tuple, dict] = {}
    missing = 0
    for row in part.get("chains") or []:
        if str(row.get("law")) not in among or not row.get("ran", True):
            continue
        if to_n is not None and int(row.get("n") or 0) > int(to_n):
            continue
        if source is not None and str(row.get("source")) != str(source):
            continue
        key = row.get("run")
        if not key or key not in executions:
            missing += 1
            continue
        job = jobs.setdefault((str(row["law"]), str(row.get("source")), str(row.get("campaign_id")), int(row["n"]),
                               int(row["seed"]), int(row.get("replicate") or 0), str(key)),
                              {"law": str(row["law"]), "n": int(row["n"]), "seed": int(row["seed"]),
                               "replicate": int(row.get("replicate") or 0), "source": row.get("source"),
                               "campaign_id": row.get("campaign_id"), "run": key, "recorded": {},
                               "recorded_seconds": 0.0, "host": row.get("host")})
        job["recorded"][str(row.get("chain"))] = digest(row)
        job["recorded_seconds"] = round(job["recorded_seconds"] + float(row.get("seconds") or 0.0), 3)
    return {"contract": SPEC_CONTRACT, "zone": zone, "zones": [int(z) for z in zones] if zones is not None else None,
            "class": of_class, "sample": sample, "law": chosen[0], "laws": {name: laws[name]["spec"] for name in chosen},
            "science": (part.get("science") or {}).get("sha256"), "dex": part.get("name"),
            "executions": {key: executions[key] for key in sorted({job["run"] for job in jobs.values()})},
            "jobs": sorted(jobs.values(), key=lambda job: (job["n"], chosen.index(job["law"]), job["seed"],
                                                           str(job["source"]), str(job["run"]))),
            "without_execution": missing}


def campaign_spec_of(design: dict, tree, campaign_id: str) -> dict | None:
    from pathlib import Path

    from graph_scale_dynamics.operations import study_design as SD
    base = json.loads((Path(tree) / "graph_scale_dynamics" / "resources" / "configs" / "campaign_engine_survey.json")
                      .read_text(encoding="utf-8"))
    base = SD.without_terms(design, base, log=lambda *_a: None)
    count = len(design.get("campaigns") or [])
    number = int(campaign_id) if str(campaign_id).isdigit() else 0
    if number == count + 1 and SD.dex_entry(design) is not None:
        spec = SD.campaign_spec(design, base, SD.dex_entry(design), count)
        return SD.ladder_to(spec, design, SD.verify_level(design))
    if 1 <= number <= count:
        return SD.campaign_spec(design, base, SD.entry_of(design, number - 1), number - 1)
    return None


def rebuilt(part: dict, tree, *, sources=None) -> dict:
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    laws = part.get("laws") or {}
    only = {str(name) for name in sources} if sources is not None else None
    executions = dict(part.get("executions") or {})
    designs: dict[str, dict | None] = {}
    specs: dict[tuple, dict | None] = {}
    chains = []
    for row in part.get("chains") or []:
        study = str(row.get("study") or "")
        if (row.get("run") or str(row.get("law")) not in laws or not study
                or (only is not None and str(row.get("source")) not in only)):
            chains.append(row)
            continue
        if study not in designs:
            designs[study] = SD.design_for(tree, study)
        campaign = (study, str(row.get("campaign_id")))
        if campaign not in specs:
            specs[campaign] = None if designs[study] is None else campaign_spec_of(designs[study], tree, campaign[1])
        if specs[campaign] is None:
            chains.append(row)
            continue
        law = str(row["law"])
        multiplier = int(row.get("sweeps_multiplier") or 1)
        one_shot = one_shot_policy(specs[campaign], int(row["n"]), law, laws[law]["spec"])
        longer = longer_chain_of(specs[campaign], int(row["n"]), multiplier, one_shot)
        held = execution_of({"execution": {"sweeps_multiplier": multiplier, "one_shot": longer or one_shot},
                             "record_points": 240, "engine_version": ENGINE_VERSION})
        key = key_of(held)
        said = f"from study {study}'s design" + (", a longer chain" if longer else "")
        executions.setdefault(key, dict(held, key=key, rebuilt=said))
        chains.append(dict(row, run=key))
    return dict(part, chains=chains, executions=executions)


def longer_chain_of(spec: dict, n: int, multiplier: int, one_shot: dict | None) -> dict | None:
    from graph_scale_dynamics.db.decision_store import LONGER_CHAIN_CAP_FACTOR
    from graph_scale_dynamics.decisions.engine import Policy
    from graph_scale_dynamics.scheduling.job_creation import initial_sweeps_multiplier
    from graph_scale_dynamics.scheduling.limits import work_budget
    if one_shot is None or int(multiplier) <= initial_sweeps_multiplier(spec, int(n)):
        return None
    out = dict(one_shot, max_sweeps_multiplier=max(int(multiplier),
                                                   LONGER_CHAIN_CAP_FACTOR * int(one_shot["max_sweeps_multiplier"])))
    scale = float(Policy.from_spec(spec).longer_chain_budget_scale)
    if scale != 1.0:
        out["work_budget"] = int(work_budget(spec, int(n)) * scale)
    return out


def run_job(spec: dict, job: dict, engine: str) -> dict:
    from graph_scale_dynamics.engine.boundary import OutsideCoverage
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    held = spec["executions"][job["run"]]
    law = spec["laws"][job["law"]]
    execution = held["execution"]
    one_shot = dict(execution["one_shot"])
    weights = (one_shot.get("work_unit") or {}).get("weights")
    began = time.monotonic()
    try:
        envelope = run_one_shot(law, int(job["n"]), int(job["seed"]), one_shot=one_shot,
                                initial_multiplier=int(execution.get("sweeps_multiplier") or 1),
                                record_points=int(held.get("record_points") or 240),
                                proposal_locality=float(execution.get("proposal_locality") or 0.0),
                                engine_contract_version=ENGINE_VERSION, simulate=simulate_of(engine))
    except OutsideCoverage as exc:
        return {"engine": engine, "law": job["law"], "n": job["n"], "seed": job["seed"], "outside": str(exc)[:300],
                "seconds": None}
    seconds = time.monotonic() - began
    read = digests_of(envelope, int(job["n"]), weights)
    apart = []
    for start, recorded in sorted(job["recorded"].items()):
        mine = read.get(start)
        if mine is None:
            apart.append({"start": start, "what": "no chain", "recorded": recorded, "read": None})
            continue
        for name in DIGEST:
            if recorded.get(name) is not None and recorded.get(name) != mine.get(name):
                apart.append({"start": start, "what": name, "recorded": recorded.get(name), "read": mine.get(name)})
    return {"engine": engine, "law": job["law"], "n": job["n"], "seed": job["seed"], "chains": len(job["recorded"]),
            "to_the_bit": not apart, "apart": apart[:12], "read": read, "seconds": round(seconds, 3),
            "recorded_seconds": job.get("recorded_seconds"), "host": job.get("host")}


BRANCH = ("final_edges", "peak_edges", "max_degree", "moves", "accepted_moves", "work_units")
TODAY, ON_ITS_BRANCH = "today", "branch"


def recorded_length(job: dict) -> int | None:
    moves = [int(found["moves"]) for found in job["recorded"].values() if found.get("moves") is not None]
    longest = max(moves, default=0)
    return longest // int(job["n"]) if longest and longest % int(job["n"]) == 0 else None


def branch_job(spec: dict, job: dict, engine: str) -> dict:
    from graph_scale_dynamics.engine.boundary import OutsideCoverage
    from graph_scale_dynamics.engine.engine import COMPATIBLE_ENGINE_VERSIONS, ENGINE_VERSION
    from graph_scale_dynamics.scaleflow import one_shot as O
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    held = spec["executions"][job["run"]]
    execution = held["execution"]
    policy = dict(execution["one_shot"])
    n, seed = int(job["n"]), int(job["seed"])
    said = {"engine": engine, "law": job["law"], "n": n, "seed": seed, "chains": len(job["recorded"]),
            "how": ON_ITS_BRANCH}
    sweeps = recorded_length(job)
    if sweeps is None:
        return dict(said, cut="the record's run ended inside a chunk: no whole length to run it to", seconds=None)
    version = held.get("engine_version") or ENGINE_VERSION
    if version not in COMPATIBLE_ENGINE_VERSIONS:
        return dict(said, outside=f"the record's engine contract {version} is not one this build runs", seconds=None)
    given, more = policy.get("given_start") or None, list(policy.get("more_given") or [])
    began = time.monotonic()
    try:
        envelope = simulate_of(engine)(
            spec["laws"][job["law"]], n, seed, record_points=int(held.get("record_points") or 240),
            engine_contract_version=version, target_sweeps=int(sweeps),
            proposal_locality=float(execution.get("proposal_locality") or 0.0),
            mean_degree_cap=policy.get("mean_degree_cap"),
            **({"given_start": O.given_start_of_the_chunk(given, None, n, seed)} if given is not None else {}),
            **({"more_given": O.starts_of_the_chunk(more, None, n, seed)} if more else {}),
            **({"seed_policy": policy["seed_policy"]} if policy.get("seed_policy") else {}))
    except OutsideCoverage as exc:
        return dict(said, outside=str(exc)[:300], seconds=None)
    seconds = time.monotonic() - began
    read = digests_of(envelope, n, (policy.get("work_unit") or {}).get("weights"))
    apart = []
    for start, recorded in sorted(job["recorded"].items()):
        mine = read.get(start)
        if mine is None:
            apart.append({"start": start, "what": "no chain", "recorded": recorded, "read": None})
            continue
        for name in BRANCH + (("termination",) if recorded.get("termination") else ()):
            if recorded.get(name) is not None and recorded.get(name) != mine.get(name):
                apart.append({"start": start, "what": name, "recorded": recorded.get(name), "read": mine.get(name)})
    return dict(said, sweeps=int(sweeps), to_the_bit=not apart, apart=apart[:12], read=read, seconds=round(seconds, 3),
                recorded_seconds=job.get("recorded_seconds"), host=job.get("host"))


def run(spec: dict, engines, *, sizes=None, how: str = TODAY) -> dict:
    if spec.get("contract") != SPEC_CONTRACT:
        raise ValueError(f"not a zone benchmark's spec: {spec.get('contract')!r}")
    out = {"contract": CONTRACT, "law": spec["law"], "laws": len(spec["laws"]), "zone": spec.get("zone"),
           "zones": spec.get("zones"), "class": spec.get("class"), "sample": spec.get("sample"), "how": how,
           "engines": {}}
    one = branch_job if how == ON_ITS_BRANCH else run_job
    for engine in engines:
        results = [one(spec, job, engine) for job in spec["jobs"]
                   if sizes is None or int(job["n"]) in {int(n) for n in sizes}]
        ran = [result for result in results if result.get("seconds") is not None]
        out["engines"][engine] = {"jobs": len(results), "ran": len(ran),
                                  "to_the_bit": sum(1 for result in ran if result["to_the_bit"]),
                                  "outside": next((result["outside"] for result in results if result.get("outside")), None),
                                  "cut": sum(1 for result in results if result.get("cut")),
                                  "seconds": round(sum(result["seconds"] for result in ran), 3),
                                  "recorded_seconds": round(sum(float(result.get("recorded_seconds") or 0.0)
                                                                for result in ran), 3),
                                  "results": results}
    return out


def words(found: dict) -> str:
    said = []
    for engine, held in found["engines"].items():
        if held["outside"] and not held["ran"]:
            said.append(f"{engine}: not run, {held['outside']}")
            continue
        said.append(f"{engine}: {held['to_the_bit']} of {held['ran']} runs to the bit with the record"
                    + (" on its own branch, run to the record's length" if found.get("how") == ON_ITS_BRANCH else "")
                    + (f" ({held['cut']} ended inside a chunk, not run)" if held.get("cut") else "")
                    + f", {held['seconds']:.1f} s here against {held['recorded_seconds']:.1f} s recorded")
    plural = "s" if found["laws"] != 1 else ""
    if found.get("sample"):
        what = f"a sample of {found['laws']} law{plural}"
    elif found.get("class"):
        what = f"class {found['class']}, {len(found.get('zones') or [])} zones, {found['laws']} law{plural}"
    elif found.get("zone"):
        what = f"zone {found['zone']}, {found['laws']} law{plural}"
    else:
        what = f"law {str(found['law'])[:12]}"
    return what + ": " + "; ".join(said)


__all__ = ["BRANCH", "CONTRACT", "DIGEST", "ON_ITS_BRANCH", "SPEC_CONTRACT", "TODAY", "branch_job", "campaign_spec_of",
           "digest", "digests_of", "execution_of", "executions_of", "key_of", "laws_of", "longer_chain_of",
           "rebuilt", "recorded_length", "run", "run_job", "sampled", "spec_of", "words"]
