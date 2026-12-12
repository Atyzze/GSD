from __future__ import annotations

import json
import time
from copy import deepcopy
from pathlib import Path

from graph_scale_dynamics.db.control_documents import study_mutation
from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-central-work-2"
PART = "C"
FLAG = "central_work"
STAGE = "central"
KEY = "central"
EVERY_SECONDS = 300.0
AT_ONCE = 6
BY = "the central laws' readings"
SAID = ("each class's central law of the last dex written is read for what the measurement register asks of it: what "
        "its folder's store does not hold at the version in force, on the first seeds the law ran at each size, the "
        "smallest size first, is run again on the fleet from the law's own run, to the bit, and read on its end "
        "state; a few at a time, in the tier of the dex's laws read again; its runs are replays, read in the dex's "
        "central section and never as runs of the law")
WAITS = "the law has not run at this size here yet"
REPLAYS = ("the central laws' readings: its runs are replays of runs the study made, read in the dex's central "
           "section and never as runs")
_LAST: dict[str, float] = {}


def is_central(spec: dict | None) -> bool:
    return (((spec or {}).get("study_design") or {}).get("focus") or {}).get("part") == PART


def campaign(repo, state: dict, *, tree=None) -> str:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import focus
    if state["campaigns"].get(PART):
        return str(state["campaigns"][PART])
    tree = Path(tree) if tree is not None else Path(PROJECT_ROOT)
    study = str(state["study"])
    anchor = next(iter(focus.own_campaigns(repo, study)), None)
    spec = deepcopy(focus.campaign_specs(repo, study, anchor, state["plan"], tree)[focus.DEPTH])
    spec["study_design"] = dict(spec["study_design"], focus=dict(spec["study_design"]["focus"], part=PART))
    spec["name"] = (f"study {study}: each class's central law read again for what the measurement register asks of "
                    "it; its runs are replays, read in the dex's central section, never as runs")
    spec["description"] = spec["name"]
    made = control.create_campaign(repo, spec, search_seed=focus._seed(study, PART),
                                   reason=f"study {study}'s central laws: what the register asks of each")
    state["campaigns"][PART] = str(made["campaign_id"])
    return str(made["campaign_id"])


def centres(repo) -> list[dict]:
    from graph_scale_dynamics.operations import dex as D
    table = (D.written(repo) or {}).get("class_table") or {}
    return [{"law": str(row["centre"]), "class": row.get("name"), "number": row.get("number")}
            for row in table.get("classes") or [] if row.get("centre")]


def runs_of(repo, law: str, n: int, *, besides=()) -> list[dict]:
    from graph_scale_dynamics.db.decision_store import LONGER_CHAIN_STAGE
    found: dict[int, dict] = {}
    for row in repo.conn.execute(
            "SELECT job_id, campaign_id, seed, spec_json, result_artifact FROM jobs WHERE candidate_id=? AND n=? "
            "AND kind='simulate' "
            "AND status='done' AND result_artifact IS NOT NULL ORDER BY seed, "
            "CASE WHEN stage LIKE ? THEN 1 ELSE 0 END, updated_utc, job_id",
            (str(law), int(n), f"{LONGER_CHAIN_STAGE}_%")).fetchall():
        if str(row["campaign_id"]) in set(besides) or int(row["seed"]) in found:
            continue
        found[int(row["seed"])] = dict(row)
    return [found[seed] for seed in sorted(found)]


def asked(repo, camp: str | None) -> set[tuple[str, str, str, int, int]]:
    if camp is None:
        return set()
    out = set()
    for r in repo.conn.execute(
            "SELECT candidate_id, n, seed, spec_json FROM jobs WHERE campaign_id=? AND kind='simulate' AND status IN "
            "('queued','leased')", (str(camp),)).fetchall():
        try:
            mine = (json.loads(r["spec_json"] or "{}").get("execution") or {}).get(KEY) or {}
        except (TypeError, ValueError):
            mine = {}
        out.add((str(mine.get("requirement")), str(mine.get("version")), str(r["candidate_id"]), int(r["n"]),
                 int(r["seed"])))
    return out


