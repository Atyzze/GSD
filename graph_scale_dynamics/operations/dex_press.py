from __future__ import annotations

import json
import re
import time
from pathlib import Path

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.operations import dex as D

CONTRACT = "gsd-dex-press-1"
PRESSING, PRESSED = "dex_pressing", "dex_pressed"
STALE_SECONDS = D.WRITING_STALE_SECONDS
MERGED = "merged"
RULE = ("each part read as a folder reads a dex in, a record made before every run carried its verdict kept apart "
        "(its laws given no reading and no class); the parts merged by one rule; the class numbers a dex with "
        "verdicts gave kept and the rest matched to them by their eight words; every class with its centre and bounds")


def matching(parts: list[dict]) -> list[dict]:
    from graph_scale_dynamics.operations import names
    out = []
    for index, part in enumerate(parts[1:], start=1):
        theirs = set(((part.get(names.KEY) or {}).get(names.NUMBERED)) or {})
        held = set(((D.registers_of(parts[:index]).get(names.KEY) or {}).get(names.NUMBERED)) or {})
        out.append({"part": str(part.get("name") or ""), "classes": len(theirs), "matched": len(theirs & held),
                    "new": len(theirs - held)})
    return out


def matching_words(found: list[dict]) -> list[str]:
    return [f"{one['part']}: {one['classes']:,} classes, {one['matched']:,} matched by their words to a class of "
            f"the parts before it, {one['new']:,} new" for one in found]


def press(paths, *, out: Path, label: str | None = None, science: dict | None = None, made_by: dict | None = None,
          verify_to=None, heal=None) -> dict:
    from graph_scale_dynamics.operations import prior
    began = time.monotonic()
    parts = [D.read_in(path) for path in paths or []]
    healed = None
    if heal:
        from graph_scale_dynamics.operations import heal as H
        record, folder = (D.read_part(path) for path in heal)
        healed = H.applied(record, folder)
    every = parts + ([healed] if healed is not None else [])
    if not every:
        raise ValueError("name a dex or study bundle, or a record to heal and the dex of the folder that read it again")
    if science is None:
        from graph_scale_dynamics.reporting import science_contract
        science = science_contract.science()[0]
    label = label or "_".join(sorted({str(part.get("study") or "x") for part in every}))
    dex = D.merge(every, science=science, made_by=dict(made_by or {"build": None, "folder": "tools/dex.py"},
                                                         study=label), verify_to=verify_to)
    kept_apart = prior.total(parts)
    from graph_scale_dynamics.operations import dex_export
    held = dex_export.held_laws(every, [{"laws": {str(entry["law"]): entry for entry in dex["laws"]}}])
    if kept_apart or held:
        dex["held_back"] = {**({"prior": kept_apart} if kept_apart else {}),
                            **({"held": held, "laws": len(held), "law_ids": [one["law"][:12] for one in held[:40]]}
                               if held else {})}
        changes = dex.get("changes") or {}
        dex["changes"] = dict(changes, words=list(changes.get("words") or []) + prior.words(kept_apart))
    from graph_scale_dynamics.operations import retired
    said_retired = retired.words(retired.mark(dex, None), every)
    changes = dex.get("changes") or {}
    dex["changes"] = dict(changes, words=list(changes.get("words") or []) + said_retired)
    D.with_classes(D.with_trails(dex))
    dex["central"] = D.central_of(dex, None, every)
    path = D.write(dex, Path(out), label)
    table = (dex.get("classes") or {}).get("table") or {}
    found = matching(every)
    said = {"contract": CONTRACT, "rule": RULE, "utc": utc_now(), "path": str(path), "name": path.name,
            "parts": [str(part.get("name") or "") for part in every], "laws": len(dex["laws"]),
            "top": len(dex["top"]), "regions": len(dex["regions"]), "chains": len(dex["chains"]),
            "sources": len(dex["sources"]), "verify_to": dex.get("verify_to"),
            "classes": len(table.get("classes") or []),
            "not_classed": int((table.get("not_classed") or {}).get("laws") or 0), "radius": table.get("radius"),
            "held_back": kept_apart, "prior": prior.words(kept_apart), "matching": found, "held": len(held),
            "matching_words": matching_words(found), "seconds": round(time.monotonic() - began, 1)}
    return {"dex": dex, "path": path, "healed": healed, "said": said}


