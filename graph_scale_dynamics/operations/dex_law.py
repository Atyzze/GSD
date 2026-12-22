from __future__ import annotations

import gzip
import json
import tarfile
import threading
import zlib
from pathlib import Path

CONTRACT = "gsd-dex-law-3"
LISTING = "gsd-dex-laws-1"
VALUES = ("d_s", "d_V", "d_B", "d_w", "mean_degree", "connected_fraction", "two_core_fraction", "clustering",
          "effective_samples", "half_volume_radius")
KEPT = 6
AHEAD, AHEAD_SECONDS = 3, 3.0
KEPT_SHARE = "kept"
_HELD: dict[str, tuple[int, dict]] = {}
_LOCK = threading.Lock()
_LISTING = threading.Lock()


def _rows(raw: bytes | None) -> list[dict]:
    if not raw:
        return []
    text = gzip.decompress(raw).decode("utf-8") if raw[:2] == b"\x1f\x8b" else raw.decode("utf-8")
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def _laws_of(document: dict) -> dict[str, dict]:
    from graph_scale_dynamics.operations import retired
    out: dict[str, dict] = {}
    for zone in document.get("zones") or []:
        central = (zone.get("central") or {}).get("law")
        for law, entry in (zone.get("laws") or {}).items():
            out[str(law)] = {"zone": zone.get("zone"), "role": entry.get("role"), "codes": list(entry.get("codes") or []),
                             "spec": entry.get("spec"), "central": str(law) == str(central or ""),
                             "class": (zone.get("class") or {}).get("name"), "status": zone.get("status"),
                             "retired": None if retired.runs(entry.get("retired")) else entry.get("retired")}
    return out


def _read(path: Path) -> tuple[dict, list[dict]]:
    from graph_scale_dynamics.operations import dex, dex3
    tables = dex.tables_of(path)
    if tables is not None:
        return dex3.readings_of(tables)
    files = dex.files(path, (dex.NAME, dex.READINGS))
    return json.loads(files.get(dex.NAME) or b"{}"), _rows(files.get(dex.READINGS))


def _packed(rows: list[dict]) -> bytes:
    return zlib.compress(json.dumps(rows, separators=(",", ":"), default=str).encode("utf-8"), 1)


def _rows_in(part: dict, law: str) -> list[dict]:
    found = part["readings"].get(law) or []
    return json.loads(zlib.decompress(found)) if isinstance(found, bytes) else found


def held(path) -> dict:
    path = Path(path)
    stamp = path.stat().st_mtime_ns
    with _LOCK:
        found = _HELD.get(str(path))
        if found is not None and found[0] == stamp:
            return found[1]
        document, rows = _read(path)
        by_law: dict[str, list[dict]] = {}
        for row in rows:
            by_law.setdefault(str(row.get("law")), []).append(row)
        made = {"name": path.name, "made_utc": document.get("made_utc"), "laws": _laws_of(document),
                "readings": {law: _packed(found) for law, found in by_law.items()}}
        _HELD[str(path)] = (stamp, made)
        while len(_HELD) > KEPT:
            _HELD.pop(next(iter(_HELD)))
        return made


def imports_of(repo, folder, state: dict | None = None) -> list[dict]:
    from graph_scale_dynamics.operations import dex, dex_check, focus, hand_fed, study_seed
    out = []
    for record in study_seed.records(focus.load(repo) if state is None else state) if folder is not None else []:
        path = dex_check.path_of(folder, str(record.get("bundle"))) if study_seed.selected(record) else None
        if path is None or not dex.is_dex_path(path) or hand_fed.is_file(path):
            continue
        try:
            out.append(held(path))
        except (OSError, ValueError, KeyError, EOFError, tarfile.TarError):
            continue
    return out


def _sizes_of(part: dict, law: str) -> dict:
    from graph_scale_dynamics.research import behaviours, study_record
    by_n: dict[int, dict] = {}
    read = 0
    for row in _rows_in(part, law):
        n = int(row.get("n") or 0)
        read = max(read, n)
        if isinstance(row.get("per_start"), dict) and len(row["per_start"]) >= len(by_n.get(n) or {}):
            by_n[n] = row["per_start"]
    at = max((n for n, starts in by_n.items() if len(starts) > 1), default=None)
    words = {} if at is None else behaviours.words(by_n, (part["laws"].get(law) or {}).get("spec")).get(at) or {}
    return {"read_to": read or None, "at": at, "words": study_record.letters(words, behaviours.order()) if words else None}


