from __future__ import annotations

import hashlib
import importlib
import inspect
import io
import json
import tarfile
import time
from pathlib import Path

from graph_scale_dynamics.artifact_store import graph_archive as A

CONTRACT = "gsd-graph-keep-1"
LAWS_CONTRACT = "gsd-graph-archive-laws-1"
FLAG = "graph_archive_laws"
FOLDER = "graphs"
EVERY_SECONDS = 60.0
READ_EVERY_SECONDS = 60.0
PUSHED, CENTRAL, REPLAYED = "pushed", "a class's central law", "run again from a dex"
RUN, FROM_A_DEX = "run", "run again"
WHO = "the graph archive keeps the final graph of every start of each run of a pushed law and of each class's central law"
_MARKED: dict[str, float] = {}
_READ: dict = {"at": None, "laws": {}}


def root_of(blob_root) -> Path:
    return Path(str(blob_root)).parent / FOLDER


def laws_of(state: dict | None) -> dict[str, str]:
    from graph_scale_dynamics.operations import class_pushes, push
    out: dict[str, str] = {}
    done = [dict(e) for e in (state or {}).get("pushed_done") or [] if e.get("law")]
    for entry in push.entries(state) + done:
        out[str(entry["law"])] = CENTRAL if class_pushes.is_class_push(entry) else PUSHED
    for law in push.central(state):
        out[law] = CENTRAL
    for held in (((state or {}).get(class_pushes.KEY) or {}).get("classes") or {}).values():
        if held.get("law"):
            out[str(held["law"])] = CENTRAL
    return dict(sorted(out.items()))


def mark(repo, *, now: float | None = None, force: bool = False) -> dict | None:
    from graph_scale_dynamics.db.control_documents import ControlDocument
    from graph_scale_dynamics.operations import focus
    clock = time.monotonic() if now is None else float(now)
    if not force and clock - _MARKED.get("at", -1e18) < EVERY_SECONDS:
        return None
    _MARKED["at"] = clock
    state = focus.load(repo)
    laws = {} if state is None or state.get("stopped") else laws_of(state)
    document = ControlDocument(repo, FLAG, default={})
    if ((document.read() or {}).get("laws") or {}) == laws:
        return {"laws": len(laws), "changed": False}
    document.write({"contract": LAWS_CONTRACT, "said": WHO, "laws": laws}, sort_keys=True)
    return {"laws": len(laws), "changed": True}


def _laws_flagged(repo) -> dict[str, str] | None:
    from graph_scale_dynamics.db.connection import DatabaseOperationalError
    getter = getattr(repo, "get_flag", None)
    if not callable(getter):
        return {}
    try:
        raw = getter(FLAG, "")
    except DatabaseOperationalError:
        return None
    try:
        held = json.loads(raw or "null")
    except (TypeError, ValueError):
        return {}
    if not isinstance(held, dict) or held.get("contract") != LAWS_CONTRACT:
        return {}
    return {str(law): str(why) for law, why in (held.get("laws") or {}).items()}


def why_of(repo, law: str, *, now: float | None = None) -> str | None:
    clock = time.monotonic() if now is None else float(now)
    if _READ["at"] is None or clock - _READ["at"] >= READ_EVERY_SECONDS:
        laws = _laws_flagged(repo)
        _READ["at"] = clock
        if laws is not None:
            _READ["laws"] = laws
    return _READ["laws"].get(str(law))


def archive_of(repo, blob_root, job: dict) -> dict:
    why = why_of(repo, str(job.get("candidate_id") or ""))
    if why is None:
        return {}
    return {"graph_archive": {"root": str(root_of(blob_root)), "why": why,
                              "campaign_id": str(job.get("campaign_id") or "")}}


def run_of(execution: dict, record_points, engine_version) -> dict:
    return {"execution": execution or {}, "record_points": int(record_points or 240), "engine_version": engine_version}


