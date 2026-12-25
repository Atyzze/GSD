from __future__ import annotations

from graph_scale_dynamics.infrastructure import archives
from graph_scale_dynamics.infrastructure.files import atomic_write

import datetime as dt
import hashlib
import json
import re
import time
from pathlib import Path

from graph_scale_dynamics.reporting import science_contract

STUDY_BUNDLE_CONTRACT = "gsd-study-bundle-2"
STUDY_DIR, BUNDLES_DIR, INDEX_NAME = "study", "bundles", "index.json"
KEPT_IN = "export"
BUNDLE_LEVEL = 9
_SAFE = re.compile(r"[^A-Za-z0-9_.-]+")


def _compact(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")


STEPS = (("campaigns", "every campaign and how it stands"),
         ("ledger", "what each gate has let through and held"),
         ("focus", "the dex's work, the map and the work groups"),
         ("evidence", "where the hours went, what failed, the host"),
         ("tables", "the tables: every law, run, chain, reading and decision as rows"),
         ("archive", "every file put into the archive and compressed"))
STEP_WORDS = dict(STEPS)


class StepClock:
    def __init__(self, on_step=None, clock=None):
        import time
        self._clock = clock or time.monotonic
        self._on_step = on_step
        self.seconds: dict[str, float] = {}
        self._name: str | None = None
        self._since = self._clock()

    def step(self, name: str | None) -> None:
        now = self._clock()
        if self._name is not None:
            self.seconds[self._name] = round(self.seconds.get(self._name, 0.0) + now - self._since, 2)
        self._name, self._since = name, now
        if self._on_step is None:
            return
        names = [key for key, _ in STEPS]
        try:
            self._on_step({"step": name, "index": names.index(name) + 1 if name in names else len(names),
                           "of": len(names), "words": STEP_WORDS.get(name, name or "done"),
                           "done": [{"step": key, "seconds": self.seconds[key]} for key in names if key in self.seconds]})
        except Exception:  # noqa: BLE001
            pass


def _tables(repo, campaign_ids: list[str], blobs: Path | None = None) -> dict:
    from graph_scale_dynamics.reporting.study_tables import tables
    return tables(repo, campaign_ids, blobs=blobs if blobs is not None and blobs.is_dir() else None)


def _utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def study_id(base: Path, repo=None) -> str:
    from graph_scale_dynamics.operations.study_record import study_id as recorded
    return _SAFE.sub("-", recorded(Path(base).parent, repo)).strip("-") or "study"


def _study_note(base: Path) -> str | None:
    from graph_scale_dynamics.operations.study_record import note
    return note(Path(base).parent)


def bundles_dir(base: Path) -> Path:
    return Path(base) / STUDY_DIR / BUNDLES_DIR


def export_dir(base: Path) -> Path:
    return Path(base).resolve().parent.parent / KEPT_IN


def seconds_of(entry: dict) -> float | None:
    if entry.get("seconds") is not None:
        return float(entry["seconds"])
    spent = [float(step["seconds"]) for step in entry.get("steps") or [] if step.get("seconds") is not None]
    return round(sum(spent), 1) if spent else None


def file_of(base: Path, entry: dict) -> Path:
    return (export_dir(base) if entry.get("folder") == KEPT_IN else bundles_dir(base)) / str(entry.get("filename") or "")


def found(base: Path, filename: str) -> Path | None:
    entry = next((one for one in read_index(base).get("bundles") or [] if one.get("filename") == filename), None)
    path = None if entry is None or Path(filename).name != filename else file_of(base, entry)
    return path if path is not None and path.is_file() else None


def listed(base: Path) -> list[dict]:
    return [dict(entry, seconds=seconds_of(entry), there=file_of(base, entry).is_file()) for entry in read_index(base).get("bundles") or []]


def delete(base: Path, filename: str) -> dict:
    folder = bundles_dir(base)
    index = read_index(base)
    entries = index.get("bundles") or []
    entry = next((b for b in entries if b.get("filename") == filename), None)
    if entry is None or Path(filename).name != filename:
        raise KeyError(filename)
    freed, own = 0, file_of(base, entry)
    if own.is_file():
        freed += own.stat().st_size
        own.unlink()
    for name in (entry.get("svg"), entry.get("maps"), entry.get("explorer"), entry.get("gates"),
                 entry.get("front"), entry.get("advice")):
        target = folder / str(name or "")
        if name and target.parent == folder and target.is_file():
            freed += target.stat().st_size
            target.unlink()
    index["bundles"] = [b for b in entries if b.get("filename") != filename]
    _atomic_write(folder / INDEX_NAME, json.dumps(index, indent=1, sort_keys=True).encode("utf-8"))
    return {"deleted": filename, "freed_bytes": freed, "left": len(index["bundles"])}


def drop_those_before(base: Path, filename: str) -> list[str]:
    gone = [entry["filename"] for entry in read_index(base).get("bundles") or [] if entry.get("by_itself") and entry["filename"] != filename]
    for name in gone:
        delete(base, name)
    return gone


def read_index(base: Path) -> dict:
    path = bundles_dir(base) / INDEX_NAME
    try:
        index = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        index = None
    if not isinstance(index, dict):
        index = {"contract": STUDY_BUNDLE_CONTRACT, "bundles": []}
    return index


def _atomic_write(path: Path, data: bytes) -> None:
    atomic_write(path, data)


def _how_read(spec: dict) -> dict:
    from graph_scale_dynamics.operations.study_design import STARTS_READING_KEYS
    sampling = spec.get("sampling_contract") or {}
    five = {key: sampling[key] for key in STARTS_READING_KEYS if key in sampling}
    controls = {key: spec[key] for key in ("controls_criterion", "controls_judged_by") if spec.get(key)}
    return {**({"starts_reading": five} if five else {}), **({"controls": controls} if controls else {})}


def _campaign_record(repo, campaign_id: str) -> dict:
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study

    row = repo.campaign(str(campaign_id)) or {}
    spec = row.get("spec") or {}
    budget = study.budget_state(repo, str(campaign_id)) or {}
    return {"campaign_id": str(campaign_id), "name": spec.get("name"), "quadrant": study.quadrant_of(spec),
            **({"study_design": spec["study_design"]} if spec.get("study_design") else {}),
            **_how_read(spec),
            "status": row.get("status"), "state": budget.get("state") or control.derived_state(row),
            "workers_target": row.get("workers_target"), "created_utc": row.get("created_utc"),
            "law_budget": budget.get("law_budget", study.law_budget(repo, str(campaign_id))),
            "laws_held": study.laws_held(repo, str(campaign_id)),
            "budget_reached_utc": budget.get("reached_at"),
            "laws": _count(repo, "SELECT COUNT(*) AS c FROM campaign_candidates WHERE campaign_id=?", campaign_id),
            "graphs": _count(repo, "SELECT COUNT(*) AS c FROM jobs WHERE campaign_id=? AND kind='simulate' "
                                   "AND status='done' AND result_artifact IS NOT NULL", campaign_id),
            "graphs_finished": _count(repo, "SELECT COUNT(*) AS c FROM (SELECT DISTINCT candidate_id, n, start, seed FROM jobs "
                                            "WHERE campaign_id=? AND kind='simulate' AND status='done' "
                                            "AND result_artifact IS NOT NULL) AS finished", campaign_id),
            **_known_answers(repo, row)}


def _known_answers(repo, row: dict) -> dict:
    if ((row.get("spec") or {}).get("search_policy") or {}).get("kind") != "hand":
        return {}
    try:
        from graph_scale_dynamics.research.control_verdict import campaign_verdict
        found = campaign_verdict(repo, row)
    except Exception as exc:  # noqa: BLE001
        found = {"overall": "unreadable", "why": f"{type(exc).__name__}: {str(exc)[:160]}"}
    return {"known_answers": found} if found else {}


def learns_alone(repo, campaign_ids) -> bool:
    from graph_scale_dynamics.decisions.engine import Policy
    for cid in campaign_ids:
        spec = (repo.campaign(str(cid)) or {}).get("spec") or {}
        try:
            if Policy.from_spec(spec).let_through_rule:
                return True
        except ValueError:
            continue
    return False


def gates_ledger_document(repo, campaign_ids) -> dict:
    from graph_scale_dynamics.db.decision_store import let_through_ledger
    from graph_scale_dynamics.decisions.engine import Policy
    from graph_scale_dynamics.decisions.let_through import CONTRACT
    try:
        policy = next(policy for policy in (Policy.from_spec((repo.campaign(str(cid)) or {}).get("spec") or {})
                                            for cid in campaign_ids) if policy.let_through_rule)
        return let_through_ledger(repo.conn, "bundle", fresh=True, counts_priced=bool(
            policy.ledger_counts_priced)).document(policy, signatures=None, laws=True)
    except Exception as exc:  # noqa: BLE001
        return {"contract": CONTRACT, "unavailable": f"{type(exc).__name__}: {str(exc)[:200]}"}


def _count(repo, sql: str, campaign_id: str) -> int | None:
    try:
        row = repo.conn.execute(sql, (str(campaign_id),)).fetchone()
    except Exception:  # noqa: BLE001
        return None
    return int((row["c"] if row is not None else 0) or 0)


def anchors_document(repo) -> dict:
    from collections import Counter

    from graph_scale_dynamics.research.anchors import ANCHOR_CONTRACT, listing
    try:
        anchors, why = listing(repo), None
    except Exception as exc:  # noqa: BLE001
        anchors, why = [], f"{type(exc).__name__}: {exc}"
    return {"contract": "gsd-study-anchors-1", "anchor_contract": ANCHOR_CONTRACT,
            "count": None if why else len(anchors),
            "by_status": dict(Counter(str(a.get("status") or "watching") for a in anchors)), "anchors": anchors,
            **({"unavailable": why} if why else {})}


def _science() -> tuple[dict, bytes | None]:
    try:
        return science_contract.science()
    except Exception as exc:  # noqa: BLE001
        return {"contract": science_contract.CONTRACT, "unavailable": f"{type(exc).__name__}: {str(exc)[:200]}"}, None


def _focus(repo) -> dict | None:
    from graph_scale_dynamics.operations import focus
    try:
        found = focus.load(repo)
    except Exception as exc:  # noqa: BLE001
        return {"unavailable": f"{type(exc).__name__}: {str(exc)[:200]}"}
    if found is not None:
        from graph_scale_dynamics.operations import push, zone_live
        found["zone_now"] = zone_live.safe(repo, found)
        found["push_now"] = push.for_the_bundle(repo, found)
        found["failing"] = focus.failing(repo)
        found["failed_before"] = focus.failed_before(repo)
        from graph_scale_dynamics.operations import ticks
        found["ticks"] = ticks.for_the_bundle(repo)
        from graph_scale_dynamics.operations import first_chunks
        found["first_chunks"] = first_chunks.for_the_bundle(repo)
        from graph_scale_dynamics.operations import law_edges
        edges = law_edges.document(repo)
        if edges["laws"]:
            found[law_edges.KEY] = edges
    return found


def _map_and_groups(repo) -> tuple[dict | None, dict | None]:
    from graph_scale_dynamics.operations import study_map
    from graph_scale_dynamics.scheduling import work_groups
    try:
        return study_map.load(repo), work_groups.reading(repo)
    except Exception as exc:  # noqa: BLE001
        return None, {"unavailable": f"{type(exc).__name__}: {str(exc)[:200]}"}


def _evidence(repo, var: Path) -> dict[str, bytes]:
    from graph_scale_dynamics.observability import evidence_sources as E
    from graph_scale_dynamics.observability import fleet_stalls, study_operations
    out = {}
    for name, read in (
            ("operations.json", lambda: dict(study_operations.reading(repo), videos=study_operations.videos(repo))),
            ("performance.json", lambda: dict(E.performance_payload(repo), fleet_stalls={
                "said": fleet_stalls.SAID, "moments": fleet_stalls.kept(var)})),
            ("schema.json", lambda: E.schema_payload(repo)),
            ("supervisor_tail.log", lambda: E.supervisor_log_tail(var))):
        try:
            found = read()
        except Exception as exc:  # noqa: BLE001
            found = {"unavailable": f"{type(exc).__name__}: {str(exc)[:200]}"}
        out[name] = found.encode("utf-8") if isinstance(found, str) else _compact(found)
    return out


READING = ("One folder is one study. tables/ holds the folder's rows: every law, run, chain, reading, decision and draw "
           "(tables/README.json names each). study.json says which campaigns it holds and how each stands; "
           "gates_ledger.json is every gate at every size, learned from this study's own decisions; focus.json and map.json "
           "are the dex's work; evidence/ is how the folder ran: where its hours went, what failed, the host. "
           "Everything is read in one snapshot of the database while the fleet runs on.")


def build(var: Path, repo, *, on_step=None, by_itself: bool = False) -> dict:
    from graph_scale_dynamics.domain.clock import name_stamp
    from graph_scale_dynamics.domain.version import BUILD_NUMBER
    from graph_scale_dynamics.operations import study
    from graph_scale_dynamics.operations import central_work
    from graph_scale_dynamics.services import dashboard_record

    var, clock = Path(var).resolve(), StepClock(on_step)
    base = var / "reports"
    clock.step("campaigns")
    rows = repo.all_campaigns()
    campaign_ids = [str(row["campaign_id"]) for row in rows if not central_work.is_central(row.get("spec"))]
    sid, built = study_id(base, repo), _utc()
    stem = f"log_{sid}_{name_stamp(dt.datetime.fromisoformat(built.replace('Z', '+00:00')))}"
    records = [_campaign_record(repo, cid) for cid in campaign_ids]
    clock.step("ledger")
    gates = gates_ledger_document(repo, campaign_ids) if learns_alone(repo, campaign_ids) else None
    clock.step("focus")
    the_map, groups = _map_and_groups(repo)
    parts = {"map.json": the_map, "focus.json": _focus(repo), "gates_ledger.json": gates, "anchors.json": anchors_document(repo)}
    parts = {name: part for name, part in parts.items() if part}
    science, table = _science()
    clock.step("evidence")
    evidence = _evidence(repo, var)
    clock.step("tables")
    study_tables = _tables(repo, campaign_ids, blobs=var / "blobs")
    try:
        dashboard = dashboard_record.file_of(var).read_bytes()
    except OSError:
        dashboard = b""
    document = {
        "contract": STUDY_BUNDLE_CONTRACT, "study_id": sid, "folder": str(var.parent), "note": _study_note(base),
        "build_number": BUILD_NUMBER, "built_utc": built, "campaigns": records, "work_groups": groups, "science": science,
        "axes": {k: {"values": list(v["values"]), "labels": [v["label"][x] for x in v["values"]]} for k, v in study.AXES.items()},
        **({"dashboard_record": {"file": dashboard_record.FILE, "contract": dashboard_record.CONTRACT,
                                 "rows": dashboard.count(b"\n"), "reading": dashboard_record.READING}} if dashboard else {}),
        "files": sorted([*parts, *(f"evidence/{name}" for name in evidence), *(f"tables/{name}" for name in study_tables)]),
        "left_out": [{"campaign_id": str(row["campaign_id"]), "why": central_work.REPLAYS} for row in rows if central_work.is_central(row.get("spec"))],
        "reading": READING}

    def members():
        yield f"{stem}/study.json", _compact(document)
        for name, part in parts.items():
            yield f"{stem}/{name}", _compact(part)
        if dashboard:
            yield f"{stem}/{dashboard_record.FILE}", dashboard
        if table is not None:
            yield f"{stem}/{science_contract.TABLE_IN_BUNDLE}", table
        for folder, files in (("evidence", evidence), ("tables", study_tables)):
            for name in sorted(files):
                yield f"{stem}/{folder}/{name}", files[name]

    repo.conn.execute("SELECT 1")
    clock.step("archive")
    folder = bundles_dir(base)
    target = export_dir(base) / f"{stem}{archives.ENDING}"
    archives.write(target, members(), level=BUNDLE_LEVEL)
    clock.step(None)
    digest = hashlib.sha256()
    with open(target, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    entry = {"filename": target.name, "folder": KEPT_IN, "seconds": round(sum(clock.seconds.values()), 1), "study_id": sid, "built_utc": built, "bytes": target.stat().st_size,
             "sha256": digest.hexdigest(), "build_number": BUILD_NUMBER,
             "campaigns": [{key: record.get(key) for key in ("campaign_id", "name", "state", "laws", "graphs")} for record in records],
             "steps": [{"step": key, "words": words, "seconds": clock.seconds.get(key)} for key, words in STEPS], **({"by_itself": True} if by_itself else {})}
    index = read_index(base)
    index["bundles"] = [entry] + [b for b in index.get("bundles") or [] if b.get("filename") != entry["filename"]]
    index.update(contract=STUDY_BUNDLE_CONTRACT, study_id=sid, updated_utc=built)
    _atomic_write(folder / INDEX_NAME, json.dumps(index, indent=1, sort_keys=True).encode("utf-8"))
    if by_itself:
        drop_those_before(base, entry["filename"])
    return entry