def owed(repo, store, laws: list[dict], needs: list[dict], camp: str | None) -> tuple[list[dict], list[dict]]:
    from graph_scale_dynamics.artifact_store import central_store as C
    from graph_scale_dynamics.observability import central_held as CH
    under_way = asked(repo, camp)
    out, waits = [], []
    for need in needs:
        version = C.slug(need["version"])
        for law in laws:
            held = store.held(need["name"], law["law"])
            found = CH.status_of(need, held)
            for size, cell in found["sizes"].items():
                if cell["status"] == CH.HELD:
                    continue
                n = int(size)
                have = set((held.get(version) or {}).get(n) or [])
                runs = runs_of(repo, law["law"], n, besides=[camp] if camp else [])
                if not runs:
                    waits.append({"requirement": need["name"], "law": law["law"], "class": law.get("class"), "n": n,
                                  "why": WAITS})
                    continue
                for run in runs[:need["seeds"]]:
                    seed = int(run["seed"])
                    if seed in have:
                        continue
                    out.append({"requirement": need["name"], "version": need["version"], "law": law["law"],
                                "class": law.get("class"), "number": law.get("number"), "n": n, "seed": seed,
                                "from": run["job_id"], "spec_json": run["spec_json"], "artifact": run["result_artifact"],
                                "under_way": (need["name"], need["version"], law["law"], n, seed) in under_way,
                                "outdated": seed in set(cell.get("outdated") or [])})
    out.sort(key=lambda one: (one["n"], one.get("number") if one.get("number") is not None else 10 ** 9, one["seed"]))
    return out, waits


def expected(repo, blobs, artifact) -> dict[str, str] | None:
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.artifact_store.chain_record import read_record
    row = repo.conn.execute("SELECT record_artifact FROM artifact_retention WHERE artifact_hash=?",
                            (str(artifact),)).fetchone() if artifact else None
    if row is None or not row["record_artifact"]:
        return None
    try:
        record = read_record(BlobStore.reader(Path(blobs)), str(row["record_artifact"]))
    except (OSError, ValueError, KeyError, TypeError):
        return None
    found = {str(c.get("start")): str((c.get("graph") or {}).get("sha256")) for c in record.get("chains") or []
             if (c.get("graph") or {}).get("sha256")}
    return found or None


def enqueue(repo, camp: str, one: dict, *, expect: dict | None = None) -> bool:
    from graph_scale_dynamics.domain.model import CandidateState, JobKind
    from graph_scale_dynamics.domain.model import job_id as make_job_id
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.operations import campaign_laws
    source = json.loads(one["spec_json"])
    law_spec = source["candidate_spec"]
    if dsl.fingerprint(law_spec) != one["law"]:
        raise ValueError(f"the run {one['from']} names another law than {one['law'][:12]}")
    if repo.candidate(one["law"], camp) is None:
        campaign_laws.put(repo, camp, law_spec, CandidateState.EXTENDING.value)
    execution = dict(source.get("execution") or {}, **{KEY: {
        "requirement": one["requirement"], "version": one["version"], "from": one["from"],
        **({"expect": dict(expect)} if expect else {})}})
    multiplier = int(execution.get("sweeps_multiplier") or 1)
    from graph_scale_dynamics.artifact_store import central_store as C
    stage = (f"{STAGE}_{C.slug(one['requirement'])}_{C.slug(one['version'])}_n{int(one['n'])}"
             + ("" if multiplier == 1 else f"_x{multiplier}"))
    job_id = make_job_id(camp, one["law"], JobKind.SIMULATE.value, stage, int(one["n"]), int(one["seed"]), 0,
                         ENGINE_VERSION)
    spec = dict(source, execution=execution, engine_version=ENGINE_VERSION)
    return bool(repo.insert_job(job_id=job_id, campaign_id=camp, candidate_id=one["law"],
                                kind=JobKind.SIMULATE.value, stage=stage, n=int(one["n"]), seed=int(one["seed"]),
                                replicate=0, spec=spec, priority=int(one["n"]), requested_by=BY))


def said(repo) -> dict:
    getter = getattr(repo, "get_flag", None)
    try:
        return json.loads(getter(FLAG, "") or "{}") if callable(getter) else {}
    except ValueError:
        return {}


