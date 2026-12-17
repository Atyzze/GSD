from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import threading
import time
from pathlib import Path

CONTRACT = "gsd-landscape-page-1"
MODULE = "graph_scale_dynamics.operations.landscape_page"
FOLDER, LOG = "landscape", "landscape.log"
KEPT, LISTED, EVERY_SECONDS, NICE = 12, 24, 30.0, 10
USUAL_SECONDS_A_BYTE = 2e-6
SOON = 0.5
_STARTING = threading.Lock()


def folder_of(root) -> Path:
    return Path(root) / "var" / FOLDER


def dexes(import_folder, root) -> list[Path]:
    from graph_scale_dynamics.operations import dex, hand_fed
    found = []
    for place in (import_folder, Path(root) / dex.FOLDER if root is not None else None):
        if place is not None and Path(place).is_dir():
            found += [path for path in Path(place).iterdir() if dex.is_dex_path(path) and not hand_fed.is_file(path)]
    by_name: dict[str, Path] = {}
    for path in sorted(found, key=lambda path: path.stat().st_mtime_ns, reverse=True):
        by_name.setdefault(dex.name_of(path), path)
    return list(by_name.values())[:LISTED]


def usual(repo, import_folder, held: list[Path]) -> tuple[Path | None, Path | None]:
    from graph_scale_dynamics.operations import dex, dex_check, focus, study_seed
    state = focus.load(repo)
    read_in = [path for record in (study_seed.records(state) if state else []) if study_seed.selected(record)
               and (path := dex_check.path_of(import_folder, str(record.get("bundle")))) is not None and dex.is_dex_path(path)]
    last = (dex.written(repo) or {}).get("path")
    after = Path(last) if last and Path(last).exists() else None
    before = next((path for path in read_in if after is None or dex.name_of(path) != dex.name_of(after)), None)
    if after is None:
        after = next((path for path in held if before is None or dex.name_of(path) != dex.name_of(before)), None) if before else None
    return before, after


def _stamp(path: Path) -> list:
    from graph_scale_dynamics.operations import dex
    found = path.stat()
    return [dex.name_of(path), found.st_mtime_ns, found.st_size]


def key_of(before: Path, after: Path) -> str:
    from graph_scale_dynamics.research import landscape
    said = json.dumps([CONTRACT, landscape.CONTRACT, _stamp(before), _stamp(after)])
    return hashlib.sha256(said.encode("utf-8")).hexdigest()[:20]


def _json(path: Path) -> dict | None:
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return found if isinstance(found, dict) else None


def _write(path: Path, found: dict) -> None:
    spare = path.with_name(path.name + ".part")
    spare.write_text(json.dumps(found, sort_keys=True, default=str), encoding="utf-8")
    os.replace(spare, path)


def standing(root, before: Path, after: Path, *, now: float | None = None) -> dict:
    from graph_scale_dynamics.operations import dex_writer
    key, place = key_of(before, after), folder_of(root)
    made = _json(place / f"{key}.json")
    if made is not None:
        return {"state": "ready", "made": made}
    on = _json(place / f"{key}.on.json")
    if on is None:
        return {"state": "none"}
    if on.get("failed"):
        return {"state": "failed", "why": on["failed"]}
    if dex_writer.gone(on.get("by")):
        return {"state": "none"}
    clock = time.time() if now is None else float(now)
    spent, share = max(0.0, clock - float(on.get("at") or clock)), float(on.get("share") or 0.0)
    whole = spent / share if share >= SOON else max(float(on.get("usual") or 1.0), spent * 1.1)
    return {"state": "running", "share": round(min(0.99, max(share, spent / whole if whole else 0.0)), 3), "what": on.get("what"),
            "seconds": round(spent, 1), "left": round(max(0.0, whole - spent), 1)}


def busy(root, key: str) -> bool:
    from graph_scale_dynamics.operations import dex_writer
    return any((on := _json(path)) and not on.get("failed") and not dex_writer.gone(on.get("by"))
               for path in folder_of(root).glob("*.on.json") if path.name != f"{key}.on.json")


def bytes_of(path: Path) -> int:
    return path.stat().st_size if path.is_file() else sum(part.stat().st_size for part in path.rglob("*") if part.is_file())


def usual_seconds(root, before: Path, after: Path) -> float:
    found = [made["took"] / made["bytes"] for path in folder_of(root).glob("*.json")
             if not path.name.endswith(".on.json") and (made := _json(path)) and made.get("took") and made.get("bytes")]
    return round((max(found) if found else USUAL_SECONDS_A_BYTE) * (bytes_of(before) + bytes_of(after)), 1)