def sizes_in(part: dict) -> dict[str, dict]:
    with _LISTING:
        if "sizes" not in part:
            part["sizes"] = {law: _sizes_of(part, law) for law in part["readings"]}
        return part["sizes"]


def listed(own: dict | None, imports: list[dict]) -> list[dict]:
    out: dict[str, dict] = {}
    for part in ([own] if own is not None else []) + list(imports):
        for law, found in sizes_in(part).items():
            entry = part["laws"].get(law) or {}
            row = out.setdefault(law, {"law": law, "codes": [], "read_to": None, "at": None, "words": None})
            for key in ("zone", "class", "role", "central"):
                row[key] = row.get(key) if row.get(key) is not None else entry.get(key)
            row["codes"] = row["codes"] or list(entry.get("codes") or [])
            row["terms"] = row.get("terms") or [str(term.get("op")) for term in (entry.get("spec") or {}).get("terms") or []]
            row["read_to"] = max(row["read_to"] or 0, found["read_to"] or 0) or None
            if found["at"] is not None and (row["at"] is None or found["at"] > row["at"]):
                row["at"], row["words"] = found["at"], found["words"]
    return sorted(out.values(), key=lambda row: (-(row["at"] or 0), -(row["read_to"] or 0), row["law"]))


def marked(repo, folder=None, state: dict | None = None) -> dict[str, dict]:
    from graph_scale_dynamics.operations import retired
    return retired.marks(_written(repo), imports_of(repo, folder, state))


def listing(repo, folder=None) -> dict:
    from graph_scale_dynamics.operations import focus, register, retired, study_seed
    state = focus.load(repo)
    own, imports = _written(repo), imports_of(repo, folder)
    rows = listed(own, imports)
    home = study_seed.campaign_of(state) if state else None
    here = {} if home is None or not rows else {str(row["candidate_id"]): int(row["n"]) for row in repo.conn.execute(
        "SELECT candidate_id, MAX(n) AS n FROM rung_summaries WHERE campaign_id=? GROUP BY candidate_id", (str(home),)).fetchall()}
    names = (state or {}).get("names") or {}
    kept = retired.shown(state, retired.marks(own, imports))
    for row in rows:
        row["name"] = register.shown_name(row["law"], None, row.pop("codes"), names)
        row["here_to"] = here.get(row["law"])
        if row["law"] in kept and not retired.runs(kept[row["law"]]):
            row["retired"] = {key: kept[row["law"]].get(key) for key in ("starts", "why", "again", "kind", "read")}
    return {"contract": LISTING, "campaign": home, "dex": [part["name"] for part in ([own] if own else []) + imports],
            "retired": {"said": f"{retired.SAID}. {retired.ARCHIVE_SAID}", "n": retired.AT_N,
                        "laws": sum(1 for row in rows if row.get("retired")),
                        "archived": sum(1 for row in rows if retired.archived({retired.KEY: row.get("retired")}))}, "laws": rows}


def ahead_of(folder) -> list[Path]:
    from graph_scale_dynamics.operations import dex, hand_fed
    if folder is None:
        return []
    out = []
    for place, kept in ((Path(folder), AHEAD), (Path(folder).parent / dex.FOLDER, 1)):
        found = [path for path in place.iterdir() if dex.is_dex_path(path) and not hand_fed.is_file(path)] if place.is_dir() else []
        out += sorted(found, key=lambda path: path.stat().st_mtime_ns, reverse=True)[:kept]
    return out


def read_ahead(folder, seen: dict) -> int:
    read = 0
    for path in ahead_of(folder):
        stamp = path.stat().st_mtime_ns, path.stat().st_size
        if seen.get(str(path)) == stamp:
            continue
        seen[str(path)] = stamp
        try:
            sizes_in(held(path))
            read += 1
        except (OSError, ValueError, KeyError, EOFError, tarfile.TarError):
            continue
    return read


def keep_reading_ahead(folder_of, stop: threading.Event, *, every: float = AHEAD_SECONDS) -> None:
    seen: dict = {}
    while not stop.is_set():
        try:
            read_ahead(folder_of(), seen)
        except OSError:
            pass
        stop.wait(every)


def _named(parts: list[dict], law: str) -> str:
    if any(law in part["readings"] for part in parts) or len(law) < 8:
        return law
    found = {key for part in parts for key in part["readings"] if key.startswith(law)}
    return found.pop() if len(found) == 1 else law


def _made_at(row: dict) -> tuple:
    return row.get("n"), row.get("source"), str(row.get("campaign_id") or ""), row.get("folder")