@study_mutation
def tick(repo, blobs, *, now: float | None = None, force: bool = False) -> dict | None:
    from graph_scale_dynamics.artifact_store import central_store as C
    from graph_scale_dynamics.observability import central_held as CH
    from graph_scale_dynamics.operations import focus
    state = focus.load(repo)
    if state is None or state.get("stopped") or blobs is None:
        return None
    clock = time.monotonic() if now is None else float(now)
    if not force and clock - _LAST.get(str(state["study"]), -1e18) < EVERY_SECONDS:
        return None
    _LAST[str(state["study"])] = clock
    laws, needs = centres(repo), CH.required()
    camp = state["campaigns"].get(PART)
    store = C.CentralStore(C.root_of(blobs))
    found, waits = owed(repo, store, laws, needs, str(camp) if camp else None)
    running = sum(1 for one in found if one["under_way"])
    room = max(0, AT_ONCE - len(asked(repo, camp)))
    queued = []
    if room and any(not one["under_way"] for one in found):
        made_campaign = camp is None
        camp = campaign(repo, state)
        for one in [one for one in found if not one["under_way"]][:room]:
            if enqueue(repo, str(camp), one, expect=expected(repo, blobs, one.get("artifact"))):
                queued.append({key: one[key] for key in ("requirement", "law", "class", "n", "seed", "outdated")})
        if made_campaign:
            focus.save(repo, state)
    summary = {"contract": CONTRACT, "said": SAID, "at": utc_now(), "campaign": str(camp) if camp else None,
               "laws": len(laws), "requirements": [need["name"] for need in needs], "owed": len(found),
               "under_way": running + len(queued), "queued_now": queued, "waits": len(waits),
               "waiting": waits[:20], "store": store.count(), "held_laws": held_laws(laws, needs, found, waits)}
    repo.set_flag(FLAG, json.dumps(summary, sort_keys=True))
    return summary


def held_laws(laws: list[dict], needs: list[dict], owed_now: list[dict], waits: list[dict]) -> dict[str, int]:
    every = {str(law["law"]) for law in laws}
    return {need["name"]: len(every - {str(one["law"]) for one in list(owed_now) + list(waits)
                                       if one.get("requirement") == need["name"]})
            for need in needs}


def store_of(blob_root, job: dict) -> dict:
    from graph_scale_dynamics.artifact_store import central_store as C
    execution = job.get("execution") or (job.get("spec") or {}).get("execution") or {}
    if not isinstance(execution.get(KEY), dict):
        return {}
    return {"central_store": {"root": str(C.root_of(blob_root))}}


def read(envelope: dict, job: dict, simulate, engine: str) -> dict:
    from graph_scale_dynamics.artifact_store import central_store as C
    from graph_scale_dynamics.observability import central_held as CH
    began = time.monotonic()
    asked_for = (job.get("execution") or {}).get(KEY) or {}
    need = next((one for one in CH.required() if one["name"] == asked_for.get("requirement")), None)
    if need is None:
        return {"contract": CONTRACT, "refused": f"this build asks nothing named {asked_for.get('requirement')!r}"}
    from graph_scale_dynamics.operations.graph_keep import digests_of
    made = digests_of(envelope)
    expect = asked_for.get("expect") or {}
    apart = sorted(start for start in set(expect) | set(made) if expect and expect.get(start) != made.get(start))
    records = CH.function_of(need["reads"])(envelope, str(job["candidate_id"]), job["candidate_spec"], simulate, engine,
                                            name=str(job.get("job_id")))
    store = C.CentralStore(job["central_store"]["root"])
    new = store.put(need["name"], need["version"], str(job["candidate_id"]), int(envelope["n"]), int(envelope["seed"]),
                    records, job_id=str(job.get("job_id")), source=asked_for.get("from"), engine=engine,
                    reproduced=(not apart) if expect else None, apart=apart, graphs=made,
                    asked_version=asked_for.get("version"),
                    build=(job.get("execution_provenance") or {}).get("build_number"))
    return {"contract": CONTRACT, "requirement": need["name"], "version": need["version"], "new": new,
            "reproduced": (not apart) if expect else None, "apart": apart,
            "starts": len(records), "read": sum(1 for r in records if not r.get("left")),
            "seconds": round(time.monotonic() - began, 3)}


def read_quietly(envelope: dict, job: dict, simulate, engine: str) -> dict | None:
    if not isinstance(job.get("central_store"), dict):
        return None
    try:
        return read(envelope, job, simulate, engine)
    except Exception as exc:  # noqa: BLE001
        return {"contract": CONTRACT, "error": f"{type(exc).__name__}: {exc}"[:300]}


__all__ = ["AT_ONCE", "BY", "CONTRACT", "EVERY_SECONDS", "FLAG", "KEY", "PART", "REPLAYS", "SAID", "STAGE", "WAITS", "asked", "held_laws",
           "campaign", "centres", "enqueue", "expected", "is_central", "owed", "read", "read_quietly", "runs_of", "said",
           "store_of", "tick"]