def start(root, before: Path, after: Path) -> dict:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.operations import dex_writer
    from graph_scale_dynamics.operations.process_ownership import owned_env, popen_owned
    with _STARTING:
        found = standing(root, before, after)
        if found["state"] != "none":
            return found
        place, key = folder_of(root), key_of(before, after)
        if busy(root, key):
            return {"state": "waiting", "why": "another two dexes are being compared: these come next"}
        place.mkdir(parents=True, exist_ok=True)
        on = place / f"{key}.on.json"
        on.unlink(missing_ok=True)
        logs = Path(root) / "var" / "log"
        with open((logs if logs.is_dir() else place) / LOG, "ab") as log:
            child = popen_owned([sys.executable, "-m", MODULE, str(before), str(after), "--root", str(root)], cwd=str(PROJECT_ROOT),
                                stdout=log, stderr=log, env=owned_env(), start_new_session=True)
        if not on.exists():
            _write(on, {"by": dex_writer.mark(child.pid), "at": time.time(), "share": 0.0, "usual": usual_seconds(root, before, after)})
        threading.Thread(target=child.wait, name="gsd-landscape-reaper", daemon=True).start()
    return standing(root, before, after)


def made_now(root, before: Path, after: Path) -> dict:
    from graph_scale_dynamics.operations import dex_writer
    from graph_scale_dynamics.research import landscape
    place = folder_of(root)
    place.mkdir(parents=True, exist_ok=True)
    key, began = key_of(before, after), time.time()
    on, by, took = place / f"{key}.on.json", dex_writer.mark(), usual_seconds(root, before, after)

    def report(share: float, what: str) -> None:
        _write(on, {"by": by, "at": began, "share": share, "what": what, "usual": took})
    report(0.0, "starting")
    try:
        made = dict(landscape.read(before, after, report=report), took=round(time.time() - began, 1), bytes=bytes_of(Path(before)) + bytes_of(Path(after)))
    except Exception as exc:  # noqa: BLE001
        _write(on, {"by": by, "at": began, "failed": f"{exc}" if isinstance(exc, ValueError) else f"{type(exc).__name__}: {exc}"})
        raise
    _write(place / f"{key}.json", made)
    on.unlink(missing_ok=True)
    for old in sorted((path for path in place.glob("*.json")), key=lambda path: path.stat().st_mtime_ns, reverse=True)[KEPT:]:
        old.unlink(missing_ok=True)
    return made


def named(repo, made: dict) -> dict:
    from graph_scale_dynamics.operations import focus, register
    from graph_scale_dynamics.research import landscape
    names = (focus.load(repo) or {}).get("names") or {}
    codes = made.get("codes") or {}
    return {law: name for law in landscape.shown(made) if (name := register.shown_name(law, None, codes.get(law), names))}


def answer(repo, import_folder, root, query: dict) -> dict:
    from graph_scale_dynamics.operations import dex
    held = dexes(import_folder, root) if root is not None else []
    before, after = usual(repo, import_folder, held)
    by_name = {dex.name_of(path): path for path in [*held, *(path for path in (before, after) if path is not None)]}
    asked = [str((query.get(side) or [""])[0]).strip() for side in ("before", "after")]
    unknown = [name for name in asked if name and name not in by_name]
    if unknown:
        raise ValueError(f"no dex of that name in the import folder or among those written here: {', '.join(unknown)}")
    before, after = by_name.get(asked[0], before), by_name.get(asked[1], after)
    out = {"contract": CONTRACT, "dexes": list(by_name), "before": dex.name_of(before) if before else None,
           "after": dex.name_of(after) if after else None}
    if before is None or after is None or before == after:
        why = ("choose two different dexes" if before is not None and before == after
               else "two dexes are needed: one read in or laid in the import folder, and one written here")
        return dict(out, state="none", why=why)
    found = start(root, before, after)
    if found["state"] != "ready":
        return dict(out, **found)
    return dict(out, state="ready", made=found["made"], names=named(repo, found["made"]))


def keep_ready(db_path: str, folder, stop: threading.Event, *, every: float = EVERY_SECONDS) -> None:
    from graph_scale_dynamics.db.repo import Repo
    while not stop.wait(every):
        try:
            place = folder()
            if place is None:
                continue
            with Repo(db_path) as repo:
                before, after = usual(repo, place, [])
            if before is not None and after is not None and standing(Path(place).parent, before, after)["state"] == "none":
                start(Path(place).parent, before, after)
        except Exception:  # noqa: BLE001
            continue


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog=MODULE)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args(argv)
    from graph_scale_dynamics.operations.process_ownership import die_with_owner
    die_with_owner()
    os.nice(NICE)
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    try:
        made = made_now(args.root, args.before, args.after)
    except Exception as exc:  # noqa: BLE001
        print(f"{stamp} {args.before.name} and {args.after.name} not compared: {type(exc).__name__}: {exc}", flush=True)
        return 1
    print(f"{stamp} {args.before.name} and {args.after.name} compared in {made['took']:g} s: {made['headline']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