def _chains(archive: A.GraphArchive, envelope: dict) -> tuple[list[dict], dict, int, int]:
    from graph_scale_dynamics.artifact_store.retention import kept_terminal
    from graph_scale_dynamics.domain import chain_list as CL
    from graph_scale_dynamics.reporting import study_tables as T
    n = int(envelope["n"])
    compact = {"rung_terminal": kept_terminal(envelope.get("rung_terminal"))}
    records = {str(r.get("start")): r for r in CL.records(envelope)}
    chains, new, written = [], 0, 0
    for block in CL.blocks(envelope):
        start = str(block.get("start"))
        kept = archive.put_graph(n, block.get("edge_list") or [])
        chains.append({"start": start, "init": block.get("init"), "kernel": block.get("kernel"),
                       "ran": not (records.get(start) or {}).get("skipped"), "sha256": kept["sha256"],
                       "edges": kept["edges"], **T.chain_verdict(compact, start),
                       "refused_alone": T.start_refused(compact, start)})
        new += int(kept["new"])
        written += int(kept["bytes"]) if kept["new"] else 0
    return chains, T.seed_verdict(compact), new, written


def science_of() -> str | None:
    from graph_scale_dynamics.reporting import science_contract
    return science_contract.science()[0].get("sha256")


def entry_of(archive: A.GraphArchive, envelope: dict, *, name: str, law: str, law_spec: dict, run: dict, why: str,
             source: str, **origin) -> tuple[dict, int, int]:
    chains, seed, new, written = _chains(archive, envelope)
    entry = {"contract": A.ENTRY_CONTRACT, "name": name, "source": source, "why": why, "law": str(law),
             "law_spec": archive.put_spec(A.LAWS, law_spec), "run": archive.put_spec(A.RUNS, run),
             "n": int(envelope["n"]), "seed": int(envelope["seed"]),
             "sweeps_multiplier": envelope.get("sweeps_multiplier"), "cumulative_sweeps": envelope.get("cumulative_sweeps"),
             "continued_from_sweeps": envelope.get("continued_from_sweeps"),
             "engine": (envelope.get("engine") or {}).get("name"), "engine_version": envelope.get("engine_version"),
             "science": science_of(), "directed": False, "kept_utc": A.utc_stamp(), **origin, **seed, "chains": chains}
    return entry, new, written


def keep(envelope: dict, job: dict) -> dict:
    began = time.monotonic()
    asked = job["graph_archive"]
    archive = A.GraphArchive(asked["root"])
    entry, new, written = entry_of(
        archive, envelope, name=str(job["job_id"]), law=str(job["candidate_id"]), law_spec=job["candidate_spec"],
        run=run_of(job.get("execution"), job.get("record_points"), job.get("engine_version")),
        why=str(asked.get("why") or PUSHED), source=RUN, job_id=str(job["job_id"]),
        campaign_id=str(asked.get("campaign_id") or "") or None,
        execution_spec_hash=envelope.get("execution_spec_hash"),
        build=(job.get("execution_provenance") or {}).get("build_number"))
    added = archive.add(entry)
    return {"contract": CONTRACT, "why": entry["why"], "graphs": len(entry["chains"]), "new": new, "bytes": written,
            "entry": added, "seconds": round(time.monotonic() - began, 3)}


def kept_quietly(envelope: dict, job: dict) -> dict | None:
    if not isinstance(job.get("graph_archive"), dict):
        return None
    try:
        return keep(envelope, job)
    except Exception as exc:  # noqa: BLE001
        return {"contract": CONTRACT, "error": f"{type(exc).__name__}: {exc}"[:300]}


def digests_of(envelope: dict) -> dict[str, str]:
    from graph_scale_dynamics.artifact_store.chain_record import sorted_pairs
    from graph_scale_dynamics.domain import chain_list as CL
    return {str(b.get("start")): A.sha_of(sorted_pairs(b.get("edge_list") or [])) for b in CL.blocks(envelope)}


