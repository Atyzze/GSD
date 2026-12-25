from __future__ import annotations

import json
import os
from pathlib import Path
from graph_scale_dynamics.db.control_documents import study_mutation
from graph_scale_dynamics.infrastructure import archives

CONTRACT = "gsd-imports-3"
FOLDER = "import"
INDEX = "import_index.json"
READ_VERSION = 3
STUDY = "study.json"
_OURS: dict = {}


def folder_of(report_root) -> Path | None:
    if report_root is None:
        return None
    return Path(report_root).parent.parent / FOLDER


def _var_of(folder: Path) -> Path:
    return folder.parent / "var"


DEX = "dex.json"


def is_bundle(path: Path) -> bool:
    from graph_scale_dynamics.operations import blob, hand_fed
    if path.name.startswith(".") or blob.is_blob(path):
        return False
    if path.is_file():
        return archives.is_named(path) or hand_fed.is_file(path)
    from graph_scale_dynamics.operations import dex as D
    return path.is_dir() and (any((path / name).is_file() or len(list(path.glob(f"*/{name}"))) == 1
                                  for name in (STUDY, DEX)) or D.is_dex_path(path))


def _stamp(path: Path) -> list:
    if path.is_file():
        st = path.stat()
        return [st.st_size, st.st_mtime_ns]
    inner = next((p for name in (STUDY, DEX, "manifest.json") for p in [path / name, *path.glob(f"*/{name}")]
                  if p.is_file()), path)
    st = inner.stat()
    return [st.st_size, st.st_mtime_ns]


def _bytes(path: Path) -> int:
    if path.is_file():
        return path.stat().st_size
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def _ours() -> dict:
    if "science" not in _OURS:
        from graph_scale_dynamics.reporting import science_contract
        _OURS["science"] = science_contract.science()[0]
    return _OURS["science"]


def price_of(path: Path) -> dict | None:
    from graph_scale_dynamics.operations import dex
    try:
        part = dex.read_part(path)
    except Exception:  # noqa: BLE001
        return None
    if part.get("kind") != dex.DEX:
        return None
    seconds: dict[int, float] = {}
    for row in part.get("chains") or []:
        if row.get("n") and row.get("seconds") is not None:
            seconds[int(row["n"])] = seconds.get(int(row["n"]), 0.0) + float(row["seconds"])
    return {"seconds_by_n": {str(n): round(value, 1) for n, value in sorted(seconds.items())},
            "said": "the record's own chain seconds at each size, times what a run here takes against the seconds its "
                    "record gives it where the dex's laws have run at that size here; else those seconds alone, which "
                    "leave out a run's work beside its chains (dex 190 read again on the host took 2.2 times them)"}


def read_one(path: Path) -> dict:
    from graph_scale_dynamics.operations import hand_fed, study_seed
    try:
        bundle = study_seed.read(path, at_the_door=False)
    except Exception as exc:  # noqa: BLE001
        return {"readable": False, "why": f"{type(exc).__name__}: {exc}"[:300]}
    kind = hand_fed.WORDS if bundle.get("hand_fed") else bundle.get("kind") or "study bundle"
    return {"readable": True, "bundle": bundle["name"], "study": bundle["study"], "built_utc": bundle["built_utc"],
            "build": bundle.get("build"), "laws": len(bundle["specs"]), "scoring": len(bundle["scoring"]),
            "laws_only": len(bundle.get("laws_only") or []), "prior": len(bundle.get("prior_laws") or []),
            "part": kind, "regions": len(bundle["regions"]), "science": bundle["science"], "sha256": bundle["sha256"],
            "price": price_of(path) if kind == "dex" else None,
            "recorded": len(bundle.get("recorded") or []) if kind == "dex" else None, "version": READ_VERSION}


