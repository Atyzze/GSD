from __future__ import annotations

import gzip
import hashlib
import io
import json

CONTRACT = "gsd-dex-3"
MANIFEST = "manifest.json"
LAWS, ZONES = "laws.ndjson.gz", "zones.ndjson.gz"
READINGS, READING_ROWS = "readings.ndjson.gz", "reading_rows.ndjson.gz"
CHAIN_RUNS, EXECUTIONS = "chain_runs.ndjson.gz", "executions.ndjson.gz"
TABLE = "calibration/probe_calibration.json.gz"
TABLES = (LAWS, ZONES, READINGS, READING_ROWS, CHAIN_RUNS, EXECUTIONS)
BY_COLUMN = (READINGS, READING_ROWS, CHAIN_RUNS)
MEMBERS = (MANIFEST, *TABLES, TABLE)
WHERE = ("campaign_id", "folder", "here", "hosts", "science", "source", "study", "via", "zone")
ROW = "row"
NOT_SCIENCE = ("computed_utc", "host", "elapsed_seconds", "peak_rss_bytes", "mean_rss_bytes", "memory_timeline",
               "paused_seconds")


def is_manifest(raw: bytes | None) -> bool:
    try:
        return bool(raw) and json.loads(raw).get("contract") == CONTRACT
    except (ValueError, AttributeError):
        return False


def is_folder(path) -> bool:
    from pathlib import Path
    found = Path(path) / MANIFEST
    if not found.is_file():
        return False
    try:
        return json.loads(found.read_text(encoding="utf-8")).get("contract") == CONTRACT
    except (OSError, ValueError, AttributeError):
        return False


