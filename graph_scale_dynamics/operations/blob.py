from __future__ import annotations

import argparse
import gzip
import json
import math
import re
import shutil
import time
import zipfile
from collections import Counter
from pathlib import Path

from graph_scale_dynamics.db.repo_shared import ATTEMPT_CLASS_FLEET_SHUTDOWN
from graph_scale_dynamics.domain import clock
from graph_scale_dynamics.domain.model import JobKind, job_id as make_job_id, utc_now
from graph_scale_dynamics.infrastructure.files import staged_file

CONTRACT = "gsd-blob-1"
MODULE = "graph_scale_dynamics.operations.blob"
PREFIX, ENDING, FOLDER, INDEX, STATES = "blob_", ".zip", "export", "blob.json", "states/"
FLAG, READ_FLAG, LAW_FLAG, FILES_FLAG, LOG = "blob", "blobs_read", "blob_brought:", "blob_files", "blob.log"
KEPT = 3
LOOK_SECONDS, LONGEST_SAVE_SECONDS = 2.0, 60.0
AT_A_STOP, AT_A_PAUSE, AT_A_RUN_S_PAUSE = "the fleet was stopped", "the fleet was paused", "work was paused by hand"
WENT_ON, WAITS_AGAIN, KNOWN, BEGINS_AGAIN, LEFT = "went_on", "waits_again", "known", "begins_again", "left"
BROUGHT = "ran in another folder until it was moved here"
OF_A_PUSH = "a seed of a law the operator pushed"
SAID = ("the unfinished work of this folder, written at every stop and every pause: each run that has not ended, with its law, size, start and seed, who asked for it and when, and the state it goes on from. "
        "Put it into the import folder of another folder, on this build or a later one, and each run goes on from the very move it was saved at; what waited waits again, what was paused stays paused, "
        f"and a run that folder has is not made twice. The newest {KEPT} are kept. It holds no reading of any law: the dex and the log hold those")
MOVES_OF = re.compile(rb'"execution_spec_hash"\s*:\s*"([0-9a-f]+)"')
UNFINISHED = (
    "SELECT j.job_id, j.campaign_id, j.candidate_id, j.stage, j.n, j.seed, j.start, j.replicate, j.priority, j.status, j.requested_by, j.created_utc, j.spec_json, cc.state AS law_state, {ended} AS ended, "
    "(SELECT COALESCE(SUM(a.wall_seconds),0) FROM attempts a WHERE a.job_id=j.job_id AND a.finished_utc IS NOT NULL) AS had, "
    "(SELECT COUNT(*) FROM attempts a WHERE a.job_id=j.job_id) AS tries FROM jobs j JOIN campaigns c ON c.campaign_id=j.campaign_id "
    "JOIN campaign_candidates cc ON cc.campaign_id=j.campaign_id AND cc.candidate_id=j.candidate_id WHERE j.kind='simulate' AND j.sealed=0 AND c.status='active' AND {which} ORDER BY j.created_utc, j.job_id")


def export_folder(var: Path) -> Path:
    var = Path(var).resolve()
    return (var.parent if var.name == "var" else var) / FOLDER


def is_blob(path) -> bool:
    name = Path(str(path)).name
    return name.startswith(PREFIX) and name.endswith(ENDING)


