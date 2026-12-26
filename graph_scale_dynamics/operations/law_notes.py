from __future__ import annotations

import json
from functools import lru_cache

CONTRACT = "gsd-law-notes-1"
KEY, LINES = "notes", "lines"
NAMES = ("dex_195_notes.json",)
COMPACTED = "compacted"
LEFT_OFF_PAGES = ("never at rest",)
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
    out: dict[tuple, dict] = {}
    for note in [*(committed_notes().get(str(law)) or []), *((entry or {}).get(KEY) or [])]:
        if isinstance(note, dict):
            out.setdefault((note.get("kind"), note.get("by")), dict(note))
    return list(out.values())


def on_its_page(law: str) -> list[dict]:
    return [note for note in of_entry(law, None) if note.get("kind") not in LEFT_OFF_PAGES]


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


def words(dex: dict) -> list[str]:
    noted, lines = sum(1 for entry in dex.get("laws") or [] if entry.get(KEY)), len(dex.get(LINES) or {})
    return [*([f"{noted:,} law{' has a note' if noted == 1 else 's have notes'} of what is odd about {'it' if noted == 1 else 'them'}, and "
               f"{'is' if noted == 1 else 'are'} kept whole"] if noted else []),
            *([f"{lines:,} law{' is' if lines == 1 else 's are'} kept as one line: {'its' if lines == 1 else 'their'} make-up and class, enough to run "
               f"{'it' if lines == 1 else 'them'} again"] if lines else [])]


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


__all__ = ["CONTRACT", "KEY", "LINES", "SAID", "committed_notes", "of_document", "of_entry", "on_its_page", "put", "words"]