def line(row: dict) -> bytes:
    return json.dumps(row, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8") + b"\n"


def gzipped(raw: bytes) -> bytes:
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb", compresslevel=9, mtime=0) as out:
        out.write(raw)
    return buffer.getvalue()


def packed(rows, *, by_column: bool = False) -> tuple[bytes, dict]:
    rows = list(rows)
    columns = sorted({key for row in rows for key in row})
    if by_column:
        lines = []
        for column in columns:
            absent = [place for place, row in enumerate(rows) if column not in row]
            lines.append(line({"column": column, "absent": absent,
                               "values": [row[column] for row in rows if column in row]}))
        raw = b"".join(lines)
    else:
        raw = b"".join(line(row) for row in rows)
    return gzipped(raw), {"rows": len(rows), "columns": columns, "layout": "columns" if by_column else "rows",
                          "sha256": hashlib.sha256(raw).hexdigest()}


def rows_of(raw: bytes | None, *, count: int | None = None, by_column: bool = False) -> list[dict]:
    if not raw:
        return []
    lines = [json.loads(text) for text in gzip.decompress(raw).decode("utf-8").splitlines() if text.strip()]
    if not by_column:
        return lines
    rows: list[dict] = [{} for _ in range(int(count or 0))]
    for entry in lines:
        absent = set(entry["absent"])
        values = iter(entry["values"])
        for place, row in enumerate(rows):
            if place not in absent:
                row[entry["column"]] = next(values)
    return rows


def root_hash(tables: dict[str, dict]) -> str:
    joined = "".join(f"{name}:{tables[name]['sha256']}\n" for name in sorted(tables))
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


def science_cells_sha256(raw: bytes | None) -> str | None:
    if raw is None:
        return None
    table = json.loads(raw)
    kept = {"analysis_version": table.get("analysis_version"), "estimator_fingerprint": table.get("estimator_fingerprint"),
            "cells": {key: {field: value for field, value in cell.items() if field not in NOT_SCIENCE}
                      for key, cell in sorted((table.get("cells") or {}).items())}}
    return hashlib.sha256(json.dumps(kept, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def split_readings(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    distinct, where, index = [], [], {}
    for row in rows:
        reading = {key: value for key, value in row.items() if key not in WHERE}
        key = line(reading)
        if key not in index:
            index[key] = len(distinct)
            distinct.append(reading)
        where.append({ROW: index[key], **{field: row[field] for field in WHERE if field in row}})
    return distinct, where


def joined_readings(distinct: list[dict], where: list[dict]) -> list[dict]:
    return [{**distinct[int(entry[ROW])], **{key: value for key, value in entry.items() if key != ROW}}
            for entry in where]


def split_document(document: dict) -> tuple[dict, list[dict], list[dict]]:
    zones, laws = [], []
    for place, zone in enumerate(document.get("zones") or []):
        held = zone.get("laws") or {}
        zones.append({**{key: value for key, value in zone.items() if key != "laws"}, "place": place,
                      "law_order": list(held)})
        laws.extend({"zone_place": place, "law": str(law), "entry": entry} for law, entry in held.items())
    rest = {key: value for key, value in document.items() if key != "zones"}
    return rest, zones, laws


def joined_document(rest: dict, zones: list[dict], laws: list[dict]) -> dict:
    entries: dict[int, dict[str, dict]] = {}
    for row in laws:
        entries.setdefault(int(row["zone_place"]), {})[str(row["law"])] = row["entry"]
    rebuilt = []
    for zone in sorted(zones, key=lambda z: int(z["place"])):
        held = entries.get(int(zone["place"]), {})
        rebuilt.append({**{key: value for key, value in zone.items() if key not in ("place", "law_order")},
                        "laws": {law: held[law] for law in zone.get("law_order") or []}})
    return {**rest, "zones": rebuilt}


def pack(found: dict[str, bytes], table: bytes | None, *, name_of_table: str | None = None) -> dict[str, bytes]:
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.reporting import science_contract
    document = json.loads(found[D.NAME])
    rest, zones, laws = split_document(document)
    distinct, where = split_readings(list(D._rows(found.get(D.READINGS))))
    out, tables = {}, {}
    for member, rows in ((LAWS, laws), (ZONES, zones), (READINGS, distinct), (READING_ROWS, where),
                         (CHAIN_RUNS, list(D._rows(found.get(D.CHAINS)))),
                         (EXECUTIONS, list(D._rows(found.get(D.EXECUTIONS))))):
        out[member], tables[member] = packed(rows, by_column=member in BY_COLUMN)
    science = dict(rest.get("science") or {})
    calibration = None
    if table is not None:
        out[TABLE] = gzip.compress(table, 9, mtime=0)
        calibration = {"member": TABLE, "from": name_of_table, "bytes": len(table),
                       "sha256": hashlib.sha256(table).hexdigest(),
                       "cells_sha256": science_contract.cells_sha256(table),
                       "science_cells_sha256": science_cells_sha256(table),
                       "matches_the_science": science_contract.cells_sha256(table) == science.get(
                           "calibration_cells_sha256")}
    manifest = {"contract": CONTRACT, "document_contract": document.get("contract"),
                "made_utc": document.get("made_utc"), "made_by": document.get("made_by"), "science": science,
                "calibration": calibration, "tables": tables, "root_sha256": root_hash(tables),
                "readme": found.get(D.README) and json.loads(found[D.README]), "document": rest}
    out[MANIFEST] = json.dumps(manifest, sort_keys=True, indent=1, default=str).encode("utf-8")
    return out


def checked(files3: dict[str, bytes]) -> dict:
    manifest = json.loads(files3[MANIFEST])
    if manifest.get("contract") != CONTRACT:
        raise ValueError(f"not a dex of contract {CONTRACT}: {manifest.get('contract')}")
    for member, entry in (manifest.get("tables") or {}).items():
        raw = gzip.decompress(files3.get(member) or gzipped(b""))
        if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
            raise ValueError(f"the dex's {member} is not the table its manifest names (sha256 differs)")
    if root_hash(manifest.get("tables") or {}) != manifest.get("root_sha256"):
        raise ValueError("the dex's manifest does not hash to its own root")
    return manifest


def table_of(files3: dict[str, bytes]) -> bytes | None:
    manifest = json.loads(files3[MANIFEST])
    entry = manifest.get("calibration") or {}
    raw = files3.get(TABLE)
    if not entry or raw is None:
        return None
    table = gzip.decompress(raw)
    if hashlib.sha256(table).hexdigest() != entry.get("sha256"):
        raise ValueError("the dex's calibration table is not the one its manifest names (sha256 differs)")
    return table


def table_rows(files3: dict[str, bytes], manifest: dict, member: str) -> list[dict]:
    entry = (manifest.get("tables") or {}).get(member) or {}
    return rows_of(files3.get(member), count=entry.get("rows"), by_column=entry.get("layout") == "columns")


def unpack(files3: dict[str, bytes], wanted=None) -> dict[str, bytes]:
    from graph_scale_dynamics.operations import dex as D
    manifest = checked(files3)
    wanted = set(wanted) if wanted is not None else {D.NAME, D.CHAINS, D.READINGS, D.EXECUTIONS, D.README}
    out = {}
    if D.NAME in wanted:
        document = joined_document(manifest["document"], table_rows(files3, manifest, ZONES),
                                   table_rows(files3, manifest, LAWS))
        out[D.NAME] = json.dumps(document, sort_keys=True, indent=1, default=str).encode("utf-8")
    if D.CHAINS in wanted:
        out[D.CHAINS] = D._gz(table_rows(files3, manifest, CHAIN_RUNS))
    if D.READINGS in wanted:
        out[D.READINGS] = D._gz(joined_readings(table_rows(files3, manifest, READINGS),
                                                table_rows(files3, manifest, READING_ROWS)))
    executions = table_rows(files3, manifest, EXECUTIONS) if D.EXECUTIONS in wanted else []
    if executions:
        out[D.EXECUTIONS] = D._gz(executions)
    if D.README in wanted and manifest.get("readme") is not None:
        out[D.README] = json.dumps(manifest["readme"], indent=1, sort_keys=True).encode("utf-8")
    return out


def readme() -> dict:
    return {"contract": CONTRACT, "files": {
        MANIFEST: ("the contract, who made the dex and when, the science every reading was made under, the "
                   "calibration table it carries (its sha256, its cells hash as the science names it, and a second "
                   "hash over the cells' science fields alone), each table's rows, columns and sha256 of its "
                   "uncompressed rows, one root hash over them, and `document`: the register's own fields beside its "
                   "zones (`docs/agent/OVERHAUL.md`)"),
        ZONES: "one row a zone, in the register's order, without its laws; `law_order` names them",
        LAWS: "one row a law in a zone: `zone_place`, `law` and its entry as the register holds it",
        READINGS: "one row a distinct reading: a law at a size on its seeds, what the probes read",
        READING_ROWS: ("one row for every reading the register lists, in its order: `row`, the distinct reading it is, "
                       "and where it was made (source, campaign, folder, host, zone)"),
        CHAIN_RUNS: "one row a chain run from every source: what a run again on the same science reproduces to the bit",
        EXECUTIONS: "one row per way a run was made, by its key",
        TABLE: ("the calibration table every reading here was made on, gzipped byte for byte: a folder without a "
                "table of its own installs it (calibration/suite.py)")},
        "reading": "data only; operations/dex.py reads it as it reads a dex of contract gsd-dex-2"}
