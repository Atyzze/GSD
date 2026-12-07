from __future__ import annotations

from graph_scale_dynamics.db.control_documents import StudyBusy, mutation_lock

import json

from graph_scale_dynamics.db.repo import Repo
from graph_scale_dynamics.operations import focus

PAGE_CONTRACT = "gsd-map-page-1"


def import_folder():
    from graph_scale_dynamics.operations import imports
    from graph_scale_dynamics.services.api import study_route
    return imports.folder_of(study_route.REPORT_ROOT)


def folder_root():
    folder = import_folder()
    return None if folder is None else folder.parent


def blobs_of(root):
    if root is None:
        return None
    from graph_scale_dynamics.services.api import readings_route
    found = getattr(readings_route, "BLOBS_ROOT", None)
    return found if found is not None else root / "var" / "blobs"


def dex_reading(repo) -> dict:
    from graph_scale_dynamics.operations import dex
    root = folder_root()
    return dict({k: v for k, v in dex.written(repo).items() if k != "laws"},
                folder=None if root is None else str(root / dex.FOLDER),
                kept={"hourly": dex.KEPT_HOURLY, "daily": dex.KEPT_DAILY, "monthly": dex.KEPT_MONTHLY},
                writing=dex.writing_now(repo), failed=dex.write_failed(repo), every_seconds=dex.EVERY_SECONDS)


def answer(repo) -> dict:
    from graph_scale_dynamics.operations import imports, run_on, zone_live
    from graph_scale_dynamics.scheduling import work_groups
    state = focus.load(repo)
    return {"contract": PAGE_CONTRACT, "focus": focus.reading(repo), "studies": focus.studies(repo),
            "dex": dex_reading(repo), "zone_now": zone_live.safe(repo, state),
            "work": focus.work_of(repo, state),
            "workload": work_groups.reading(repo), "defaults": focus.settings_of(focus.plan()),
            "run_on": run_on.reading(repo), "run_on_lists": run_on.lists(focus.studies(repo)),
            "imports": imports.listing(import_folder(), seeded=(state or {}).get("seeded")),
            "sync": sync_of(repo, state), "groups": groups_of(state), "push": push_of(state)}


def push_of(state) -> dict:
    from graph_scale_dynamics.operations import push
    return push.listing(state)


def sync_of(repo, state) -> dict | None:
    from graph_scale_dynamics.operations import dex_groups, hosts
    try:
        found = dex_groups.sync(repo, state)
    except Exception as exc:  # noqa: BLE001
        return {"error": f"{type(exc).__name__}: {exc}"[:300]}
    if found is None:
        return None
    seen = hosts.history(repo)
    return dict(found, host=hosts.words((seen[-1] if seen else {}).get("host")) if seen else None)


def groups_of(state) -> dict | None:
    from graph_scale_dynamics.operations import dex_groups
    try:
        return dex_groups.reading(state)
    except Exception as exc:  # noqa: BLE001
        return {"error": f"{type(exc).__name__}: {exc}"[:300]}


def write_dex(repo, root, *, open_repo=None) -> dict:
    from graph_scale_dynamics.domain.version import BUILD_NUMBER
    from graph_scale_dynamics.operations import dex
    under_way = dex.writing_now(repo)
    if under_way is not None:
        return {"ok": True, "did": "dex", "writing": under_way, "already": True}
    if open_repo is None:
        path = dex.write_folder(repo, root, blobs=blobs_of(root), build=BUILD_NUMBER)
        return {"ok": True, "did": "dex", "dex": str(path), **dex.written(repo)}
    import threading
    import time

    def run() -> None:
        try:
            with open_repo() as own:
                dex.write_folder(own, root, blobs=blobs_of(root), build=BUILD_NUMBER, why="written on the Map page")
        except Exception as exc:  # noqa: BLE001
            with open_repo() as own:
                own.set_flag(dex.WRITE_FAILED, json.dumps({"at": time.time(), "why": f"{type(exc).__name__}: {exc}"}))

    dex.claim_writing(repo)
    threading.Thread(target=run, name="gsd-dex-write", daemon=True).start()
    return {"ok": True, "did": "dex", "writing": dex.writing(repo)}