def pressing(repo, *, now: float | None = None) -> dict | None:
    from graph_scale_dynamics.operations import dex_writer
    found = _flag(repo, PRESSING)
    if not found or dex_writer.gone(found):
        return None
    clock = time.time() if now is None else float(now)
    return found if clock - float(found.get("started") or 0.0) < STALE_SECONDS else None


def pressed(repo) -> dict | None:
    return _flag(repo, PRESSED)


def _flag(repo, name: str) -> dict | None:
    getter = getattr(repo, "get_flag", None)
    raw = getter(name, "") if callable(getter) else ""
    try:
        found = json.loads(raw) if raw else None
    except ValueError:
        return None
    return found if isinstance(found, dict) else None


def chosen(repo, root: Path, names, *, own: bool) -> list[Path]:
    from graph_scale_dynamics.operations import imports
    folder = Path(root) / imports.FOLDER
    dexes = {str(entry["name"]): entry for entry in imports.listing(folder)["bundles"]
             if entry.get("in_folder") and entry.get("readable") and entry.get("part") == D.DEX}
    picked: list[Path] = []
    if own:
        newest = str(D.written(repo).get("path") or "")
        if not newest or not Path(newest).exists():
            raise ValueError("this folder has written no dex yet: write the dex first, or tick two dexes or more")
        picked.append(Path(newest))
    for name in names or []:
        name = str(name or "")
        if name not in dexes:
            raise ValueError(f"no dex named {name!r} in the import folder: only a dex listed there is pressed")
        if folder / name not in picked:
            picked.append(folder / name)
    if len(picked) < 2:
        raise ValueError("tick two dexes or more to merge: this folder's newest dex and a dex of the import folder")
    return picked


def label_of(paths: list[Path]) -> str:
    studies = []
    for path in paths:
        found = D.STAMP.search(D.name_of(path))
        name = D.name_of(path)
        study = name[len(D.PREFIX):found.start()] if found and name.startswith(D.PREFIX) else name
        studies.append(re.sub(r"[^A-Za-z0-9]+", "_", study).strip("_") or "x")
    return "_".join(sorted(set(studies))) + f"_{MERGED}"


def claim(repo, paths: list[Path], by: dict | None = None) -> dict:
    from graph_scale_dynamics.operations import dex_writer
    found = {"contract": CONTRACT, "started": time.time(), "utc": utc_now(), "parts": [D.name_of(p) for p in paths],
             **(by or dex_writer.mark())}
    repo.set_flag(PRESSING, json.dumps(found, sort_keys=True))
    return found


def press_folder(repo, root: Path, paths: list[Path], *, build=None) -> dict:
    try:
        made = press(paths, out=Path(root) / D.FOLDER, label=label_of(paths),
                     made_by={"build": build, "folder": "the Dex page"})
        said = dict(made["said"], by="the Dex page")
        repo.set_flag(PRESSED, json.dumps(said, sort_keys=True))
        return said
    except Exception as exc:  # noqa: BLE001
        failed = {"contract": CONTRACT, "utc": utc_now(), "at": time.time(), "parts": [D.name_of(p) for p in paths],
                  "failed": f"{type(exc).__name__}: {exc}"[:400]}
        repo.set_flag(PRESSED, json.dumps(failed, sort_keys=True))
        return failed
    finally:
        repo.set_flag(PRESSING, "")


__all__ = ["CONTRACT", "MERGED", "PRESSED", "PRESSING", "RULE", "STALE_SECONDS", "chosen", "claim", "label_of",
           "matching", "matching_words", "press", "press_folder", "pressed", "pressing"]
