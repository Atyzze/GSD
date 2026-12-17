from __future__ import annotations

from graph_scale_dynamics.db.control_documents import StudyBusy, mutation_lock

import json
import os
import time
from pathlib import Path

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
    from graph_scale_dynamics.operations import central_work, dex, dex_press
    root = folder_root()
    return dict({k: v for k, v in dex.written(repo).items() if k != "laws"},
                folder=None if root is None else str(root / dex.FOLDER),
                kept={"hourly": dex.KEPT_HOURLY, "daily": dex.KEPT_DAILY, "monthly": dex.KEPT_MONTHLY},
                writing=dex.writing_now(repo), failed=dex.write_failed(repo), every_seconds=dex.EVERY_SECONDS,
                pressing=dex_press.pressing(repo), pressed=dex_press.pressed(repo), press_rule=dex_press.RULE,
                central_work=central_work.said(repo))


def read_in_level(state) -> int | None:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.operations import study_design as SD
    study = str((state or {}).get("study") or "")
    design = SD.design_for(PROJECT_ROOT, study) if study else None
    if not design or SD.dex_entry(design) is None:
        return None
    return SD.verify_level(design)


def workers_of(repo) -> int | None:
    from graph_scale_dynamics.scheduling import worker_count
    try:
        return worker_count.wanted(repo.get_flag(worker_count.FLAG, ""),
                                   worker_count.most_of(repo.get_flag(worker_count.MOST_FLAG, ""), os.cpu_count() or 1))
    except Exception:  # noqa: BLE001
        return None


def answer(repo) -> dict:
    from graph_scale_dynamics.operations import imports, run_on, zone_live, zone_search
    from graph_scale_dynamics.scheduling import work_groups
    state = focus.load(repo)
    synced = sync_of(repo, state)
    return {"contract": PAGE_CONTRACT, "focus": focus.reading(repo), "studies": focus.studies(repo),
            "dex": dex_reading(repo), "zone_now": zone_live.safe(repo, state),
            "work": focus.work_of(repo, state),
            "workload": work_groups.reading(repo), "defaults": focus.settings_of(focus.plan()),
            "run_on": run_on.reading(repo), "run_on_lists": run_on.lists(focus.studies(repo)),
            "imports": dict(imports.listing(import_folder(), seeded=(state or {}).get("seeded")),
                            level=read_in_level(state), check=zone_search.planned(state, "check", None), workers=workers_of(repo), in_hand=in_hand_of(repo, state),
                            ratios=run_ratios_of(repo, state)),
            "sync": synced, "strip": strip_of(repo, synced, state), "behaviours": behaviours_of(repo), "groups": groups_of(state), "push": push_of(state)}


def slim_answer(repo) -> dict:
    from graph_scale_dynamics.operations import focus_folds
    return focus_folds.slim(answer(repo))


def fold_of(repo, query: dict) -> dict:
    from graph_scale_dynamics.operations import focus_folds
    name = str((query.get("name") or [""])[0]).strip()
    if name not in focus_folds.FOLDS:
        raise ValueError(f"name a fold: /api/focus/fold?name=<one of {', '.join(focus_folds.FOLDS)}>")
    return focus_folds.fold(answer(repo), name)


def behaviours_of(repo) -> dict | None:
    from graph_scale_dynamics.operations import behaviour_list
    return behaviour_list.said(repo)


def strip_of(repo, synced, state=None) -> dict | None:
    from graph_scale_dynamics.operations import behaviour_list, central_work, dex_strip
    try:
        timeline = (synced or {}).get("timeline") if isinstance(synced, dict) else None
        if focus.by_hand(state):
            return behaviour_list.strip(behaviour_list.said(repo), timeline, ((synced or {}).get("eta") or {}).get("list_share"))
        return dex_strip.of(timeline, central=central_work.said(repo))
    except Exception as exc:  # noqa: BLE001
        return {"error": f"{type(exc).__name__}: {exc}"[:300]}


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


def write_dex(repo, root, *, open_repo=None, again: bool = False) -> dict:
    from graph_scale_dynamics.domain.version import BUILD_NUMBER
    from graph_scale_dynamics.operations import dex, dex_writer
    under_way = dex.writing_now(repo)
    if under_way is not None and not again:
        return {"ok": True, "did": "dex", "writing": under_way, "already": True}
    if under_way is not None:
        if not dex_writer.stop(under_way):
            raise ValueError(f"the write under way runs in a process this page cannot stop (pid {under_way.get('pid')} "
                             f"on {under_way.get('host')}): stop the folder, or wait for it")
        repo.set_flag(dex.WRITE_FAILED, json.dumps({"at": time.time(), "why": dex_writer.STOPPED}))
    if open_repo is None:
        path = dex.write_folder(repo, root, blobs=blobs_of(root), build=BUILD_NUMBER)
        return {"ok": True, "did": "dex", "dex": str(path), **dex.written(repo)}
    by = dex.started(repo, root, blobs=blobs_of(root), why="written on the Dex page")
    return {"ok": True, "did": "dex", "writing": dex.writing(repo), "by": by}