def _document(repo, flag: str) -> dict:
    getter = getattr(repo, "get_flag", None)
    try:
        found = json.loads(getter(flag, "") or "null") if callable(getter) else None
    except (TypeError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def _role(spec: dict | None) -> list:
    design = (spec or {}).get("study_design") or {}
    return [design.get("kind"), (design.get("focus") or {}).get("part")]


def _states_of(var: Path):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.artifact_store.resume_state import resume_path
    blobs = BlobStore(Path(var) / "blobs")
    roots = (blobs.volatile_root, blobs.root)

    def of(job_id: str) -> Path | None:
        return next((path for root in roots if (path := resume_path(root, job_id)) is not None and path.is_file()), None)
    return of


def unfinished(repo) -> list[dict]:
    from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES, runnable_candidate_sql
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    rows = repo.conn.execute(UNFINISHED.format(ended="FALSE", which=f"j.status IN ('queued','leased') AND {runnable_candidate_sql('cc.state')}"), TERMINAL_STATES).fetchall()
    unread = repo.conn.execute(UNFINISHED.format(ended="TRUE", which=(
        "j.status='done' AND EXISTS (SELECT 1 FROM analysis_queue q WHERE q.campaign_id=j.campaign_id AND q.input_artifact=j.result_artifact AND q.analysis_version=? "
        "AND q.status IN ('queued','leased'))")), (ANALYSIS_VERSION,)).fetchall()
    return [dict(row) for row in (*rows, *unread)]


def _lengths(repo, laws: list[str]) -> dict[str, dict[str, list]]:
    from graph_scale_dynamics.scheduling.run_length_floor import moves_a_node
    most: dict[tuple[str, str, int], list[float]] = {}
    for row in repo.conn.execute(f"SELECT candidate_id, start, n, chains_json FROM seed_chains WHERE candidate_id IN ({','.join('?' for _ in laws) or 'NULL'})", tuple(laws)).fetchall():
        n = int(row["n"])
        held = most.setdefault((str(row["candidate_id"]), str(row["start"]), n), [0.0, 0.0])
        for at, rested in enumerate((True, False)):
            held[at] = max(held[at], moves_a_node(row["chains_json"], n, rested) or 0.0)
    out: dict[str, dict[str, list]] = {}
    for (law, start, n), (rested, whole) in sorted(most.items()):
        out.setdefault(law, {}).setdefault(start, []).append([n, rested, whole])
    return out


def _pushed(repo) -> dict[tuple[str, str], str]:
    from graph_scale_dynamics.operations import focus, push, push_ladder
    state = focus.load(repo) or {}
    campaign = str((state.get("campaigns") or {}).get(push_ladder.PUSH) or "")
    return {(campaign, str(entry["law"])): str(push.since_of(entry) or "") for entry in push.entries(state) if entry.get("by") == push.BY_THE_OPERATOR}


def _asked_as(row: dict, pushed: dict) -> tuple[str | None, str]:
    from graph_scale_dynamics.scheduling import pressed
    since = None if pressed.is_pressed(row) else pushed.get((str(row["campaign_id"]), str(row["candidate_id"])))
    return (row["requested_by"], str(row["created_utc"])) if since is None else (f"{OF_A_PUSH}, {pressed.MARK}", since or str(row["created_utc"]))


def _note_beside(path: Path) -> dict | None:
    from graph_scale_dynamics.artifact_store.resume_state import resume_note_path
    try:
        found = json.loads(resume_note_path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return found if isinstance(found, dict) else None


def document(repo, var: Path, *, why: str) -> dict:
    from graph_scale_dynamics.db.lane_yield import held_runs
    from graph_scale_dynamics.domain.version import BUILD_NUMBER
    from graph_scale_dynamics.operations import hand_crafted
    from graph_scale_dynamics.reporting import study_bundle
    from graph_scale_dynamics.scheduling import fleet_engine, pressed
    rows, held, pushed, first = unfinished(repo), held_runs(repo), _pushed(repo), _document(repo, pressed.PUT_FIRST_FLAG).get("jobs") or {}
    specs: dict[str, int] = {}
    laws: dict[str, dict] = {}
    runs, floored = [], set()
    state_of = _states_of(var)
    for row in rows:
        spec, law = json.loads(row["spec_json"]), str(row["candidate_id"])
        laws.setdefault(law, spec.pop("candidate_spec"))
        if ((spec.get("execution") or {}).get("one_shot") or {}).get("run_length_floor_from"):
            floored.add(law)
        by, asked = _asked_as(row, pushed)
        saved = None if row["ended"] else state_of(str(row["job_id"]))
        runs.append({"job": str(row["job_id"]), "law": law, "campaign": str(row["campaign_id"]), "stage": str(row["stage"]), "n": int(row["n"]), "start": str(row["start"]), "seed": int(row["seed"]),
                     "replicate": int(row["replicate"] or 0), "priority": int(row["priority"]), "by": by, "asked_utc": asked, "law_state": str(row["law_state"]),
                     "spec": specs.setdefault(json.dumps(spec, sort_keys=True), len(specs)), "had_seconds": round(float(row["had"] or 0.0), 1), "tries": int(row["tries"]),
                     **({"ended_unread": True} if row["ended"] else {}), **({"paused_utc": held[str(row["job_id"])]} if str(row["job_id"]) in held else {}),
                     **({"put_first_utc": first[str(row["job_id"])]} if str(row["job_id"]) in first else {}),
                     **({"state": {"file": f"{STATES}{row['job_id']}.json.gz", "path": saved, "note": _note_beside(saved)}} if saved is not None else {})})
    campaigns = {str(row["campaign_id"]): {"role": _role(row.get("spec")), "name": (row.get("spec") or {}).get("name"), **({"paused": True} if row.get("workers_target") == 0 else {})}
                 for row in repo.all_campaigns()}
    of_runs = {str(run["law"]) for run in runs}
    counts = {"runs": len(runs), "with_a_state": sum("state" in run for run in runs), "paused": sum("paused_utc" in run for run in runs),
              "begin_again": sum(run["tries"] > 0 and "state" not in run for run in runs), "ended_unread": sum("ended_unread" in run for run in runs)}
    return {"contract": CONTRACT, "study": study_bundle.study_id(Path(var) / "reports", repo), "build": int(BUILD_NUMBER), "made_utc": utc_now(), "why": why, "engine": fleet_engine.in_use(repo.conn),
            "counts": counts, "said": words(counts), "about": SAID, "campaigns": {campaign: campaigns[campaign] for campaign in sorted({run["campaign"] for run in runs})}, "laws": laws,
            "specs": [json.loads(text) for text in specs], "runs": runs, "lengths": _lengths(repo, sorted(floored)),
            "files": [file for file in pressed.files(repo) if of_runs & set(file["laws"])], "hand_crafted": [entry for entry in hand_crafted.document(repo)["laws"] if entry["law"] in of_runs]}


def words(counts: dict) -> str:
    more = [f"{counts['with_a_state']:,} go on from where they were saved" if counts["with_a_state"] else "", f"{counts['paused']:,} paused by hand" if counts["paused"] else "",
            f"{counts['begin_again']:,} had begun and left no state (a run saves nothing in its first twenty seconds): they begin again" if counts["begin_again"] else "",
            f"{counts['ended_unread']:,} of these had ended and were not read by the probes yet" if counts["ended_unread"] else ""]
    return f"{counts['runs']:,} unfinished run{'' if counts['runs'] == 1 else 's'}" + "".join(f"; {one}" for one in more if one)


def write(repo, var: Path, *, why: str) -> dict | None:
    began = time.monotonic()
    found = document(repo, var, why=why)
    if not found["runs"]:
        return None
    path = export_folder(var) / f"{PREFIX}{found['study']}_{clock.name_stamp()}{ENDING}"
    with staged_file(path) as staged, zipfile.ZipFile(staged, "w", zipfile.ZIP_STORED, allowZip64=True) as archive:
        for run in found["runs"]:
            state = run.get("state")
            if state is None:
                continue
            try:
                with open(state.pop("path"), "rb") as saved, archive.open(zipfile.ZipInfo(state["file"]), "w", force_zip64=True) as kept:
                    shutil.copyfileobj(saved, kept, 1 << 20)
            except FileNotFoundError:
                run.pop("state")
        archive.writestr(zipfile.ZipInfo(INDEX), json.dumps(found, sort_keys=True, separators=(",", ":")), compress_type=zipfile.ZIP_DEFLATED, compresslevel=1)
    for old in listed(var)[KEPT:]:
        (export_folder(var) / old["filename"]).unlink(missing_ok=True)
    made = {"filename": path.name, "bytes": path.stat().st_size, "made_utc": found["made_utc"], "why": why, "seconds": round(time.monotonic() - began, 2), "said": found["said"], "counts": found["counts"]}
    repo.set_flag(FLAG, json.dumps(dict(_document(repo, FLAG), last=made, by=None), sort_keys=True))
    return made


def listed(var: Path) -> list[dict]:
    folder = export_folder(var)
    found = [path for path in folder.iterdir() if path.is_file() and is_blob(path)] if folder.is_dir() else []
    return [{"filename": path.name, "bytes": path.stat().st_size, "modified": path.stat().st_mtime} for path in sorted(found, key=lambda path: (path.stat().st_mtime_ns, path.name), reverse=True)]


def reading(repo, var: Path) -> dict:
    held = _document(repo, FLAG)
    return {"contract": CONTRACT, "said": SAID, "last": held.get("last"), "files": listed(var), "read_in": list((_document(repo, READ_FLAG).get("files") or {}).values())}


def written_at(repo, var: Path, why: str) -> str:
    try:
        made = write(repo, var, why=why)
    except (Exception, KeyboardInterrupt) as exc:  # noqa: BLE001
        return f"blob: not written ({type(exc).__name__}: {exc}); every state is still in this folder, and this folder goes on from them"[:600]
    return "blob: nothing is unfinished, so none is written" if made is None else (
        f"blob: {FOLDER}/{made['filename']} ({made['bytes'] / (1 << 20):,.1f} MiB, {made['seconds']} s): {made['said']}")


def _paused_by_hand(repo) -> dict:
    from graph_scale_dynamics.db.lane_yield import held_runs
    return {"runs": sorted(held_runs(repo)), "campaigns": sorted(str(row["campaign_id"]) for row in repo.active_campaigns() if row.get("workers_target") == 0)}


def _still_saving(repo, paused: dict) -> bool:
    runs, campaigns = paused["runs"], paused["campaigns"]
    return repo.conn.execute(f"SELECT 1 AS one FROM jobs WHERE kind='simulate' AND status='leased' AND (job_id IN ({','.join('?' for _ in runs) or 'NULL'}) "
                             f"OR campaign_id IN ({','.join('?' for _ in campaigns) or 'NULL'})) LIMIT 1", (*runs, *campaigns)).fetchone() is not None


class Watch:
    def __init__(self, repo, db: str, root: Path, var: Path, *, clock=time.monotonic, start=None):
        self.repo, self.db, self.root, self.var, self.clock, self.start = repo, db, Path(root), Path(var), clock, start or self._start
        self.looked, self.known, self.changed = -math.inf, _paused_by_hand(repo), None

    def _start(self) -> dict:
        from graph_scale_dynamics.operations import helper_program
        return helper_program.start(MODULE, ["--db", self.db, "--var", str(self.var)], self.root, log=LOG)

    def look(self, fleet_paused: bool = False) -> dict | None:
        now = self.clock()
        if fleet_paused or now - self.looked < LOOK_SECONDS:
            return None
        self.looked, paused = now, _paused_by_hand(self.repo)
        more = any(set(paused[kind]) - set(self.known[kind]) for kind in paused)
        self.known = paused
        self.changed = now if more else self.changed
        if self.changed is None or (_still_saving(self.repo, paused) and now - self.changed < LONGEST_SAVE_SECONDS):
            return None
        self.changed = None
        return self.start()


def _saved_under(archive: zipfile.ZipFile, name: str) -> str | None:
    tail = b""
    try:
        with archive.open(name) as packed, gzip.open(packed) as text:
            while part := text.read(1 << 20):
                tail = (tail + part)[-400:]
    except (OSError, EOFError, zipfile.BadZipFile, KeyError, ValueError):
        return None
    found = MOVES_OF.findall(tail)
    return found[-1].decode("ascii") if found else None


def _engine_that_goes_on(spec: dict, run: dict, saved_under: str | None, own: str) -> str | None:
    from graph_scale_dynamics.services.worker.branch import execution_spec_hash_of
    from graph_scale_dynamics.services.worker.engine_registry import available_engines
    here = [name for name, engine in available_engines().items() if engine["available"]]
    for name in sorted(here, key=lambda name: name != own):
        job = dict(spec, n=run["n"], seed=run["seed"], execution=dict(spec.get("execution") or {}, engine=name))
        if saved_under is not None and execution_spec_hash_of(job) == saved_under:
            return name
    return None


def read(path: Path) -> dict:
    try:
        with zipfile.ZipFile(path) as archive:
            found = json.loads(archive.read(INDEX))
    except (OSError, zipfile.BadZipFile, KeyError, ValueError) as exc:
        raise ValueError(f"{Path(path).name} is no blob this can read: {type(exc).__name__}: {exc}") from exc
    if not isinstance(found, dict) or found.get("contract") != CONTRACT:
        raise ValueError(f"{Path(path).name} was written under {found.get('contract') if isinstance(found, dict) else None!r}, and this build reads {CONTRACT}")
    return found


class Homes:
    def __init__(self, repo, found: dict):
        self.repo, self.found, self.made = repo, found, {}
        rows = repo.active_campaigns()
        self.here, self.paused = {str(row["campaign_id"]): row.get("spec") for row in rows}, {str(row["campaign_id"]) for row in rows if row.get("workers_target") == 0}

    def _push_campaign(self) -> str:
        from graph_scale_dynamics.operations import focus, push_ladder
        state = focus.load(self.repo)
        if state is None:
            raise ValueError("this folder has no study with campaigns of its own")
        known = push_ladder.PUSH in state["campaigns"]
        campaign = str(push_ladder.campaign(self.repo, state))
        if not known:
            focus.save(self.repo, state)
        return campaign

    def _paused_as_it_was(self, campaign: str) -> None:
        from graph_scale_dynamics.operations import campaign_control
        if campaign not in self.paused:
            campaign_control.pause(self.repo, campaign, reason="paused in the folder its unfinished runs came from")
            self.paused.add(campaign)

    def of(self, run: dict) -> str | None:
        from graph_scale_dynamics.operations import push_ladder
        from graph_scale_dynamics.scheduling import pressed
        was, mine = run["campaign"], pressed.is_pressed({"requested_by": run["by"]})
        key = (was, mine)
        if key not in self.made:
            told = self.found["campaigns"].get(was) or {}
            role = told.get("role") or [None, None]
            alike = [campaign for campaign, spec in self.here.items() if _role(spec) == role]
            of_the_push = role[1] in (push_ladder.PUSH, "D")
            if of_the_push and not mine:
                alike = []
            blind = sorted((campaign for campaign, spec in self.here.items() if _role(spec)[0] == "blind"), key=lambda campaign: (campaign in self.paused, len(campaign), campaign))
            named = [campaign for campaign in alike if (self.here[campaign] or {}).get("name") == told.get("name")]
            chosen = next(iter([was] if was in named else named or ([was] if was in alike else alike)), None)
            if chosen is not None and told.get("paused"):
                self._paused_as_it_was(chosen)
            self.made[key] = chosen or (self._push_campaign() if mine else next(iter(blind), None))
        return self.made[key]


def _known_here(repo, laws: list[str]) -> dict[tuple, list[dict]]:
    from graph_scale_dynamics.operations.kept_runs import chains_key
    out: dict[tuple, list[dict]] = {}
    for row in repo.conn.execute("SELECT job_id, candidate_id, n, seed, start, replicate, status, spec_json FROM jobs WHERE kind='simulate' AND "
                                 f"candidate_id IN ({','.join('?' for _ in laws) or 'NULL'})", tuple(laws)).fetchall():
        key = (str(row["candidate_id"]), int(row["n"]), int(row["seed"]), str(row["start"]), int(row["replicate"] or 0))
        out.setdefault(key, []).append({"job": str(row["job_id"]), "status": str(row["status"]), "chains": chains_key(row["spec_json"])})
    return out


def _file_state(archive: zipfile.ZipFile, run: dict, blob_root: Path, job_id: str) -> None:
    from graph_scale_dynamics.artifact_store.resume_state import resume_note_path, resume_path
    path = resume_path(blob_root, job_id)
    with staged_file(path, durable=True) as staged, archive.open(run["state"]["file"]) as kept, open(staged, "wb") as out:
        shutil.copyfileobj(kept, out, 1 << 20)
    if run["state"].get("note"):
        with staged_file(resume_note_path(path)) as staged:
            staged.write_text(json.dumps(run["state"]["note"]), encoding="utf-8")


def _law_held(repo, campaign: str, law: str, spec: dict, run: dict) -> bool:
    from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES
    from graph_scale_dynamics.operations import campaign_laws, push_ladder
    from graph_scale_dynamics.scheduling import pressed
    held = repo.candidate(law, campaign)
    if held is None:
        campaign_laws.put(repo, campaign, spec, run["law_state"])
        return True
    if str(held.get("state")) not in TERMINAL_STATES:
        return True
    if pressed.is_pressed({"requested_by": run["by"]}):
        push_ladder._held(repo, campaign, law, spec, operator=True)
    return str(repo.candidate(law, campaign).get("state")) not in TERMINAL_STATES


def _named(run: dict) -> str:
    return f"{run['law'][:12]} at N={run['n']:,} from {run['start']}, seed {run['seed']}"


def take_in(repo, path: Path, var: Path) -> dict:
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.operations import held_runs
    from graph_scale_dynamics.operations.kept_runs import chains_key
    from graph_scale_dynamics.scheduling import fleet_engine
    found, blob_root = read(path), Path(var) / "blobs"
    homes, own, state_of = Homes(repo, found), fleet_engine.in_use(repo.conn), _states_of(var)
    known = _known_here(repo, sorted(found["laws"]))
    tally, names, ids, engines, stands = Counter(), {BEGINS_AGAIN: [], LEFT: []}, {}, Counter(), Counter()
    with zipfile.ZipFile(path) as archive:
        for run in sorted(found["runs"], key=lambda run: (run["asked_utc"], run["job"])):
            law, spec = run["law"], dict(found["specs"][run["spec"]], candidate_spec=found["laws"][run["law"]])
            twins = known.get((law, run["n"], run["seed"], run["start"], run["replicate"])) or []
            twin = next((one for one in twins if one["chains"] == chains_key(spec)), None)
            goes_on = None
            if run.get("state") and (twin is None or (twin["status"] == "queued" and state_of(twin["job"]) is None)):
                goes_on = _engine_that_goes_on(spec, run, _saved_under(archive, run["state"]["file"]), own)
                if goes_on is None:
                    names[BEGINS_AGAIN].append(f"{_named(run)}: this build's engines are not those that saved it, so its state is left in the file and it begins again")
            if twin is not None:
                ids[run["job"]] = twin["job"]
                if goes_on == own:
                    _file_state(archive, run, blob_root, twin["job"])
                tally[WENT_ON if goes_on == own else KNOWN] += 1
                continue
            if dsl.fingerprint(spec["candidate_spec"]) != law or spec.get("engine_version") != ENGINE_VERSION:
                names[LEFT].append(f"{_named(run)}: made for engine {spec.get('engine_version')}, and this build runs {ENGINE_VERSION}")
                continue
            campaign = homes.of(run)
            if campaign is None:
                names[LEFT].append(f"{_named(run)}: this folder's study has no campaign that takes it")
                continue
            job_id = make_job_id(campaign, law, JobKind.SIMULATE.value, run["stage"], run["n"], run["seed"], run["replicate"], ENGINE_VERSION, run["start"])
            if any(one["job"] == job_id for one in twins):
                names[LEFT].append(f"{_named(run)}: this folder runs it under its own study's rules")
                continue
            if not _law_held(repo, campaign, law, spec["candidate_spec"], run):
                names[LEFT].append(f"{_named(run)}: its law was stopped in this folder")
                continue
            if goes_on is not None:
                _file_state(archive, run, blob_root, job_id)
                spec = spec if goes_on == own else dict(spec, execution=dict(spec["execution"], engine=goes_on))
                engines[goes_on] += goes_on != own
            before = [] if not run["tries"] else [(f"blob-{job_id}"[:64], job_id, 1, str(path.name)[:80], run["asked_utc"], found["made_utc"], float(run["had_seconds"]), BROUGHT, ATTEMPT_CLASS_FLEET_SHUTDOWN)]
            with repo.transaction():
                repo.insert_job(job_id=job_id, campaign_id=campaign, candidate_id=law, kind=JobKind.SIMULATE.value, stage=run["stage"], n=run["n"], seed=run["seed"], start=run["start"],
                                replicate=run["replicate"], spec=spec, priority=run["priority"], requested_by=run["by"], created_utc=run["asked_utc"], lease_generation=1 if before else 0)
                for row in before:
                    repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,worker,started_utc,finished_utc,wall_seconds,error,error_class) VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT DO NOTHING", row)
            known.setdefault((law, run["n"], run["seed"], run["start"], run["replicate"]), []).append({"job": job_id, "status": "queued", "chains": chains_key(spec)})
            ids[run["job"]] = job_id
            stands[campaign] += campaign in homes.paused
            tally[WENT_ON if goes_on is not None else BEGINS_AGAIN if run["tries"] else WAITS_AGAIN] += 1
            if "paused_utc" in run:
                held_runs.pause(repo, job_id)
    _note_the_rest(repo, found, ids, homes)
    return {"file": Path(path).name, "read_utc": utc_now(), "study": found["study"], "build": found["build"], "made_utc": found["made_utc"], "runs": len(found["runs"]), LEFT: len(names[LEFT]),
            **{what: tally[what] for what in (WENT_ON, WAITS_AGAIN, BEGINS_AGAIN, KNOWN)}, "names": {what: every[:40] for what, every in names.items() if every},
            "said": _said(found, tally, names, engines, stands)}


def _said(found: dict, tally: Counter, names: dict, engines: Counter, stands: Counter) -> str:
    parts = [f"{tally[WENT_ON]:,} go on from where they were saved", f"{tally[WAITS_AGAIN]:,} had not begun and wait again" if tally[WAITS_AGAIN] else "",
             f"{tally[BEGINS_AGAIN]:,} begin again" if tally[BEGINS_AGAIN] else "", f"{tally[KNOWN]:,} are in this folder already" if tally[KNOWN] else "",
             f"{len(names[LEFT]):,} could not be taken" if names[LEFT] else "", *(f"{count:,} go on with the {name} engine that saved them" for name, count in sorted(engines.items()) if count),
             *(f"{count:,} of these wait in campaign {campaign}, which is paused here, until it is let go on" for campaign, count in sorted(stands.items()) if count)]
    return (f"{len(found['runs']):,} unfinished run{'' if len(found['runs']) == 1 else 's'} of study {found['study']}, build {found['build']}: " + ", ".join(part for part in parts if part)
            + "".join(f"; {one}" for one in (*names[LEFT], *names[BEGINS_AGAIN])[:8]))


def _note_the_rest(repo, found: dict, ids: dict[str, str], homes: Homes) -> None:
    from graph_scale_dynamics.operations import hand_crafted
    from graph_scale_dynamics.scheduling import pressed
    for law in sorted(found["laws"]):
        mine = sorted({ids[run["job"]] for run in found["runs"] if run["law"] == law and run["job"] in ids})
        if mine and law in found["lengths"]:
            before, ended = _document(repo, LAW_FLAG + law), {ids[run["job"]] for run in found["runs"] if run["law"] == law and run.get("ended_unread") and run["job"] in ids}
            repo.set_flag(LAW_FLAG + law, json.dumps({"runs": sorted({*mine, *(before.get("runs") or [])}), "had_ended": sorted({*ended, *(before.get("had_ended") or [])}),
                                                      "lengths": found["lengths"][law]}, sort_keys=True))
    first = {ids[run["job"]]: run["put_first_utc"] for run in found["runs"] if "put_first_utc" in run and run["job"] in ids}
    if first:
        repo.set_flag(pressed.PUT_FIRST_FLAG, json.dumps({"jobs": {**first, **(_document(repo, pressed.PUT_FIRST_FLAG).get("jobs") or {})}}, sort_keys=True))
    files = [dict(file, campaign=homes.made.get((file["campaign"], False))) for file in found["files"] if homes.made.get((file["campaign"], False))]
    if files:
        held = {file["name"]: file for file in _document(repo, FILES_FLAG).get("files") or []}
        repo.set_flag(FILES_FLAG, json.dumps({"files": list({**{file["name"]: file for file in files}, **held}.values())}, sort_keys=True))
    crafted = hand_crafted.document(repo)
    more = [dict(entry, campaign=homes.made.get((str(entry.get("campaign")), True)) or entry.get("campaign")) for entry in found["hand_crafted"]
            if entry["law"] not in {one["law"] for one in crafted["laws"]}]
    if more:
        hand_crafted._keep(repo, dict(crafted, laws=[*crafted["laws"], *more]))


def files_brought(repo, own: list[dict]) -> list[dict]:
    named = {file["name"] for file in own}
    return [file for file in _document(repo, FILES_FLAG).get("files") or [] if file["name"] not in named]


def floor_of(repo, job: dict) -> dict | None:
    from graph_scale_dynamics.scheduling import pressed, run_length_floor
    spec = job.get("spec") or {}
    one_shot = (spec.get("execution") or {}).get("one_shot") or {}
    smallest, law = run_length_floor.asked_from(one_shot), str(job.get("candidate_id") or "")
    found = _document(repo, LAW_FLAG + law) if smallest is not None and law else {}
    runs = found.get("runs") or []
    if str(job.get("job_id")) not in runs:
        return None
    n, start, rested = int(job["n"]), str(job["start"]), one_shot.get(run_length_floor.OF) == run_length_floor.RESTED
    marks, still = ",".join("?" for _ in runs), sorted({*runs} - {*(found.get("had_ended") or [])})
    lengths = [float(row[1 if rested else 2]) for row in (found.get("lengths") or {}).get(start) or [] if smallest <= int(row[0]) < n]
    lengths += [run_length_floor.moves_a_node(row["chains_json"], int(row["n"]), rested) or 0.0 for row in repo.conn.execute(
        f"SELECT n, chains_json FROM seed_chains WHERE candidate_id=? AND start=? AND n>=? AND n<? AND job_id IN ({marks})", (law, start, smallest, n, *runs)).fetchall()]
    ahead = f" AND (status='leased' OR {pressed.PRESSED_SQL})" if pressed.is_pressed(job) else ""
    waiting = repo.conn.execute(f"SELECT COUNT(*) AS k FROM jobs WHERE candidate_id=? AND start=? AND n>=? AND n<? AND status IN ('queued','leased'){ahead} AND job_id IN ({','.join('?' for _ in still)})",
                                (law, start, smallest, n, *still)).fetchone()
    most = max(lengths, default=0.0)
    sweeps = max(1, int(((spec.get("candidate_spec") or {}).get("dynamics") or {}).get("sweeps") or 1))
    return {"floor": max(1, int(math.ceil(most / sweeps - 1e-9))) if most > 0 else None, "moves_a_node": round(most, 3) if most > 0 else None, "waiting": int(waiting["k"] or 0)}


def settle(repo, folder: Path | None, *, steady: dict | None, others_ready: bool) -> list[dict]:
    from graph_scale_dynamics.scheduling import worker_count
    if folder is None or not Path(folder).is_dir():
        return []
    paths = [path for path in sorted(Path(folder).iterdir(), key=lambda path: path.name) if path.is_file() and is_blob(path)]
    if not paths or not others_ready or not (repo.get_flag(worker_count.MOST_FLAG, "") or ""):
        return []
    held, done = _document(repo, READ_FLAG).get("files") or {}, []
    for path in paths:
        stamp = _stamp(path)
        if (steady is not None and steady.get(path.name) != stamp) or (held.get(path.name) or {}).get("stamp") == stamp:
            continue
        try:
            took = take_in(repo, path, Path(folder).parent / "var")
        except ValueError as exc:
            took = {"file": path.name, "read_utc": utc_now(), "refused": str(exc)[:400], "said": f"not read in: {exc}"[:400]}
        held[path.name] = dict(took, stamp=stamp)
        repo.set_flag(READ_FLAG, json.dumps({"files": held}, sort_keys=True))
        done.append({"bundle": path.name, "blob": True, "refused": took.get("refused"), "said": took["said"]})
    return done


def _stamp(path: Path) -> list:
    found = path.stat()
    return [found.st_size, found.st_mtime_ns]


def stamps_of(folder: Path) -> dict[str, list]:
    return {path.name: _stamp(path) for path in Path(folder).iterdir() if path.is_file() and is_blob(path)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog=MODULE)
    parser.add_argument("--db", required=True)
    parser.add_argument("--var", required=True)
    args = parser.parse_args(argv)
    from graph_scale_dynamics.db.repo import Repo
    from graph_scale_dynamics.operations.process_ownership import die_with_owner
    from graph_scale_dynamics.operations.subprocesses import yield_to_the_fleet
    die_with_owner()
    yield_to_the_fleet()
    with Repo(args.db) as repo:
        print(f"{clock.line_stamp()} {written_at(repo, Path(args.var), AT_A_RUN_S_PAUSE)}", flush=True)
    return 0


__all__ = ["AT_A_PAUSE", "AT_A_RUN_S_PAUSE", "AT_A_STOP", "CONTRACT", "FOLDER", "KEPT", "PREFIX", "SAID", "Watch", "document", "export_folder", "files_brought", "floor_of", "is_blob", "listed", "read", "reading",
           "settle", "stamps_of", "take_in", "unfinished", "words", "write", "written_at"]


if __name__ == "__main__":
    raise SystemExit(main())
