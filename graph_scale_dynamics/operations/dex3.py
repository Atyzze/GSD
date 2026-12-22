from __future__ import annotations

import gzip
import hashlib
import io
import json

from graph_scale_dynamics.operations import dex_contracts as DC
from graph_scale_dynamics.operations import dex_leaves

CONTRACT = DC.COLUMNS
INFLATED_FLOOR, INFLATED_TIMES = 64 * 2**20, 200
ROOTED = DC.ROOTED
CONTRACTS = DC.FOLDERS
EACH_START = DC.EACH_START
SMALL = DC.SMALL
WRITTEN = (CONTRACT, ROOTED, EACH_START, SMALL)
MANIFEST = "manifest.json"
LAWS, ZONES = "laws.ndjson.gz", "zones.ndjson.gz"
READINGS, READING_ROWS = "readings.ndjson.gz", "reading_rows.ndjson.gz"
CHAIN_RUNS, EXECUTIONS = "chain_runs.ndjson.gz", "executions.ndjson.gz"
TABLE = "calibration/probe_calibration.json.gz"
TABLES = (LAWS, ZONES, READINGS, READING_ROWS, CHAIN_RUNS, EXECUTIONS)
STARTS = "starts.ndjson.gz"
BY_COLUMN = (READINGS, READING_ROWS, CHAIN_RUNS)
MEMBERS = (MANIFEST, *TABLES, STARTS, TABLE)
WHERE = ("campaign_id", "folder", "here", "hosts", "science", "source", "study", "via", "zone")
ROW = "row"
NOT_SCIENCE = ("computed_utc", "host", "elapsed_seconds", "peak_rss_bytes", "mean_rss_bytes", "memory_timeline",
               "paused_seconds")


def is_manifest(raw: bytes | None) -> bool:
    try:
        return bool(raw) and json.loads(raw).get("contract") in CONTRACTS
    except (ValueError, AttributeError):
        return False


def is_folder(path) -> bool:
    from pathlib import Path
    found = Path(path) / MANIFEST
    if not found.is_file():
        return False
    try:
        return json.loads(found.read_text(encoding="utf-8")).get("contract") in CONTRACTS
    except (OSError, ValueError, AttributeError):
        return False


