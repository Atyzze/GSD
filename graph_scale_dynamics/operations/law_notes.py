from __future__ import annotations

import json
from functools import lru_cache

CONTRACT = "gsd-law-notes-1"
KEY, LINES = "notes", "lines"
NAMES = ("dex_195_notes.json",)
COMPACTED = "compacted"
SAID = ("a note says what was seen of a law that no class says: what is odd about it, and whether that was explained. A law with a note is kept "
        "whole in the dex, wherever it is; a law kept as one line has its make-up and its class and nothing else, enough to run it again")


@lru_cache(maxsize=1)
def committed_notes() -> dict[str, list[dict]]:
    from graph_scale_dynamics.resources import committed
    out: dict[str, list[dict]] = {}
    for name in NAMES:
        found = json.loads(committed.path(name).read_text(encoding="utf-8"))
        for law, notes in found["laws"].items():
            out.setdefault(str(law), []).extend(dict(note, by=found["by"]) for note in notes)
    return out


def of_entry(law: str, entry: dict | None) -> list[dict]:
    out = [dict(note) for note in committed_notes().get(str(law)) or []]
    seen = {(note.get("kind"), note.get("by")) for note in out}
    return out + [dict(note) for note in (entry or {}).get(KEY) or [] if isinstance(note, dict) and (note.get("kind"), note.get("by")) not in seen]


def put(dex: dict, parts: list[dict]) -> dict:
    for entry in dex.get("laws") or []:
        carried = [note for part in parts for note in ((part.get("laws") or {}).get(str(entry["law"])) or {}).get(KEY) or []]
        notes = of_entry(str(entry["law"]), {KEY: [*(entry.get(KEY) or []), *carried]})
        if notes:
            entry[KEY] = notes
    whole = {str(entry["law"]) for entry in dex.get("laws") or []}
    lines = {law: line for part in parts for law, line in (part.get(LINES) or {}).items() if law not in whole}
    if lines:
        dex[LINES] = dict(sorted(lines.items()))
    return dex


def of_document(document: dict) -> tuple[dict[str, list[dict]], dict[str, dict]]:
    lines = {str(law): dict(line) for law, line in (document.get(LINES) or {}).items() if isinstance(line, dict) and line.get("spec")}
    held = document.get(COMPACTED) if isinstance(document.get(COMPACTED), dict) else {}
    by = str(held.get("contract") or "")
    for law, line in (held.get("index") or {}).items():
        if isinstance(line, dict) and line.get("spec"):
            lines.setdefault(str(law), {"spec": line["spec"], "class": line.get("class"), "by": by})
    notes = {str(law): [{"kind": str(kind), "seen": str(seen), "by": by} for kind, seen in found.items()]
             for law, found in (held.get("outliers") or {}).items() if isinstance(found, dict)}
    return notes, lines


__all__ = ["CONTRACT", "KEY", "LINES", "SAID", "committed_notes", "of_document", "of_entry", "put"]
