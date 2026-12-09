from __future__ import annotations

import time

from graph_scale_dynamics.domain import chain_list as CL

CONTRACT = "gsd-replay-grid-1"
FRACTIONS = (0.25, 0.5, 0.75)
DOUBLINGS = 2


def grid(declared_sweeps: int, final_sweeps: int) -> list[int]:
    stops = {max(1, int(round(declared_sweeps * fraction))) for fraction in FRACTIONS}
    multiple = 1
    while declared_sweeps * multiple < final_sweeps:
        stops.add(int(declared_sweeps * multiple))
        multiple *= DOUBLINGS
    stops.add(int(final_sweeps))
    return sorted(stop for stop in stops if 0 < stop <= int(final_sweeps))


def groups(root=None) -> dict:
    from graph_scale_dynamics.calibration import probe_groups as PG
    return dict(PG.current_fingerprints(root))


def measured(group: str, n: int, edges, seed: int, name: str) -> dict:
    from graph_scale_dynamics.calibration import probe_groups as PG
    from graph_scale_dynamics.scaleflow.one_shot import PROBE_VALUE, chain_probes
    started = time.process_time()
    if group == PG.GEOMETRY:
        found = chain_probes(int(n), edges, seed=int(seed), name=str(name))
        readings = {probe: [found[probe]["value"], found[probe]["se"], found[probe]["valid"]] for probe in PROBE_VALUE}
    else:
        readings = PG.group_module(group).measure(int(n), edges, int(seed))
    return {"readings": readings, "cpu_seconds": round(time.process_time() - started, 4)}


def _edges(envelope: dict, name: str) -> list:
    return CL.sorted_edges(envelope, name) if name == CL.FROM_EMPTY else CL.block(envelope, name).get("edge_list") or []


def stop_record(envelope: dict, n: int, seed: int, fingerprints: dict) -> dict:
    out = {}
    for name in CL.ran_names(envelope):
        block = CL.block(envelope, name)
        edges = _edges(envelope, name)
        out[str(name)] = {"edges": len(edges), "energy": block.get("energy"),
                          "ended": CL.ended_at(block),
                          "groups": {fingerprints[group]: dict(measured(group, n, edges, seed, str(name)), group=group)
                                     for group in fingerprints} if not block.get("ended") else {}}
    return out


def replay(law: dict, n: int, seed: int, one_shot: dict, final_sweeps: int, simulate, *, record: bool = True,
           root=None, fingerprints: dict | None = None, record_points: int = 40, proposal_locality: float = 0.0,
           engine_contract_version: str | None = None) -> dict:
    from graph_scale_dynamics.scaleflow.one_shot import given_start_of_the_chunk, starts_of_the_chunk
    declared = int(law["dynamics"]["sweeps"])
    fingerprints = (dict(fingerprints) if fingerprints is not None else groups(root)) if record else {}
    checkpoint, stops, envelope = None, [], None
    more = list(one_shot.get("more_given") or [])
    for stop in grid(declared, int(final_sweeps)):
        envelope = simulate(law, int(n), int(seed), target_sweeps=int(stop), resume_checkpoint=checkpoint,
                            mean_degree_cap=one_shot.get("mean_degree_cap"), record_points=int(record_points),
                            proposal_locality=float(proposal_locality),
                            engine_contract_version=engine_contract_version,
                            **({"given_start": given_start_of_the_chunk(one_shot["given_start"], checkpoint, n, seed)}
                               if one_shot.get("given_start") else {}),
                            **({"more_given": starts_of_the_chunk(more, checkpoint, n, seed)} if more else {}),
                            **({"seed_policy": one_shot["seed_policy"]} if one_shot.get("seed_policy") else {}))
        stops.append({"sweeps": int(stop), "chains": stop_record(envelope, n, seed, fingerprints)})
        checkpoint = envelope["sampling_checkpoint"]
    return {"contract": CONTRACT, "n": int(n), "seed": int(seed), "final_sweeps": int(final_sweeps),
            "groups": fingerprints, "stops": stops, "envelope": envelope}


def same_end(replayed: dict, stored: dict) -> dict:
    names = sorted(set(CL.ran_names(replayed)) | set(CL.ran_names(stored)))
    apart = [name for name in names
             if _edges(replayed, name) != _edges(stored, name)
             or CL.block(replayed, name).get("energy") != CL.block(stored, name).get("energy")]
    return {"chains": len(names), "apart": apart, "to_the_bit": not apart}