def joined(own: dict | None, imports: list[dict], law: str) -> dict:
    parts = ([own] if own is not None else []) + list(imports)
    law = _named(parts, str(law))
    entry = next((part["laws"][law] for part in parts if law in part["laws"]), None)
    rows: dict[tuple, dict] = {}
    for part in parts:
        for row in _rows_in(part, law):
            rows.setdefault(_made_at(row), row if part is own else dict(row, here=False, via=row.get("via") or part["name"]))
    return {"name": parts[0]["name"], "made_utc": parts[0]["made_utc"], "laws": {law: entry} if entry else {},
            "readings": {law: list(rows.values())} if rows else {}, "read": [part["name"] for part in parts]}


def kept_shares(per_start: dict, n: int) -> dict[str, list]:
    from graph_scale_dynamics.observability import rung_starts, starts_reading
    if int(n) < starts_reading.FROM_N:
        return {}
    sides = rung_starts.sides_of_per_start(per_start)
    sides = {**(sides.get("more_given") or {}), **{key: value for key, value in sides.items() if key != "more_given"}}
    out = {}
    for start, side in sides.items():
        family = starts_reading.NAMED.get(start)
        share = starts_reading.lattice_fate(side, family, int(n)).get("kept") if family else None
        if share is not None:
            out[start] = [share, None]
    return out


def _reading(row: dict) -> dict:
    seeds = row.get("seed_list") or []
    out = {"n": int(row.get("n") or 0), "seeds": len(seeds) or int(row.get("seeds") or 0),
           "chains": int(row.get("chains") or 0), "starts": list(row.get("starts") or []),
           "summary": row.get("summary", True) is not False, "refusals": row.get("probe_refusals") or {}}
    for key in VALUES:
        out[key] = row.get(key)
        if f"{key}_se" in row:
            out[f"{key}_se"] = row.get(f"{key}_se")
    if row.get("cut_short"):
        out["cut_short"] = True
    if isinstance(row.get("per_start"), dict):
        shares = kept_shares(row["per_start"], out["n"])
        out["per_start"] = {start: {**cells, **({KEPT_SHARE: shares[start]} if start in shares else {})}
                            for start, cells in row["per_start"].items()}
    if isinstance(row.get("over_run"), dict):
        out["over_run"] = row["over_run"]
    return out


def of_law(made: dict, law: str) -> dict:
    law = _named([made], str(law))
    rows = _rows_in(made, law)
    groups: dict[tuple, dict] = {}
    for row in rows:
        key = (bool(row.get("here")), str(row.get("source") or ""), str(row.get("campaign_id") or ""),
               str(row.get("folder") or ""))
        group = groups.setdefault(key, {"here": key[0], "source": key[1], "campaign_id": key[2] or None,
                                        "study": row.get("study"), "via": row.get("via"),
                                        "science": row.get("science"), "rows": []})
        group["rows"].append(_reading(row))
    sources = sorted(groups.values(), key=lambda g: (not g["here"], g["source"], str(g["campaign_id"])))
    for group in sources:
        group["rows"].sort(key=lambda r: r["n"])
        group["to_n"] = max((r["n"] for r in group["rows"]), default=None)
    entry = made["laws"].get(law) or {}
    imported = sum(len(g["rows"]) for g in sources if not g["here"])
    each = [r["n"] for g in sources for r in g["rows"] if r.get("per_start")]
    return {"contract": CONTRACT, "law": law, "dex": {"name": made["name"], "made_utc": made["made_utc"]},
            "zone": entry.get("zone"), "role": entry.get("role"), "central": bool(entry.get("central")),
            "codes": entry.get("codes") or [], "class": entry.get("class"), "status": entry.get("status"),
            "spec": entry.get("spec"), "readings": sum(len(g["rows"]) for g in sources), "imported": imported,
            "here": sum(len(g["rows"]) for g in sources if g["here"]),
            "to_n": max((g["to_n"] or 0 for g in sources), default=0) or None,
            "starts_to_n": max(each, default=0) or None, "sources": sources}


def _written(repo) -> dict | None:
    from graph_scale_dynamics.operations import dex
    path = (dex.written(repo) or {}).get("path")
    return held(path) if path and Path(path).is_file() else None


def reading(repo, law: str, folder=None) -> dict:
    own = _written(repo)
    imports = imports_of(repo, folder)
    if own is None and not imports:
        return {"contract": CONTRACT, "law": str(law), "dex": None, "readings": 0, "imported": 0, "here": 0,
                "sources": [], "why": "this folder has read in no dex and written none yet"}
    made = joined(own, imports, law)
    return dict(of_law(made, law), read=made["read"])