def merge_dexes(repo, root, body: dict, *, open_repo=None) -> dict:
    from graph_scale_dynamics.domain.version import BUILD_NUMBER
    from graph_scale_dynamics.operations import dex_press
    under_way = dex_press.pressing(repo)
    if under_way is not None:
        return {"ok": True, "did": "merge", "pressing": under_way, "already": True}
    paths = dex_press.chosen(repo, root, body.get("dexes") or [], own=bool(body.get("own")))
    if open_repo is None:
        dex_press.claim(repo, paths)
        return {"ok": True, "did": "merge", "pressed": dex_press.press_folder(repo, root, paths, build=BUILD_NUMBER)}
    from graph_scale_dynamics.db.connection import service_database_reference
    from graph_scale_dynamics.operations import dex_writer
    by = dex_writer.start(service_database_reference(repo.db_target), Path(root), blobs=None,
                          why="merged on the Dex page", merge=paths)
    claimed = dex_press.claim(repo, paths, by)
    return {"ok": True, "did": "merge", "pressing": claimed, "by": by}


def act(repo, body: dict, *, open_repo=None) -> dict:
    from graph_scale_dynamics.operations import imports
    do = str(body.get("do") or "")
    if do == "open_import":
        return {"ok": True, "did": do, **imports.open_folder(import_folder())}
    if do == "seed" and "bundles" in body:
        return {"ok": True, "did": do, **imports.seed(repo, import_folder(), body.get("bundles") or [])}
    if do == "verify_again":
        from graph_scale_dynamics.operations import register
        with mutation_lock(repo, focus.FLAG):
            state = focus.load(repo)
            if state is None:
                raise ValueError("this folder has no study in focus: there is no register to read again")
            found = register.verify_again(repo, state)
            focus.save(repo, state)
            return {"ok": True, "did": do, "verify_again": found}
    if do == "bring_back":
        from graph_scale_dynamics.operations import retired
        return {"ok": True, "did": do, **retired.pressed(repo, body.get("laws"), import_folder())}
    if do == "dex":
        root = folder_root()
        if root is None:
            raise ValueError("this runtime has no folder of its own to write a dex into")
        return write_dex(repo, root, open_repo=open_repo, again=bool(body.get("again")))
    if do == "merge":
        root = folder_root()
        if root is None:
            raise ValueError("this runtime has no folder of its own to write a merged dex into")
        return merge_dexes(repo, root, body, open_repo=open_repo)
    return focus.act(repo, body)


def top(repo) -> dict:
    from graph_scale_dynamics.operations import push, register
    state = focus.load(repo)
    return dict(push.reading(repo, state), focus=state is not None,
                register=register.with_progress(register.named_now(register.top_of(repo), state), state),
                again=run_again_of(repo, state), classes=classes_of(repo))


def run_again_of(repo, state) -> dict | None:
    if not focus.by_hand(state):
        return None
    synced = sync_of(repo, state) or {}
    return {"laws": ((synced.get("phases") or [{}])[0]).get("of"), "ended": ((synced.get("phases") or [{}])[0]).get("done"),
            "so_far": synced.get("so_far"), "eta": synced.get("eta"), "in_turn": synced.get("in_turn")} if synced.get("phases") else None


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
    from graph_scale_dynamics.operations import dex_law as D
    from graph_scale_dynamics.operations import law_place, retired
    given = str((query.get("law") or [""])[0]).strip()
    campaign = str((query.get("campaign") or [""])[0]).strip() or None
    if not given:
        raise ValueError("name the law: /api/focus/law?law=<id>&campaign=<campaign>")
    state = focus.load(repo)
    kept = retired.shown(state, D.marked(repo, import_folder())).get(given)
    return dict(law_place.reading(repo, state, given, campaign),
                **({"retired": {key: kept.get(key) for key in ("why", "again")}} if kept else {}))


def dex_law(repo, query: dict) -> dict:
    from graph_scale_dynamics.operations import dex_law as D
    from graph_scale_dynamics.operations import register
    given = str((query.get("law") or [""])[0]).strip()
    if not given:
        raise ValueError("name the law: /api/focus/dex-law?law=<id>")
    found = D.reading(repo, given, import_folder())
    names = (focus.load(repo) or {}).get("names") or {}
    return dict(found, name=register.shown_name(found.get("law"), None, found.get("codes"), names))