def replay_job(spec: dict, job: dict, engine: str, *, fingerprints: dict) -> dict:
    from graph_scale_dynamics.engine.boundary import OutsideCoverage
    from graph_scale_dynamics.engine.engine import COMPATIBLE_ENGINE_VERSIONS, ENGINE_VERSION
    from graph_scale_dynamics.operations import zone_bench as ZB
    from graph_scale_dynamics.scaleflow.engine_door import simulate_of
    held = spec["executions"][job["run"]]
    execution = held["execution"]
    policy = dict(execution["one_shot"])
    n, seed = int(job["n"]), int(job["seed"])
    said = {"engine": engine, "law": job["law"], "n": n, "seed": seed, "chains": len(job["recorded"]),
            "source": job.get("source"), "campaign_id": job.get("campaign_id")}
    sweeps = ZB.recorded_length(job)
    if sweeps is None:
        return dict(said, cut="the record's run ended inside a chunk: no whole length to replay it to", seconds=None)
    version = held.get("engine_version") or ENGINE_VERSION
    if version not in COMPATIBLE_ENGINE_VERSIONS:
        return dict(said, outside=f"the record's engine contract {version} is not one this build runs", seconds=None)
    began = time.monotonic()
    try:
        found = replay(spec["laws"][job["law"]], n, seed, policy, int(sweeps), simulate_of(engine),
                       fingerprints=fingerprints, record_points=int(held.get("record_points") or 240),
                       proposal_locality=float(execution.get("proposal_locality") or 0.0),
                       engine_contract_version=version)
    except OutsideCoverage as exc:
        return dict(said, outside=str(exc)[:300], seconds=None)
    seconds = time.monotonic() - began
    read = ZB.digests_of(found["envelope"], n, (policy.get("work_unit") or {}).get("weights"))
    apart = ZB.apart_of(job["recorded"], read, ZB.DIGEST)
    return dict(said, sweeps=int(sweeps), grid=[stop["sweeps"] for stop in found["stops"]], stops=found["stops"],
                to_the_bit=not apart, apart=apart[:12], seconds=round(seconds, 3),
                recorded_seconds=job.get("recorded_seconds"), host=job.get("host"))


def priced(results: list[dict]) -> dict:
    out: dict[str, dict] = {}
    for result in results:
        for stop in result.get("stops") or []:
            for chain in stop["chains"].values():
                for fingerprint, recorded in chain["groups"].items():
                    held = out.setdefault(fingerprint, {"group": recorded["group"], "measured": 0, "cpu_seconds": 0.0})
                    held["measured"] += 1
                    held["cpu_seconds"] = round(held["cpu_seconds"] + float(recorded["cpu_seconds"]), 4)
    return out


def replay_spec(spec: dict, engines, *, sizes=None, jobs: int | None = None, record: bool = True, root=None) -> dict:
    from graph_scale_dynamics.operations import zone_bench as ZB
    if spec.get("contract") != ZB.SPEC_CONTRACT:
        raise ValueError(f"not a zone benchmark's spec: {spec.get('contract')!r}")
    wanted = None if sizes is None else {int(n) for n in sizes}
    chosen = [job for job in spec["jobs"] if wanted is None or int(job["n"]) in wanted]
    chosen = chosen[:int(jobs)] if jobs is not None else chosen
    fingerprints = groups(root) if record else {}
    out = {"contract": CONTRACT, "dex": spec.get("dex"), "law": spec.get("law"), "zone": spec.get("zone"),
           "class": spec.get("class"), "science": spec.get("science"), "fractions": list(FRACTIONS),
           "doublings": DOUBLINGS, "groups": fingerprints, "engines": {}}
    for engine in engines:
        results = [replay_job(spec, job, engine, fingerprints=fingerprints) for job in chosen]
        ran = [result for result in results if result.get("seconds") is not None]
        out["engines"][engine] = {"jobs": len(results), "replayed": len(ran),
                                  "to_the_bit": sum(1 for result in ran if result["to_the_bit"]),
                                  "cut": sum(1 for result in results if result.get("cut")),
                                  "outside": next((result["outside"] for result in results if result.get("outside")),
                                                  None),
                                  "stops": sum(len(result["stops"]) for result in ran),
                                  "seconds": round(sum(result["seconds"] for result in ran), 3),
                                  "priced": priced(ran), "results": results}
    return out


def words(found: dict) -> str:
    said = []
    names = {fingerprint: group for group, fingerprint in (found.get("groups") or {}).items()}
    for engine, held in found["engines"].items():
        if held["outside"] and not held["replayed"]:
            said.append(f"{engine}: not replayed, {held['outside']}")
            continue
        line = (f"{engine}: {held['replayed']} of {held['jobs']} runs replayed onto the grid, {held['to_the_bit']} "
                f"ending where the record ended, {held['stops']} stops in {held['seconds']:.1f} s")
        if held["cut"]:
            line += f"; {held['cut']} the record ended inside a chunk"
        said.append(line)
        for fingerprint, price in sorted(held["priced"].items(), key=lambda item: item[1]["group"]):
            said.append(f"  {names.get(fingerprint, price['group'])} ({fingerprint}): {price['measured']} chains "
                        f"measured, {price['cpu_seconds']:.2f} cpu s")
    return "\n".join(said)


__all__ = ["CONTRACT", "grid", "groups", "measured", "priced", "replay", "replay_job", "replay_spec", "same_end",
           "stop_record", "words"]