def _index(var: Path) -> dict:
    try:
        found = json.loads((var / INDEX).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def _save_index(var: Path, index: dict) -> None:
    try:
        var.mkdir(parents=True, exist_ok=True)
        part = var / (INDEX + ".part")
        part.write_text(json.dumps(index, sort_keys=True), encoding="utf-8")
        os.replace(part, var / INDEX)
    except OSError:
        return


def _in_map(record: dict | None) -> dict | None:
    if not record:
        return None
    from graph_scale_dynamics.operations import study_seed
    return {"at": record.get("at"), "laws_added": record.get("laws_added"), "regions": record.get("regions") or [],
            "selected": study_seed.selected(record), "let_go_utc": record.get("let_go_utc"),
            "laws_recorded": record.get("laws_recorded", record.get("laws") is not None),
            "laws_standing": record.get("laws_standing", len(record.get("laws") or {}))}


def listing(folder: Path | None, *, seeded: list | None = None, ours: dict | None = None,
            reader=read_one) -> dict:
    if folder is None:
        return {"contract": CONTRACT, "folder": None, "exists": False, "bundles": [],
                "why": "this runtime has no folder of its own, so no import folder"}
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        return {"contract": CONTRACT, "folder": str(folder), "exists": False, "bundles": [],
                "why": f"{type(exc).__name__}: {exc}"}
    var = _var_of(folder)
    index, kept, changed = _index(var), {}, False
    from graph_scale_dynamics.operations import study_seed
    done = {str(r.get("bundle") or ""): r for r in study_seed.records({"seeded": seeded or []})}
    hashes = {str(r.get("sha256")): name for name, r in done.items() if r.get("sha256") and study_seed.selected(r)}
    entries = []
    for path in sorted(folder.iterdir(), key=lambda p: p.name):
        if not is_bundle(path):
            continue
        stamp = _stamp(path)
        known = index.get(path.name)
        if not known or known.get("stamp") != stamp or (known["read"].get("readable")
                                                         and known["read"].get("version") != READ_VERSION):
            if reader is None:
                entries.append({"name": path.name, "bundle": study_seed.name_of(path), "readable": True, "reading": True, "in_folder": True,
                                "bytes": _bytes(path), "seeded": _in_map(done.get(study_seed.name_of(path)))})
                continue
            known = {"stamp": stamp, "read": reader(path)}
            changed = True
        kept[path.name] = known
        read = dict(known["read"])
        science = read.pop("science", None)
        if read.get("readable"):
            from graph_scale_dynamics.reporting import science_contract
            compared = science_contract.same(science, ours if ours is not None else _ours())
            read["science_same"], read["science_differ"] = compared["same"], compared["differ"]
        record = done.get(str(read.get("bundle") or ""))
        twin = hashes.get(str(read.pop("sha256", None) or ""))
        entries.append(dict(read, name=path.name, kind="archive" if path.is_file() else "folder", bytes=_bytes(path),
                            seeded=_in_map(record), in_folder=True,
                            identical_to=twin if twin and twin != read.get("bundle") else None))
    listed = {str(e.get("bundle") or "") for e in entries}
    for name, record in done.items():
        if name not in listed:
            entries.append({"name": name, "bundle": name, "readable": True, "in_folder": False, "kind": "read",
                            "study": record.get("study"), "built_utc": record.get("built_utc"),
                            "scoring": record.get("scoring"), "science_same": True, "seeded": _in_map(record)})
    if reader is not None and (changed or set(kept) != set(index)):
        _save_index(var, kept)
    return {"contract": CONTRACT, "folder": str(folder), "exists": True, "bundles": entries,
            "reading": READS}


def named(folder: Path | None, names) -> list[Path]:
    if folder is None:
        raise ValueError("this runtime has no folder of its own, so no import folder")
    picked = []
    for name in names or []:
        name = str(name or "")
        path = folder / name
        if not name or Path(name).name != name or not path.exists() or not is_bundle(path):
            raise ValueError(f"no study bundle named {name!r} in {folder}")
        picked.append(path)
    if not picked:
        raise ValueError("tick at least one bundle to seed from")
    return picked


def seed(repo, folder: Path | None, names) -> dict:
    from graph_scale_dynamics.operations import study_seed
    seeded, failed = [], []
    for path in named(folder, names):
        try:
            seeded.append(study_seed.seed(repo, path))
        except ValueError as exc:
            failed.append({"name": path.name, "why": str(exc)})
    note_whose(repo)
    if failed and not seeded:
        raise ValueError("; ".join(f"{f['name']}: {f['why']}" for f in failed))
    return {"seeded": seeded, "failed": failed}


def note_whose(repo) -> bool:
    from graph_scale_dynamics.operations import blob, focus, hand_fed, study_seed
    from graph_scale_dynamics.scheduling import pressed
    if not callable(getattr(repo, "get_flag", None)):
        return False
    given = {study_seed.name_of(name) for name in json.loads(repo.get_flag(hand_fed.GIVEN, "") or "[]")}
    own = [
        {"name": record["bundle"], "campaign": str(record["campaign"]), "asked": max(str(record.get(key) or "") for key in ("at", "read_again", "chosen_again_utc")),
         "laws": sorted({*(record.get("laws") or {}), *(record.get("laws_only") or {})})}
        for record in study_seed.records(focus.load(repo)) if study_seed.selected(record) and record.get("campaign") and str(record["bundle"]) not in given]
    return pressed.note_files(repo, [*own, *blob.files_brought(repo, own)])


SEEN = "import_seen"
STEADY: dict[str, list] = {}
_SAID: dict[str, list] = {}
READS = ("a dex or a study bundle put into this folder, its .zip or its unpacked folder, is read in by itself "
         "(an older .tar.zst too, where the host has zstd) once it has stood unchanged one pass of the folder: all its laws are run again here, classified, bounded, "
         "pushed, healed and written into this folder's dex; a file taken out lets go of what it brought, the readings "
         "already taken kept; put back, it is taken again; a file of the same name with other laws lets the old go and "
         "reads the new; a file that cannot be read is listed with why and holds nothing back; nothing in the folder "
         "is changed or removed. A blob, the unfinished work another folder wrote when it was stopped or paused, is read in once: its runs go on from where they were saved, "
         "and stay when the file is taken out")


def _known_read(folder: Path, path: Path, *, reader=read_one) -> dict:
    var = _var_of(folder)
    index = _index(var)
    stamp = _stamp(path)
    known = index.get(path.name)
    if not known or known.get("stamp") != stamp or (known["read"].get("readable")
                                                     and known["read"].get("version") != READ_VERSION):
        known = {"stamp": stamp, "read": reader(path)}
        index[path.name] = known
        _save_index(var, index)
    return known["read"]


def _attempt(name: str, did: str, act) -> dict:
    try:
        found = act() or {}
    except ValueError as exc:
        return {"bundle": name, "refused": str(exc)[:300]}
    return dict({k: v for k, v in found.items() if k not in ("laws", "laws_only")}, bundle=name, **{did: True})


def settle(repo, folder: Path | None, *, steady: dict | None = None, reader=read_one) -> list[dict]:
    from graph_scale_dynamics.operations import blob, dex, focus, hand_fed, study_seed
    if folder is None or not Path(folder).is_dir():
        return []
    state = focus.load(repo)
    hand_fed.given_by_the_design(repo, Path(folder), state)
    try:
        paths = [path for path in sorted(Path(folder).iterdir(), key=lambda p: p.name) if is_bundle(path)]
        stamps = {path.name: _stamp(path) for path in paths}
        blobs = blob.stamps_of(Path(folder))
    except OSError as exc:
        return [{"scan": "failed", "why": f"{type(exc).__name__}: {exc}"[:300]}]
    if state is None:
        return []
    before = STEADY if steady is None else steady
    still = {name for name, stamp in stamps.items() if before.get(name) == stamp}
    all_whole = still == set(stamps)
    of_blobs = dict(before)
    before.clear()
    before.update(stamps | blobs)
    here = {study_seed.name_of(path): path for path in paths}
    records = {str(r.get("bundle") or ""): r for r in study_seed.records(state)}
    seen, done, again = set(state.get(SEEN) or []), [], set()
    for name, record in records.items():
        if record.get("laws") is None:
            continue
        path = here.get(name)
        if path is None:
            if name in seen and study_seed.selected(record):
                done.append(_attempt(name, "let_go", lambda name=name: study_seed.release(repo, name)))
            continue
        if path.name not in still:
            continue
        sha = _known_read(Path(folder), path, reader=reader).get("sha256")
        if sha and record.get("sha256") and sha != record["sha256"]:
            if study_seed.selected(record):
                done.append(_attempt(name, "replaced", lambda name=name: study_seed.release(repo, name)))
            again.add(name)
        elif not study_seed.selected(record):
            done.append(_attempt(name, "taken_again", lambda name=name: study_seed.choose(repo, name)))
    taken = {name for name, record in records.items() if study_seed.selected(record)} - again
    for name, path in here.items():
        if path.name not in still or name in taken:
            continue
        read = _known_read(Path(folder), path, reader=reader)
        if read.get("readable"):
            continue
        still.discard(path.name)
        if _SAID.get(path.name) != stamps[path.name]:
            _SAID[path.name] = stamps[path.name]
            done.append({"bundle": name, "refused": f"it cannot be read: {read.get('why')}"[:300]})
    done += dex.absorb(repo, Path(folder), steady=still, studies=True, again=again)
    done += blob.settle(repo, Path(folder), steady=of_blobs, others_ready=all_whole)
    _note_seen(repo, set(here))
    note_whose(repo)
    return done


def stamps_of(folder: Path | None) -> dict:
    if folder is None or not Path(folder).is_dir():
        return {}
    from graph_scale_dynamics.operations import blob
    return {path.name: _stamp(path) for path in sorted(Path(folder).iterdir(), key=lambda p: p.name)
            if is_bundle(path)} | blob.stamps_of(Path(folder))


@study_mutation
def _note_seen(repo, here: set[str]) -> None:
    from graph_scale_dynamics.operations import focus, study_seed
    state = focus.load(repo)
    if state is None:
        return
    taken = {str(r.get("bundle")) for r in study_seed.records(state) if study_seed.selected(r)} & set(here)
    seen = set(state.get(SEEN) or [])
    if taken - seen:
        state[SEEN] = sorted(seen | taken)
        focus.save(repo, state)


__all__ = ["CONTRACT", "FOLDER", "READS", "READ_VERSION", "SEEN", "STEADY", "settle", "stamps_of", "folder_of", "is_bundle", "listing", "named", "note_whose",
           "price_of", "read_one", "seed"]