def get(handler, db_path: str, parts: list[str]) -> None:
    if parts not in (["api", "focus"], ["api", "focus", "top"], ["api", "focus", "law"], ["api", "focus", "dex-law"],
                     ["api", "focus", "dex-laws"], ["api", "focus", "fold"], ["api", "focus", "landscape"]):
        return handler._json({"error": "use /api/focus, /api/focus/top, /api/focus/law, /api/focus/dex-law, "
                                       "/api/focus/dex-laws, /api/focus/landscape or /api/focus/fold"}, 404)
    try:
        with Repo(db_path) as repo:
            if parts[-1] == "fold":
                from urllib.parse import parse_qs, urlparse
                return handler._json(fold_of(repo, parse_qs(urlparse(handler.path).query)))
            if parts[-1] == "dex-law":
                from urllib.parse import parse_qs, urlparse
                return handler._json(dex_law(repo, parse_qs(urlparse(handler.path).query)))
            if parts[-1] == "dex-laws":
                from graph_scale_dynamics.operations import dex_law as listing
                return handler._json(listing.listing(repo, import_folder()))
            if parts[-1] == "landscape":
                from urllib.parse import parse_qs, urlparse

                from graph_scale_dynamics.operations import landscape_page
                return handler._json(landscape_page.answer(repo, import_folder(), folder_root(), parse_qs(urlparse(handler.path).query)))
            if parts[-1] == "law":
                from urllib.parse import parse_qs, urlparse
                return handler._json(law(repo, parse_qs(urlparse(handler.path).query)))
            handler._json(top(repo) if parts[-1] == "top" else slim_answer(repo))
    except ValueError as exc:
        handler._json({"error": str(exc)}, 400)
    except Exception as exc:  # noqa: BLE001
        handler._json({"error": f"{type(exc).__name__}: {exc}"}, 500)


UPLOAD = ["api", "focus", "upload"]
UPLOAD_TYPE = "application/octet-stream"
UPLOAD_NOTE_TRIES = 20


UPLOADS = "uploads"


def note_upload(repo, found: dict) -> bool:
    import time

    from graph_scale_dynamics.domain.model import utc_now
    for _attempt in range(UPLOAD_NOTE_TRIES):
        try:
            with mutation_lock(repo, focus.FLAG):
                state = focus.load(repo)
                if state is None:
                    return False
                noted = {"at": utc_now(), "uploaded": found["name"], "bytes": found["bytes"], "kind": found.get("kind")}
                state.setdefault("events", []).append(noted)
                state.setdefault(UPLOADS, []).append(noted)
                focus.save(repo, state)
                return True
        except StudyBusy:
            time.sleep(0.5)
    return False


def upload(handler, db_path: str, max_bytes: int) -> None:
    from urllib.parse import parse_qs, urlparse

    from graph_scale_dynamics.operations import imports
    try:
        length = int(handler.headers.get("Content-Length", -1))
    except ValueError:
        length = -1
    if length < 0:
        handler.close_connection = True
        return handler._json({"error": "an upload carries its Content-Length"}, 411)
    if length > max_bytes:
        handler.close_connection = True
        return handler._json({"error": f"an upload is at most {max_bytes:,} bytes"}, 413)
    name = str((parse_qs(urlparse(handler.path).query).get("name") or [""])[0])
    try:
        found = imports.receive(import_folder(), name, handler.rfile, length)
    except ValueError as exc:
        handler.close_connection = True
        return handler._json({"error": str(exc)}, 400)
    with Repo(db_path) as repo:
        busy = in_hand_of(repo, focus.load(repo)) if found.get("kind") == "dex" else None
        if busy:
            (Path(found["folder"]) / found["name"]).unlink(missing_ok=True)
            return handler._json({"error": f"not taken: {busy['why']}", "in_hand": busy}, 409)
        noted = note_upload(repo, found)
    handler._json(dict(found, ok=True, did="upload", noted=noted))


RATIOS_EVERY = 60.0
_RATIOS: dict[str, tuple[float, dict]] = {}


def run_ratios_of(repo, state) -> dict:
    import time

    from graph_scale_dynamics.operations import dex_groups, study_seed
    home = study_seed.campaign_of(state) if state else None
    key = f"{id(repo.conn)}:{home}"
    held = _RATIOS.get(key)
    if held and time.monotonic() - held[0] < RATIOS_EVERY:
        return held[1]
    try:
        found = dex_groups.wall_ratios(repo, home)
    except Exception as exc:  # noqa: BLE001
        return {"by_n": {}, "why": f"{type(exc).__name__}: {exc}"[:200]}
    out = {"by_n": {str(n): round(float(ratio), 3) for n, ratio in sorted(found.items())},
           "said": "at each size, the median over the dex's laws run here of a seed's wall seconds here against the "
                   f"seconds its record gives a seed: a run's whole work beside its chains, read once "
                   f"{dex_groups.RATIO_FROM} laws have run at that size"}
    _RATIOS[key] = (time.monotonic(), out)
    return out


def in_hand_of(repo, state) -> dict | None:
    from graph_scale_dynamics.operations import dex_check
    try:
        return dex_check.in_hand(repo, state)
    except Exception as exc:  # noqa: BLE001
        return {"why": f"whether a dex is in hand could not be read: {str(exc)[:200]}", "unread": True}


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
            handler._json(dict(done, **slim_answer(repo)))
    except StudyBusy as exc:
        handler._json({"error": str(exc), "retryable": True}, 503)
    except ValueError as exc:
        handler._json({"error": str(exc)}, 400)
    except Exception as exc:  # noqa: BLE001
        handler._json({"error": f"{type(exc).__name__}: {exc}"}, 500)
