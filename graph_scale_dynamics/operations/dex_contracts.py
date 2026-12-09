from __future__ import annotations

LAWS_FIRST = "gsd-dex-1"
ZONED = "gsd-dex-2"
COLUMNS = "gsd-dex-3"
ROOTED = "gsd-dex-3-rooted"
ROOTED_UNTIL_1020 = "gsd-dex-4"
EACH_START = "gsd-dex-4"
DOCUMENTS = (LAWS_FIRST, ZONED)
FOLDERS = (COLUMNS, ROOTED, ROOTED_UNTIL_1020)
WRITTEN = {"1": LAWS_FIRST, "2": ZONED, "3": COLUMNS, "3r": ROOTED, "4": EACH_START}
WORDS = {
    LAWS_FIRST: "one JSON document, its laws first, each a zone of its own until grouped (`operations/dex.py`)",
    ZONED: "one JSON document of laws, zones and chain runs (`operations/dex.py`, `document`)",
    COLUMNS: "a folder of tables, rows and columns, its root the hash of its tables (`operations/dex3.py`)",
    ROOTED: "contract 3 whose root is the hash of its whole manifest (`operations/dex3.py`, `manifest_hash`); written "
            "as gsd-dex-4 before 1020, a name read so still where its manifest names no table of the starts",
}
EACH_START_WORDS = ("the rooted 3 with a table of each start at each size, its own verdict over its seeds "
                    "(`operations/dex3.py`, `STARTS`; 1021)")


def is_rooted(contract: str | None) -> bool:
    return contract in (ROOTED, ROOTED_UNTIL_1020)


def written_as(choice: str) -> str:
    if choice not in WRITTEN:
        raise ValueError(f"a dex is written in contract {', '.join(sorted(WRITTEN))}, not {choice!r}")
    return WRITTEN[choice]


def each_start(manifest: dict | None, starts_table: str) -> bool:
    return (manifest or {}).get("contract") == EACH_START and starts_table in ((manifest or {}).get("tables") or {})


def every() -> dict[str, str]:
    return {**{name: WORDS[name] for name in (LAWS_FIRST, ZONED, COLUMNS, ROOTED)}, EACH_START: EACH_START_WORDS}


__all__ = ["COLUMNS", "DOCUMENTS", "EACH_START", "EACH_START_WORDS", "FOLDERS", "LAWS_FIRST", "ROOTED",
           "ROOTED_UNTIL_1020", "WORDS", "WRITTEN", "ZONED", "each_start", "every", "is_rooted", "written_as"]