def line(row: dict) -> bytes:
    return json.dumps(row, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8") + b"\n"


def inflated(raw: bytes) -> bytes:
    import zlib
    ceiling = max(INFLATED_FLOOR, INFLATED_TIMES * len(raw))
    out, rest = bytearray(), bytes(raw)
    while rest:
        unpack = zlib.decompressobj(wbits=31)
        out += unpack.decompress(rest, max(1, ceiling + 1 - len(out)))
        if len(out) > ceiling or unpack.unconsumed_tail:
            raise ValueError(f"a table of the dex inflates past {ceiling:,} bytes, {INFLATED_TIMES} times its {len(raw):,}: not read")
        out += unpack.flush()
        rest = unpack.unused_data
    return bytes(out)


def gzipped(raw: bytes) -> bytes:
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb", compresslevel=9, mtime=0) as out:
        out.write(raw)
    return buffer.getvalue()


def layout_of(contract: str | None, member: str) -> str:
    return dex_leaves.LAYOUT if contract == SMALL else "columns" if member in BY_COLUMN else "rows"


def packed(rows, *, by_column: bool = False, leaves: bool = False) -> tuple[bytes, dict]:
    rows = list(rows)
    if leaves:
        raw, columns = dex_leaves.encoded(rows)
        return gzipped(raw), {"rows": len(rows), "columns": columns, "layout": dex_leaves.LAYOUT, "sha256": hashlib.sha256(raw).hexdigest()}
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


def _count(value):
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError("invalid dex row count or index")
    return value


def _decoded(raw: bytes, entry: dict) -> list[dict]:
    count = _count(entry.get("rows"))
    columns = entry.get("columns")
    if not isinstance(columns, list) or not all(isinstance(c, str) for c in columns) or columns != sorted(set(columns)):
        raise ValueError("invalid dex column names")
    if entry.get("layout") == dex_leaves.LAYOUT:
        return dex_leaves.decoded(raw, rows=count, columns=columns)
    rows = [json.loads(text) for text in raw.decode("utf-8").splitlines() if text.strip()]
    if not all(isinstance(row, dict) for row in rows):
        raise ValueError("invalid dex table record")
    if entry["layout"] == "rows":
        if count != len(rows) or columns != sorted({key for row in rows for key in row}):
            raise ValueError("dex row count or columns differ from the manifest")
    elif entry["layout"] == "columns":
        if [row.get("column") for row in rows] != columns or (count and not columns):
            raise ValueError("dex column layout differs from the manifest")
        for row in rows:
            absent, values = row.get("absent"), row.get("values")
            if not isinstance(absent, list) or not isinstance(values, list):
                raise ValueError("invalid dex column record")
            if any(_count(i) >= count for i in absent) or len(set(absent)) != len(absent):
                raise ValueError("invalid dex absent index")
            if not values or len(absent) + len(values) != count:
                raise ValueError("dex column count differs from the manifest")
    else:
        raise ValueError("invalid dex table layout")
    return rows


def rows_of(raw: bytes | None, *, count: int | None = None, by_column: bool = False,
            columns: list[str] | None = None, leaves: bool = False) -> list[dict]:
    if not raw:
        raise ValueError("missing dex table")
    decoded = inflated(raw)
    if leaves:
        return _decoded(decoded, {"rows": count, "columns": columns, "layout": dex_leaves.LAYOUT})
    if columns is None:
        parsed = [json.loads(text) for text in decoded.decode("utf-8").splitlines() if text.strip()]
        columns = sorted(row['column'] for row in parsed) if by_column else sorted({k for row in parsed for k in row})
        if count is None and not by_column:
            count = len(parsed)
    entry = {"rows": count, "columns": columns, "layout": "columns" if by_column else "rows"}
    return _rows_of_table(_decoded(decoded, entry), entry)


def _rows_of_table(lines: list[dict], entry: dict) -> list[dict]:
    if entry["layout"] != "columns":
        return lines
    rows: list[dict] = [{} for _ in range(entry["rows"])]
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


def manifest_hash(manifest: dict) -> str:
    kept = {key: value for key, value in manifest.items() if key != "root_sha256"}
    return hashlib.sha256(line(kept)).hexdigest()


def checked_manifest(manifest: dict) -> dict:
    contract = manifest.get("contract")
    if contract not in CONTRACTS:
        raise ValueError(f"not a supported dex contract: {contract}")
    tables = manifest.get("tables")
    wanted = set(TABLES) | ({STARTS} if DC.each_start(manifest, STARTS) else set())
    if not isinstance(tables, dict) or set(tables) != wanted:
        raise ValueError("dex manifest must name every required table")
    for member, entry in tables.items():
        if not isinstance(entry, dict) or entry.get("layout") != layout_of(contract, member):
            raise ValueError(f"invalid dex table layout: {member}")
        if not isinstance(entry.get("sha256"), str):
            raise ValueError(f"invalid dex table hash: {member}")
        _count(entry.get("rows"))
    expected = manifest_hash(manifest) if DC.is_rooted(contract) else root_hash(tables)
    if expected != manifest.get("root_sha256"):
        raise ValueError("the dex's manifest does not hash to its own root")
    return manifest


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
    out = []
    for entry in where:
        index = _count(entry.get(ROW))
        if index >= len(distinct) or set(entry) - {ROW, *WHERE}:
            raise ValueError("invalid dex reading reference")
        out.append({**distinct[index], **{key: value for key, value in entry.items() if key != ROW}})
    return out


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
    places = [_count(zone.get("place")) for zone in zones]
    if sorted(places) != list(range(len(zones))):
        raise ValueError("invalid dex zone order")
    for row in laws:
        place = _count(row.get("zone_place"))
        if place >= len(zones) or not isinstance(row.get("law"), str) or "entry" not in row:
            raise ValueError("invalid dex law reference")
        held = entries.setdefault(place, {})
        if row["law"] in held:
            raise ValueError("duplicate dex law reference")
        held[row["law"]] = row["entry"]
    rebuilt = []
    for zone in sorted(zones, key=lambda z: z["place"]):
        held = entries.get(zone["place"], {})
        order = zone.get("law_order") or []
        if not isinstance(order, list) or len(order) != len(held) or set(order) != set(held):
            raise ValueError("dex law order differs from its rows")
        rebuilt.append({**{key: value for key, value in zone.items() if key not in ("place", "law_order")},
                        "laws": {law: held[law] for law in order}})
    return {**rest, "zones": rebuilt}


def pack(found: dict[str, bytes], table: bytes | None, *, name_of_table: str | None = None, contract: str = CONTRACT) -> dict[str, bytes]:
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.reporting import science_contract
    document = json.loads(found[D.NAME])
    rest, zones, laws = split_document(document)
    distinct, where = split_readings(list(D._rows(found.get(D.READINGS))))
    out, tables = {}, {}
    for member, rows in ((LAWS, laws), (ZONES, zones), (READINGS, distinct), (READING_ROWS, where),
                         (CHAIN_RUNS, list(D._rows(found.get(D.CHAINS)))),
                         (EXECUTIONS, list(D._rows(found.get(D.EXECUTIONS))))):
        out[member], tables[member] = packed(rows, by_column=member in BY_COLUMN, leaves=contract == SMALL)
    if contract in (EACH_START, SMALL):
        out[STARTS], tables[STARTS] = packed(starts_rows(D._rows(found.get(D.CHAINS))), leaves=contract == SMALL)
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
    if contract not in WRITTEN:
        raise ValueError(f"not a supported dex contract: {contract}")
    manifest = {"contract": contract, "document_contract": document.get("contract"),
                "made_utc": document.get("made_utc"), "made_by": document.get("made_by"), "science": science,
                "calibration": calibration, "tables": tables, "root_sha256": root_hash(tables),
                "readme": found.get(D.README) and json.loads(found[D.README]), "document": rest}
    if DC.is_rooted(contract):
        manifest["root_sha256"] = manifest_hash(manifest)
    out[MANIFEST] = json.dumps(manifest, sort_keys=True, indent=1, default=str).encode("utf-8")
    return out


def own_verdict(row: dict) -> str | None:
    return row.get("refused_alone") if "refused_alone" in row else row.get("refused")


def starts_rows(chain_rows) -> list[dict]:
    held: dict[tuple, dict] = {}
    for row in chain_rows or []:
        if not row.get("ran") or row.get("n") is None or row.get("chain") is None:
            continue
        key = (str(row.get("law")), int(row["n"]), str(row["chain"]))
        found = held.setdefault(key, {"seeds": set(), "certified": set(), "refused": {}})
        seed = (row.get("campaign_id"), row.get("seed"), row.get("replicate"))
        found["seeds"].add(seed)
        own = own_verdict(row)
        if own:
            found["refused"][str(own)] = found["refused"].get(str(own), 0) + 1
        elif row.get("certified") is not None:
            found["certified"].add(seed)
    out = []
    for (law, n, start), found in sorted(held.items()):
        refused = found["refused"]
        out.append({"law": law, "n": n, "start": start, "seeds": len(found["seeds"]),
                    "certified": len(found["certified"]),
                    "refused": max(sorted(refused), key=lambda code: refused[code]) if refused else None,
                    "ends": dict(sorted(refused.items()))})
    return out


def checked(files3: dict[str, bytes], held: dict[str, list[dict]] | None = None) -> dict:
    manifest = checked_manifest(json.loads(files3[MANIFEST]))
    for member, entry in manifest["tables"].items():
        if member not in files3:
            raise ValueError(f"missing dex table: {member}")
        raw = inflated(files3[member])
        if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
            raise ValueError(f"the dex's {member} is not the table its manifest names (sha256 differs)")
        rows = _rows_of_table(_decoded(raw, entry), entry)
        if held is not None:
            held[member] = rows
    table_of(files3)
    return manifest


def table_of(files3: dict[str, bytes]) -> bytes | None:
    manifest = checked_manifest(json.loads(files3[MANIFEST]))
    entry = manifest.get("calibration") or {}
    raw = files3.get(TABLE)
    if not entry and raw is None:
        return None
    if not entry or raw is None or entry.get("member") != TABLE:
        raise ValueError("dex calibration member does not match manifest")
    table = inflated(raw)
    if len(table) != entry.get("bytes") or hashlib.sha256(table).hexdigest() != entry.get("sha256"):
        raise ValueError("the dex's calibration table is not the one its manifest names (sha256 differs)")
    return table


def table_rows(files3: dict[str, bytes], manifest: dict, member: str) -> list[dict]:
    entry = (manifest.get("tables") or {}).get(member) or {}
    return rows_of(files3.get(member), count=entry.get("rows"), by_column=entry.get("layout") == "columns", columns=entry.get("columns"),
                   leaves=entry.get("layout") == dex_leaves.LAYOUT)


def readings_of(files3: dict[str, bytes]) -> tuple[dict, list[dict]]:
    manifest = checked_manifest(json.loads(files3[MANIFEST]))
    for member in (ZONES, LAWS, READINGS, READING_ROWS):
        if member not in files3 or hashlib.sha256(inflated(files3[member])).hexdigest() != manifest["tables"][member]["sha256"]:
            raise ValueError(f"the dex's {member} is not the table its manifest names")
    return (joined_document(manifest["document"], table_rows(files3, manifest, ZONES), table_rows(files3, manifest, LAWS)),
            joined_readings(table_rows(files3, manifest, READINGS), table_rows(files3, manifest, READING_ROWS)))


def unpack(files3: dict[str, bytes], wanted=None, *, parsed: bool = False) -> dict:
    from graph_scale_dynamics.operations import dex as D
    held: dict[str, list[dict]] = {}
    manifest = checked(files3, held)
    wanted = set(wanted) if wanted is not None else {D.NAME, D.CHAINS, D.READINGS, D.EXECUTIONS, D.README}

    def text(value) -> bytes:
        return json.dumps(value, sort_keys=True, indent=1, default=str).encode("utf-8")
    rows = list if parsed else D._gz
    out: dict = {}
    if D.NAME in wanted:
        document = joined_document(manifest["document"], held[ZONES], held[LAWS])
        out[D.NAME] = document if parsed else text(document)
    if D.CHAINS in wanted:
        out[D.CHAINS] = rows(held[CHAIN_RUNS])
    if D.READINGS in wanted:
        out[D.READINGS] = rows(joined_readings(held[READINGS], held[READING_ROWS]))
    if D.STARTS in wanted and DC.each_start(manifest, STARTS):
        out[D.STARTS] = rows(held[STARTS])
    if D.EXECUTIONS in wanted and held[EXECUTIONS]:
        out[D.EXECUTIONS] = rows(held[EXECUTIONS])
    if D.README in wanted and manifest.get("readme") is not None:
        out[D.README] = text(manifest["readme"])
    return out


def readme(contract: str = CONTRACT) -> dict:
    from graph_scale_dynamics.operations import dex_small, law_notes
    small = {"small": dex_small.SAID, "notes and lines": law_notes.SAID,
             "tables": ("every table is written by column, a column that holds parts by its parts, down to its values: `at` names it, `absent` the rows without "
                        "it, `runs` a value and how often it repeats, and `how` a value its row holds elsewhere (operations/dex_leaves.py)")} if contract == SMALL else {}
    return {"contract": contract, **small, "files": {
        MANIFEST: ("the contract, who made the dex and when, the science every reading was made under, the "
                   "calibration table it carries (its sha256, its cells hash as the science names it, and a second "
                   "hash over the cells' science fields alone), each table's rows, columns and sha256 of its "
                   "uncompressed rows, one root hash (contract 4 covers the full manifest except its root), and `document`: the register's own fields beside its "
                   "zones (`docs/agent/OVERHAUL.md`)"),
        ZONES: "one row a zone, in the register's order, without its laws; `law_order` names them",
        LAWS: "one row a law in a zone: `zone_place`, `law` and its entry as the register holds it",
        READINGS: "one row a distinct reading: a law at a size on its seeds, what the probes read",
        READING_ROWS: ("one row for every reading the register lists, in its order: `row`, the distinct reading it is, "
                       "and where it was made (source, campaign, folder, host, zone)"),
        CHAIN_RUNS: ("one row a chain run from every source: what a run again on the same science reproduces to the "
                     "bit; `certified`, `refused` and `seed_ended` are the seed's verdict, the same on every chain of "
                     "the seed, and `held_back` and `held_by` the chain's own (false where the chain passed its own "
                     "tests); from a run of build 1107 on its accepted moves by kind, its start counts and its "
                     "largest piece, to N=65,536, and the `artifact` its readings name; from 1109 its seed's own "
                     "probe values (`probes`) and its end graph's census (`census`)"),
        EXECUTIONS: "one row per way a run was made, by its key",
        TABLE: ("the calibration table every reading here was made on, gzipped byte for byte: a folder without a "
                "table of its own installs it (calibration/suite.py)")},
        "reading": "data only; operations/dex.py reads it as it reads a dex of contract gsd-dex-2"}
