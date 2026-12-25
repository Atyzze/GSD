from __future__ import annotations

import json
import os
import time
from urllib.parse import parse_qs, urlparse

from graph_scale_dynamics.classes import pages
from graph_scale_dynamics.db.control_documents import StudyBusy, mutation_lock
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


def var_folder():
    from pathlib import Path
    blobs = blobs_of(folder_root())
    return None if blobs is None else Path(blobs).parent


def video_folder():
    from graph_scale_dynamics.operations import films
    root = folder_root()
    return None if root is None else root / films.VIDEO_FOLDER


def with_its_videos(found: dict, law: str) -> dict:
    from graph_scale_dynamics.operations import films
    video = video_folder()
    offered = found.get("films")
    return dict(found, stamp=f"{found['stamp']}.{films.digest_of(video, law)}", **({"films": films.with_its_files(offered, law, video)} if offered else {}))


def with_its_surfaces(repo, found: dict, law: str) -> dict:
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.operations import surfaces
    root = blobs_of(folder_root())
    said = surfaces.of_law(repo, None if root is None else BlobStore.reader(root), law, folder=str(root))
    return found if said is None else dict(found, surfaces=said)


def surfaces_of_the_folder(repo) -> dict:
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.operations import surfaces
    root = blobs_of(folder_root())
    return surfaces.of_folder(repo, None if root is None else BlobStore.reader(root), folder=str(root))


def seen_of(repo, query: dict) -> dict:
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.operations import law_seen
    root, given = blobs_of(folder_root()), str((query.get("law") or [""])[0]).strip()
    blobs = None if root is None else BlobStore.reader(root)
    return law_seen.of_law(repo, blobs, given, folder=str(root)) if given else law_seen.of_folder(repo, blobs, folder=str(root))


def dex_reading(repo) -> dict:
    from graph_scale_dynamics.operations import central_work, dex
    root = folder_root()
    return dict({k: v for k, v in dex.written(repo).items() if k not in ("laws", "members")},
                folder=None if root is None else str(root / dex.FOLDER),
                kept={"hourly": dex.KEPT_HOURLY, "daily": dex.KEPT_DAILY, "monthly": dex.KEPT_MONTHLY},
                writing=dex.writing_now(repo), failed=dex.write_failed(repo), every_seconds=dex.EVERY_SECONDS,
                central_work=central_work.said(repo))


