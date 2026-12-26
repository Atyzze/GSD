from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics import PROJECT_ROOT

CONTRACT = "gsd-hand-fed-1"
WORDS = "hand fed"
ENDING = ".json"
KNOWN_ANSWERS = Path(PROJECT_ROOT) / "graph_scale_dynamics" / "resources" / "hand_fed" / "known_answers.json"
SAID = ("a law hand fed: a list of laws, or a dex, put in the study's import folder, read in by the dex's own door "
        "and run here as any law of a dex is, checked against its own readings once it has some")
SHAPE = ('a hand-fed file is a list of laws: [spec, ...], or {"laws": [spec or {"spec": spec}, ...]}, or a dex '
         "(its dex.json); one law's spec, and the file a law's page saves, are lists of one")


def is_file(path: Path) -> bool:
    path = Path(path)
    return path.is_file() and path.name.endswith(ENDING) and not path.name.startswith(".")


def one_law(found) -> dict | None:
    if not isinstance(found, dict) or "laws" in found:
        return None
    places = (found, found.get("spec"), found.get("candidate"), (found.get("candidate") or {}).get("spec") if isinstance(found.get("candidate"), dict) else None)
    return next((place for place in places if isinstance(place, dict) and isinstance(place.get("terms"), list) and isinstance(place.get("dynamics"), dict)), None)


def specs_of(found) -> list[dict]:
    one = one_law(found)
    rows = [one] if one is not None else found.get("laws") if isinstance(found, dict) else found
    if not isinstance(rows, list) or not rows:
        raise ValueError(SHAPE)
    specs = []
    for row in rows:
        spec = row.get("spec") if isinstance(row, dict) and isinstance(row.get("spec"), dict) else row
        if not isinstance(spec, dict) or not isinstance(spec.get("terms"), list):
            raise ValueError(f"{SHAPE}; one of its laws is not a law's spec")
        specs.append(spec)
    return specs


def law_of(spec: dict) -> dict:
    from graph_scale_dynamics.dsl import dsl
    spec = {"dsl_version": dsl.DSL_VERSION, **spec}
    problems = dsl.validate(spec, complexity_budget=max(1, dsl.complexity(spec)))
    if problems:
        raise ValueError(f"a hand-fed law is not a valid law: {'; '.join(problems)}")
    normalized = dsl.normalize(spec)
    return {"law": dsl.fingerprint(normalized), "spec": normalized, "codes": [], "seen": [], "verified": []}


def document(raw: bytes, *, made_utc: str | None = None) -> bytes:
    from graph_scale_dynamics.operations import dex
    try:
        found = json.loads(raw)
    except ValueError as exc:
        raise ValueError(f"{SHAPE}; this one is not JSON ({exc})") from exc
    if isinstance(found, dict) and found.get("contract") in dex.CONTRACTS:
        return raw
    laws, seen = [], set()
    for spec in specs_of(found):
        entry = law_of(spec)
        if entry["law"] not in seen:
            seen.add(entry["law"])
            laws.append(entry)
    return json.dumps({"contract": dex.LAWS_FIRST, "made_utc": made_utc,
                       "made_by": {"hand_fed": True, "contract": CONTRACT, "said": SAID},
                       "laws": laws, "regions": [], "lucky": []}, sort_keys=True).encode("utf-8")


def files(path: Path, wanted) -> dict[str, bytes]:
    from datetime import datetime, timezone
    from graph_scale_dynamics.operations import dex
    if dex.NAME not in set(wanted):
        return {}
    path = Path(path)
    made = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {dex.NAME: document(path.read_bytes(), made_utc=made)}


def is_hand_fed(document: dict | None) -> bool:
    return bool(((document or {}).get("made_by") or {}).get("hand_fed"))


def known_answers() -> list[dict]:
    from graph_scale_dynamics.operations import standing_controls
    criterion = standing_controls.load_criterion()
    return [{"label": law["label"], "role": law["role"], "what": law["what"], "spec": law["spec"]}
            for law in (criterion or {}).get("laws") or []]


GIVEN = "hand_fed_given"


def file_of(rows: list[dict], said: str) -> dict:
    return {"contract": CONTRACT, "said": said, "laws": rows}


def given_by_the_design(repo, folder: Path, state: dict | None) -> list[str]:
    import shutil
    asked = [str(name) for name in ((state or {}).get("plan") or {}).get("search", {}).get("hand_fed") or []]
    before = json.loads(repo.get_flag(GIVEN, "") or "[]") if asked else []
    put = []
    for name in asked:
        source, target = KNOWN_ANSWERS.parent / name, Path(folder) / name
        if name in before or Path(name).name != name or not source.is_file():
            continue
        if not target.exists():
            held = target.with_name(f".{name}.partial")
            shutil.copyfile(source, held)
            held.replace(target)
        put.append(name)
    if put:
        repo.set_flag(GIVEN, json.dumps(sorted({*before, *put})))
    return put


__all__ = ["GIVEN", "given_by_the_design", "CONTRACT", "ENDING", "KNOWN_ANSWERS", "SAID", "SHAPE", "WORDS", "document", "file_of", "files", "is_file", "one_law",
           "is_hand_fed", "known_answers", "law_of", "specs_of"]
