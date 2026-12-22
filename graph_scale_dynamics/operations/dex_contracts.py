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


def is_rooted(contract: str | None) -> bool:
    return contract in (ROOTED, ROOTED_UNTIL_1020)


def written_as(choice: str) -> str:
    if choice not in WRITTEN:
        raise ValueError(f"a dex is written in contract {', '.join(sorted(WRITTEN))}, not {choice!r}")
    return WRITTEN[choice]


def each_start(manifest: dict | None, starts_table: str) -> bool:
    return (manifest or {}).get("contract") == EACH_START and starts_table in ((manifest or {}).get("tables") or {})


__all__ = ["COLUMNS", "DOCUMENTS", "EACH_START", "FOLDERS", "LAWS_FIRST", "ROOTED", "ROOTED_UNTIL_1020", "WRITTEN",
           "ZONED", "each_start", "is_rooted", "written_as"]