def read_in_level(repo, state) -> int | None:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.operations import dex_level, study_seed
    from graph_scale_dynamics.operations import study_design as SD
    if focus.by_hand(state):
        return dex_level.of(repo, study_seed.campaign_of(state)) or dex_level.FIRST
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
    from graph_scale_dynamics.operations import imports, told_ahead, run_on, zone_live, zone_search
    from graph_scale_dynamics.scheduling import work_groups
    state = focus.load(repo)
    synced = sync_of(repo, state)
    return {"contract": PAGE_CONTRACT, "focus": focus.reading(repo), "studies": focus.studies(repo),
            "dex": dex_reading(repo), "zone_now": zone_live.safe(repo, state),
            "work": focus.work_of(repo, state), "paper": dict(told_ahead.kept(repo), about=told_ahead.SAID),
            "workload": work_groups.reading(repo), "defaults": focus.settings_of(focus.plan()),
            "run_on": run_on.reading(repo), "run_on_lists": run_on.lists(focus.studies(repo)),
            "imports": dict(imports.listing(import_folder(), seeded=(state or {}).get("seeded")),
                            level=read_in_level(repo, state), check=zone_search.planned(state, "check", None), workers=workers_of(repo), in_hand=in_hand_of(repo, state),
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
            listed = behaviour_list.said(repo)
            return behaviour_list.strip(listed, timeline, ((synced or {}).get("eta") or {}).get("list_share")) if listed else None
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


def act(repo, body: dict, *, open_repo=None) -> dict:
    from graph_scale_dynamics.operations import imports
    do = str(body.get("do") or "")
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
    if do == "dex_level":
        from graph_scale_dynamics.operations import dex_level
        return {"ok": True, "did": do, "dex_level": dex_level.press(repo, body.get("n"))}
    if do in ("engine_bench", "engine_bench_stop"):
        from graph_scale_dynamics.operations import engine_bench
        return {"ok": True, "did": do, "bench": engine_bench.press(repo, body.get("sizes"), body.get("engines")) if do == "engine_bench"
                else engine_bench.stop(repo)}
    if do in ("craft", "craft_stop"):
        from graph_scale_dynamics.operations import hand_crafted
        return {"ok": True, "did": do, "crafted": hand_crafted.press(repo, body) if do == "craft" else hand_crafted.stop(repo, str(body.get("law") or ""))}
    if do == "own_films":
        from graph_scale_dynamics.operations import own_films
        return {"ok": True, "did": do, "own_films": own_films.press(repo, body.get("share"))}
    if do == "to_the_end":
        from graph_scale_dynamics.operations import to_the_end
        return {"ok": True, "did": do, "to_the_end": to_the_end.press(repo, body.get("share"))}
    if do == "bring_back":
        from graph_scale_dynamics.operations import retired
        return {"ok": True, "did": do, **retired.pressed(repo, body.get("laws"), import_folder())}
    if do == "dex":
        root = folder_root()
        if root is None:
            raise ValueError("this runtime has no folder of its own to write a dex into")
        return write_dex(repo, root, open_repo=open_repo, again=bool(body.get("again")))
    if do == "run":
        from graph_scale_dynamics.operations import run_window
        return {"ok": True, "did": do, "run": run_window.press(repo, body)}
    if do == "end_all":
        from graph_scale_dynamics.operations import held_runs
        return {"ok": True, "did": do, **held_runs.end_all(repo, body.get("law"), body.get("n"))}
    if do == "film":
        from graph_scale_dynamics.artifact_store.blobstore import BlobStore
        root = blobs_of(folder_root())
        if body.get("so_far") is not None:
            from graph_scale_dynamics.operations import run_window
            return {"ok": True, "did": do, **run_window.ask_for_video(repo, str(body["so_far"]), blob_root=root, video=video_folder())}
        return focus.act(repo, body, video=video_folder(), blobs=None if root is None else BlobStore.reader(root))
    return focus.act(repo, body)


def top(repo) -> dict:
    from graph_scale_dynamics.operations import push, register
    state = focus.load(repo)
    return dict(push.reading(repo, state), focus=state is not None,
                register=register.with_progress(register.named_now(register.top_of(repo), state), state),
                classes=classes_of(repo))


def dex_progress_of(repo) -> dict:
    from graph_scale_dynamics.operations import dex_progress, imports
    state = focus.load(repo)
    return dex_progress.reading(repo, state, sync_of(repo, state) if focus.by_hand(state) else None,
                                imports.listing(import_folder(), seeded=(state or {}).get("seeded"), reader=None))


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
    from graph_scale_dynamics.operations import law_now, law_place, law_seen, retired
    given = str((query.get("law") or [""])[0]).strip()
    campaign = str((query.get("campaign") or [""])[0]).strip() or None
    if not given:
        raise ValueError("name the law: /api/focus/law?law=<id>&campaign=<campaign>")

    def read() -> dict:
        state = focus.load(repo)
        kept = retired.shown(state, D.marked(repo, import_folder(), state)).get(given)
        return dict(law_place.reading(repo, state, given, campaign),
                    **({"retired": {key: kept.get(key) for key in ("why", "again")}} if kept else {}))

    return dict(with_its_surfaces(repo, with_its_videos(law_now.kept(repo, given, campaign, read), given), given), ran=law_seen.ran(repo, given))


def law_as_it_stands(repo, query: dict) -> dict:
    from graph_scale_dynamics.operations import films, law_now
    given = str((query.get("law") or [""])[0]).strip()
    if not given:
        raise ValueError("name the law: /api/focus/law-now?law=<id>")
    now = law_now.reading(repo, given)
    so_far = [film for film in films.films_of(repo, given, so_far=True) if film["sweep"] is not None and film["status"] in films.OPEN]
    now["films"] += [{key: film.get(key) for key in ("attempt", "status", "start", "n", "seed", "sweep", "left", "waits", "expected")} for film in films.timed(repo, so_far)]
    return dict(now, stamp=f"{now['stamp']}.{films.digest_of(video_folder(), given)}")


def dex_law(repo, query: dict) -> dict:
    from graph_scale_dynamics.operations import dex_law as D
    from graph_scale_dynamics.operations import register
    given = str((query.get("law") or [""])[0]).strip()
    if not given:
        raise ValueError("name the law: /api/focus/dex-law?law=<id>")
    found = D.reading(repo, given, import_folder())
    names = (focus.load(repo) or {}).get("names") or {}
    return dict(found, name=register.shown_name(found.get("law"), None, found.get("codes"), names))


def film(handler, repo, query: dict) -> bool:
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.operations import films, small_videos
    from graph_scale_dynamics.services.api import readings_route
    from graph_scale_dynamics.infrastructure import film_parts
    root, named = getattr(readings_route, "BLOBS_ROOT", None) or blobs_of(folder_root()), str((query.get("file") or [""])[0])
    part, small, most = "film" if named else str((query.get("part") or ["film"])[0]), None, film_parts.PART_BYTES

    def found(part: str):
        return films.served_by_name(video_folder(), str((query.get("law") or [""])[0]), named) if named else films.served(
            repo, str((query.get("attempt") or [""])[0]), part, video=video_folder(), blobs=None if root is None else BlobStore.reader(root))
    try:
        path, content_type, name = found(part)
        if (query.get("size") or [""])[0] == "small" and part in ("film", "cover") and var_folder() is not None:
            small = small_videos.standing(var_folder(), path if part == "film" else found("film")[0])
    except FileNotFoundError as gone:
        return handler._json({"error": str(gone)}, 404)
    if small is not None and small["state"] == small_videos.READY:
        path, most = (small["film"], small_videos.PART_BYTES) if part == "film" else (small["picture"], most)
    elif small is not None and small["state"] == small_videos.COMING and part == "film":
        return handler._json({"error": "the small version of this video is being made; ask again shortly", "retryable": True}, 503)
    return film_parts.send(handler, path, content_type, download=name, whole=handler._send_file, most=most)


def get(handler, db_path: str, parts: list[str]) -> None:
    if parts not in (["api", "focus"], ["api", "focus", "top"], ["api", "focus", "law"], ["api", "focus", "law-now"], ["api", "focus", "dex-law"],
                     ["api", "focus", "dex-laws"], ["api", "focus", "fold"], ["api", "focus", "landscape"], ["api", "focus", "film"],
                     ["api", "focus", "classes"], ["api", "focus", "class"], ["api", "focus", "class-films"], ["api", "focus", "dex-progress"],
                     ["api", "focus", "engines"], ["api", "focus", "craft"], ["api", "focus", "craft-check"], ["api", "focus", "to-the-end"],
                     ["api", "focus", "own-films"], ["api", "focus", "law-edges"], ["api", "focus", "surfaces"], ["api", "focus", "seen"], ["api", "focus", "run"]):
        return handler._json({"error": "use /api/focus, /api/focus/top, /api/focus/law, /api/focus/law-now, /api/focus/dex-law, "
                                       "/api/focus/dex-laws, /api/focus/landscape, /api/focus/film, /api/focus/fold, /api/focus/classes, "
                                       "/api/focus/class, /api/focus/class-films, /api/focus/engines, /api/focus/craft, /api/focus/craft-check, /api/focus/own-films, /api/focus/law-edges, /api/focus/surfaces, /api/focus/seen, /api/focus/run, /api/focus/to-the-end or /api/focus/dex-progress"}, 404)
    asked = parse_qs(urlparse(handler.path).query)
    try:
        with Repo(db_path) as repo:
            if parts[-1] == "fold":
                return handler._json(fold_of(repo, asked))
            if parts[-1] in ("classes", "class"):
                since = (asked.get("since") or [None])[0]
                return handler._json(pages.listing(repo, since) if parts[-1] == "classes" else
                                     pages.page(repo, (asked.get("number") or [""])[0], since))
            if parts[-1] == "engines":
                from graph_scale_dynamics.operations import engine_bench
                number = (asked.get("bench") or [""])[0]
                return handler._json(engine_bench.reading(repo, workers_of(repo), int(number) if number.isdigit() else None))
            if parts[-1] == "craft":
                from graph_scale_dynamics.operations import hand_crafted
                return handler._json(hand_crafted.reading(repo, (asked.get("law") or [""])[0].strip() or None, asked["find"][0] if asked.get("find") else None))
            if parts[-1] == "to-the-end":
                from graph_scale_dynamics.operations import to_the_end
                return handler._json(to_the_end.reading(repo))
            if parts[-1] == "own-films":
                from graph_scale_dynamics.operations import own_films
                return handler._json(own_films.reading(repo))
            if parts[-1] == "law-edges":
                from graph_scale_dynamics.operations import law_edges
                return handler._json(law_edges.shown(repo))
            if parts[-1] == "surfaces":
                return handler._json(surfaces_of_the_folder(repo))
            if parts[-1] == "seen":
                return handler._json(seen_of(repo, asked))
            if parts[-1] == "run":
                from graph_scale_dynamics.operations import run_window
                if asked.get("way"):
                    return handler._json(run_window.way_of(repo, (asked.get("job") or [""])[0], var=var_folder(), blob_root=blobs_of(folder_root()), held=asked["way"][0], after=int((asked.get("after") or ["0"])[0])))
                return handler._json(run_window.reading(repo, (asked.get("job") or [""])[0], blob_root=blobs_of(folder_root()), video=video_folder(), have=(asked.get("have") or [None])[0]))
            if parts[-1] == "craft-check":
                from graph_scale_dynamics.operations import hand_crafted
                return handler._json(hand_crafted.checked(repo, json.loads((asked.get("spec") or ["null"])[0])))
            if parts[-1] == "dex-progress":
                return handler._json(dex_progress_of(repo))
            if parts[-1] == "class-films":
                from graph_scale_dynamics.operations import films
                return handler._json({"films": films.of_laws(repo, [row["law"] for row in pages.page(repo, (asked.get("number") or [""])[0])["members"]])})
            if parts[-1] == "film":
                return film(handler, repo, asked)
            if parts[-1] == "dex-law":
                return handler._json(dex_law(repo, asked))
            if parts[-1] == "dex-laws":
                from graph_scale_dynamics.operations import dex_law as listing
                return handler._json(listing.listing(repo, import_folder()))
            if parts[-1] == "landscape":
                from graph_scale_dynamics.operations import landscape_page
                return handler._json(landscape_page.answer(repo, import_folder(), folder_root(), asked))
            if parts[-1] in ("law", "law-now"):
                return handler._json((law if parts[-1] == "law" else law_as_it_stands)(repo, asked))
            handler._json(top(repo) if parts[-1] == "top" else slim_answer(repo))
    except ValueError as exc:
        handler._json({"error": str(exc)}, 400)
    except Exception as exc:  # noqa: BLE001
        handler._json({"error": f"{type(exc).__name__}: {exc}"}, 500)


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
