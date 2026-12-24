from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.db.repo import Repo
from graph_scale_dynamics.services.api import dashboard_limit, snapshots

REPORT_ROOT: Path | None = None
SHELF, OPERATIONS, EXPORT = "study", "operations", "export"
REREAD_SECONDS = {OPERATIONS: 60.0, EXPORT: 2.0}
PATHS = "use GET /api/study-bundles, or POST /api/study-bundles/export or /api/study-bundles/delete"
NO_FOLDER = "this runtime has no folder to write into, so no study bundles"


def delete(base: Path, filename: str) -> dict:
    from graph_scale_dynamics.reporting.study_bundle import INDEX_NAME, _atomic_write, bundles_dir, file_of, read_index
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


def read(db_path: str, key: str) -> dict:
    from graph_scale_dynamics.observability import study_operations
    from graph_scale_dynamics.operations import study_export
    with Repo(db_path) as repo:
        return study_export.state(repo) if key == EXPORT else study_operations.reading(repo)


def shelf(db_path: str, *, slots, pool=None) -> snapshots.Shelf:
    return snapshots.Shelf(SHELF, lambda key: read(db_path, key), slots=slots, pool=pool)


def get(handler, db_path: str, parts: list[str]) -> None:
    from graph_scale_dynamics.operations import study_export
    from graph_scale_dynamics.reporting.study_bundle import listed
    if len(parts) != 2:
        return handler._json({"error": PATHS}, 404)
    shelf_of, found = handler.dashboard_capacity.shelves[SHELF], {}
    for key, seconds in REREAD_SECONDS.items():
        found[key], _age, _refreshing, error = shelf_of.ask(key, seconds, wait=dashboard_limit.first_wait(handler))
        if found[key] is None:
            return handler._json({"error": error or "the study is being read", "retryable": True}, 503)
    logs = listed(REPORT_ROOT) if REPORT_ROOT else []
    return handler._json(dict(found, **{EXPORT: study_export.timed(found[EXPORT], logs)}, bundles=logs, access=handler._access_payload()))


def _body(handler, max_bytes: int) -> dict | None:
    try:
        length = int(handler.headers.get("Content-Length", 0))
    except ValueError:
        return handler._json({"error": "invalid Content-Length"}, 400)
    if length < 0 or length > max_bytes:
        return handler._json({"error": "request body too large"}, 413)
    try:
        body = json.loads(handler.rfile.read(length).decode() or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        return handler._json({"error": "invalid JSON"}, 400)
    return body if isinstance(body, dict) else {}


def post(handler, db_path: str, parts: list[str], max_bytes: int) -> None:
    from graph_scale_dynamics.operations import study_export
    if parts[2:] not in (["delete"], ["export"]):
        return handler._json({"error": PATHS}, 404)
    if REPORT_ROOT is None:
        return handler._json({"error": NO_FOLDER}, 404)
    body = _body(handler, max_bytes)
    if body is None:
        return None
    if parts[2] == "export":
        with Repo(db_path) as repo:
            said, code = study_export.request(repo, str(body.get("action") or "start"), db=db_path,
                                              root=Path(REPORT_ROOT).parent.parent)
        if code < 400:
            handler.dashboard_capacity.shelves[SHELF].put(EXPORT, said)
        return handler._json(said, code)
    filename = str(body.get("filename") or "")
    try:
        return handler._json(delete(REPORT_ROOT, filename))
    except KeyError:
        return handler._json({"error": f"no study bundle named {filename!r} in the index"}, 404)
    except OSError as exc:
        return handler._json({"error": f"{type(exc).__name__}: {exc}"}, 500)