def act(repo, body: dict, *, open_repo=None) -> dict:
    from graph_scale_dynamics.operations import imports
    do = str(body.get("do") or "")
    if do == "open_import":
        return {"ok": True, "did": do, **imports.open_folder(import_folder())}
    if do == "seed" and "bundles" in body:
        return {"ok": True, "did": do, **imports.seed(repo, import_folder(), body.get("bundles") or [])}
    if do == "synchronize":
        return {"ok": True, "did": do, **imports.synchronize(repo, import_folder(), body.get("ticked") or [])}
    if do == "verify_again":
        from graph_scale_dynamics.operations import register
        with mutation_lock(repo, focus.FLAG):
            state = focus.load(repo)
            if state is None:
                raise ValueError("this folder has no study in focus: there is no register to read again")
            found = register.verify_again(repo, state)
            focus.save(repo, state)
            return {"ok": True, "did": do, "verify_again": found}
    if do == "dex":
        root = folder_root()
        if root is None:
            raise ValueError("this runtime has no folder of its own to write a dex into")
        return write_dex(repo, root, open_repo=open_repo)
    return focus.act(repo, body)


def top(repo) -> dict:
    from graph_scale_dynamics.operations import push, register
    state = focus.load(repo)
    return dict(push.reading(repo, state), focus=state is not None,
                register=register.named_now(register.top_of(repo), state), classes=classes_of(repo))


def classes_of(repo) -> dict | None:
    from graph_scale_dynamics.classes import reader
    from graph_scale_dynamics.operations import rows
    if not hasattr(repo, "conn"):
        return None
    found = rows.classes(repo)
    held = repo.conn.execute("SELECT written_utc FROM study_state WHERE key=?", (reader.ROW,)).fetchone()
    return {"contract": reader.CONTRACT, "rule": reader.RULE["class"], "classes": found,
            "outcomes": rows.outcomes(repo), "laws": sum(int(entry["laws"] or 0) for entry in found),
            "written_utc": held["written_utc"] if held else None}


def law(repo, query: dict) -> dict:
    from graph_scale_dynamics.operations import law_place
    given = str((query.get("law") or [""])[0]).strip()
    campaign = str((query.get("campaign") or [""])[0]).strip() or None
    if not given:
        raise ValueError("name the law: /api/focus/law?law=<id>&campaign=<campaign>")
    return law_place.reading(repo, focus.load(repo), given, campaign)


def dex_law(repo, query: dict) -> dict:
    from graph_scale_dynamics.operations import dex_law as D
    from graph_scale_dynamics.operations import register
    given = str((query.get("law") or [""])[0]).strip()
    if not given:
        raise ValueError("name the law: /api/focus/dex-law?law=<id>")
    found = D.reading(repo, given)
    names = (focus.load(repo) or {}).get("names") or {}
    return dict(found, name=register.shown_name(found.get("law"), None, found.get("codes"), names))


def get(handler, db_path: str, parts: list[str]) -> None:
    if parts not in (["api", "focus"], ["api", "focus", "top"], ["api", "focus", "law"], ["api", "focus", "dex-law"]):
        return handler._json({"error": "use /api/focus, /api/focus/top, /api/focus/law or /api/focus/dex-law"}, 404)
    try:
        with Repo(db_path) as repo:
            if parts[-1] == "dex-law":
                from urllib.parse import parse_qs, urlparse
                return handler._json(dex_law(repo, parse_qs(urlparse(handler.path).query)))
            if parts[-1] == "law":
                from urllib.parse import parse_qs, urlparse
                return handler._json(law(repo, parse_qs(urlparse(handler.path).query)))
            handler._json(top(repo) if parts[-1] == "top" else answer(repo))
    except Exception as exc:  # noqa: BLE001
        handler._json({"error": f"{type(exc).__name__}: {exc}"}, 500)


def _body(handler, max_bytes: int) -> dict | None:
    try:
        length = int(handler.headers.get("Content-Length", 0))
    except ValueError:
        handler._json({"error": "invalid Content-Length"}, 400)
        return None
    if length < 0 or length > max_bytes:
        handler._json({"error": "request body too large"}, 413)
        return None
    try:
        body = json.loads(handler.rfile.read(length).decode() or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        handler._json({"error": "invalid JSON"}, 400)
        return None
    if not isinstance(body, dict):
        handler._json({"error": "send a JSON object"}, 400)
        return None
    return body


def post(handler, db_path: str, parts: list[str], max_bytes: int) -> None:
    if parts != ["api", "focus"]:
        return handler._json({"error": "use POST /api/focus"}, 404)
    body = _body(handler, max_bytes)
    if body is None:
        return None
    try:
        with Repo(db_path) as repo:
            done = act(repo, body, open_repo=lambda: Repo(db_path))
            handler._json(dict(done, **answer(repo)))
    except StudyBusy as exc:
        handler._json({"error": str(exc), "retryable": True}, 503)
    except ValueError as exc:
        handler._json({"error": str(exc)}, 400)
    except Exception as exc:  # noqa: BLE001
        handler._json({"error": f"{type(exc).__name__}: {exc}"}, 500)