def replay(archive: A.GraphArchive, entry: dict, engine: str) -> dict:
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.engine.boundary import OutsideCoverage
    from graph_scale_dynamics.engine.engine import COMPATIBLE_ENGINE_VERSIONS
    from graph_scale_dynamics.operations import zone_bench
    said = {"name": entry["name"], "engine": engine, "law": entry["law"], "n": int(entry["n"]),
            "seed": int(entry["seed"]), "chains": len(entry.get("chains") or [])}
    law = archive.spec(A.LAWS, entry["law_spec"])
    run = archive.spec(A.RUNS, entry["run"])
    if dsl.fingerprint(law) != entry["law"]:
        return dict(said, refused="the archived law is not the law the entry names")
    if run.get("engine_version") not in COMPATIBLE_ENGINE_VERSIONS:
        return dict(said, refused=f"the run's engine contract {run.get('engine_version')} is not one this build runs")
    began = time.monotonic()
    try:
        envelope = zone_bench.run_again(law, run, int(entry["n"]), int(entry["seed"]), engine)
    except OutsideCoverage as exc:
        return dict(said, outside=str(exc)[:300])
    read = digests_of(envelope)
    kept = {str(c["start"]): c["sha256"] for c in entry.get("chains") or []}
    apart = sorted(start for start in set(read) | set(kept) if read.get(start) != kept.get(start))
    return dict(said, same=not apart, apart=apart, seconds=round(time.monotonic() - began, 3))


def fill(archive: A.GraphArchive, spec: dict, engine: str, *, sizes=None, source: str | None = None) -> dict:
    from graph_scale_dynamics.engine.boundary import OutsideCoverage
    from graph_scale_dynamics.operations import zone_bench as B
    if spec.get("contract") != B.SPEC_CONTRACT:
        raise ValueError(f"not a zone benchmark's spec: {spec.get('contract')!r}")
    wanted = {int(n) for n in sizes} if sizes else None
    results = []
    for job in spec["jobs"]:
        if wanted is not None and int(job["n"]) not in wanted:
            continue
        held = spec["executions"][job["run"]]
        run = run_of(held["execution"], held.get("record_points"), held.get("engine_version"))
        law = spec["laws"][job["law"]]
        said = {"law": job["law"], "n": int(job["n"]), "seed": int(job["seed"]), "engine": engine}
        try:
            envelope = B.run_again(law, run, int(job["n"]), int(job["seed"]), engine)
        except OutsideCoverage as exc:
            results.append(dict(said, outside=str(exc)[:300]))
            continue
        weights = (held["execution"]["one_shot"].get("work_unit") or {}).get("weights")
        apart = B.apart_of(job["recorded"], B.digests_of(envelope, int(job["n"]), weights), B.DIGEST)
        if apart:
            results.append(dict(said, kept=False, apart=apart[:12]))
            continue
        name = hashlib.sha256(A.canonical({"law": job["law"], "n": int(job["n"]), "seed": int(job["seed"]),
                                           "run": run})).hexdigest()
        entry, new, written = entry_of(archive, envelope, name=name, law=job["law"], law_spec=law, run=run,
                                       why=REPLAYED, source=FROM_A_DEX, dex=source or spec.get("dex"),
                                       campaign_id=str(job.get("campaign_id") or "") or None, host=job.get("host"))
        results.append(dict(said, kept=True, entry=archive.add(entry), new=new, bytes=written))
    return {"contract": CONTRACT, "engine": engine, "runs": len(results),
            "kept": sum(1 for r in results if r.get("kept")), "apart": sum(1 for r in results if r.get("apart")),
            "outside": sum(1 for r in results if r.get("outside")), "results": results}


def chosen(archive: A.GraphArchive, *, laws=None, sizes=None, starts=None, certified: bool | None = None,
           why: str | None = None) -> list[tuple[dict, dict]]:
    out = []
    for entry in archive.entries():
        if laws and not any(str(entry["law"]).startswith(str(law)) for law in laws):
            continue
        if sizes and int(entry["n"]) not in {int(n) for n in sizes}:
            continue
        if why and entry.get("why") != why:
            continue
        for chain in entry.get("chains") or []:
            if starts and chain["start"] not in starts:
                continue
            if certified is not None and bool(entry.get("certified")) is not certified:
                continue
            out.append((entry, chain))
    return out


def reader_of(entry: dict):
    found = entry.get("on_a_graph")
    if not found:
        raise ValueError(f"{entry['name']} reads no graph alone: it reads the run, not its end state")
    path, _, symbol = str(found["reader"]).partition("::")
    module = importlib.import_module(path.removesuffix(".py").replace("/", "."))
    return getattr(module, symbol), list(found["keys"])


def _at(value, dotted: str):
    for part in dotted.split("."):
        value = value.get(part) if isinstance(value, dict) else None
    return value


def read(archive: A.GraphArchive, register_entry: dict, pairs: list[tuple[dict, dict]]) -> list[dict]:
    reader, keys = reader_of(register_entry)
    takes = set(inspect.signature(reader).parameters)
    rows = []
    for entry, chain in pairs:
        edges = archive.graph(int(entry["n"]), chain["sha256"])
        extra = {**({"seed": int(entry["seed"])} if "seed" in takes else {}),
                 **({"name": chain["start"]} if "name" in takes else {})}
        began = time.monotonic()
        found = reader(int(entry["n"]), edges.tolist(), **extra)
        rows.append({"entry": entry["name"], "law": entry["law"], "n": int(entry["n"]), "seed": int(entry["seed"]),
                     "start": chain["start"], "sha256": chain["sha256"], "certified": entry.get("certified"),
                     **{key: _at(found, key) for key in keys}, "seconds": round(time.monotonic() - began, 3)})
    return rows


def export(archive: A.GraphArchive, pairs: list[tuple[dict, dict]], out: Path) -> dict:
    entries = {entry["name"]: entry for entry, _ in pairs}
    members: dict[str, Path] = {}
    for entry in entries.values():
        members[str(archive.entry_path(entry["name"]).relative_to(archive.root))] = archive.entry_path(entry["name"])
        for kind, key in ((A.LAWS, entry["law_spec"]), (A.RUNS, entry["run"])):
            path = archive.spec_path(kind, key)
            members[str(path.relative_to(archive.root))] = path
        for chain in entry.get("chains") or []:
            path = archive.graph_path(entry["n"], chain["sha256"])
            members[str(path.relative_to(archive.root))] = path
    said = {"contract": A.CONTRACT, "made_utc": A.utc_stamp(), "entries": len(entries),
            "graphs": sum(1 for name in members if name.startswith(A.GRAPHS + "/")),
            "bytes": sum(path.stat().st_size for path in members.values())}
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out, "w") as tar:
        blob = A.canonical(said)
        info = tarfile.TarInfo("archive.json")
        info.size, info.mtime = len(blob), 0
        tar.addfile(info, io.BytesIO(blob))
        for name, path in sorted(members.items()):
            info = tarfile.TarInfo(name)
            info.size, info.mtime = path.stat().st_size, 0
            with open(path, "rb") as handle:
                tar.addfile(info, handle)
    return dict(said, path=str(out))


NAME_HEX = 16


def names_of(blob_root) -> dict[tuple[str, str], str]:
    root = root_of(blob_root)
    if not root.is_dir():
        return {}
    return {(str(entry["job_id"]), str(chain["start"])): str(chain["sha256"])[:NAME_HEX]
            for entry in A.GraphArchive(root).entries() if entry.get("job_id")
            for chain in entry.get("chains") or [] if chain.get("sha256")}


def held_now(blob_root) -> dict | None:
    root = root_of(blob_root)
    if not root.is_dir():
        return None
    archive = A.GraphArchive(root)
    held = archive.held()
    by: dict[str, dict[str, int]] = {}
    for entry in archive.entries():
        counted = by.setdefault(str(entry.get("why")), {"entries": 0, "certified": 0, "largest_n": 0})
        counted["entries"] += 1
        counted["certified"] += int(bool(entry.get("certified")))
        counted["largest_n"] = max(counted["largest_n"], int(entry.get("n") or 0))
    return {"contract": A.CONTRACT, "entries": held["entries"], "graphs": held["graphs"], "bytes": held["bytes"],
            "by_why": dict(sorted(by.items()))}


__all__ = ["CENTRAL", "CONTRACT", "EVERY_SECONDS", "FLAG", "FOLDER", "FROM_A_DEX", "LAWS_CONTRACT", "NAME_HEX",
           "PUSHED", "REPLAYED", "RUN", "archive_of", "chosen", "digests_of", "entry_of", "export", "fill", "held_now",
           "keep", "kept_quietly", "laws_of", "mark", "names_of", "read", "reader_of", "replay", "root_of", "run_of",
           "science_of", "why_of"]
