from __future__ import annotations

import gzip
import json
import threading
from pathlib import Path

CONTRACT = "gsd-dex-law-2"
VALUES = ("d_s", "d_V", "d_B", "d_w", "mean_degree", "connected_fraction", "two_core_fraction", "clustering",
          "effective_samples", "half_volume_radius")
KEPT = 4
_HELD: dict[str, tuple[int, dict]] = {}
_LOCK = threading.Lock()


def _rows(raw: bytes | None) -> list[dict]:
    if not raw:
        return []
    text = gzip.decompress(raw).decode("utf-8") if raw[:2] == b"\x1f\x8b" else raw.decode("utf-8")
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def _laws_of(document: dict) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for zone in document.get("zones") or []:
        central = (zone.get("central") or {}).get("law")
        for law, entry in (zone.get("laws") or {}).items():
            out[str(law)] = {"zone": zone.get("zone"), "role": entry.get("role"), "codes": list(entry.get("codes") or []),
                             "spec": entry.get("spec"), "central": str(law) == str(central or ""),
                             "class": (zone.get("class") or {}).get("name"), "status": zone.get("status")}
    return out


def held(path) -> dict:
    from graph_scale_dynamics.operations import dex
    path = Path(path)
    stamp = path.stat().st_mtime_ns
    with _LOCK:
        found = _HELD.get(str(path))
        if found is not None and found[0] == stamp:
            return found[1]
    files = dex.files(path, (dex.NAME, dex.READINGS))
    document = json.loads(files.get(dex.NAME) or b"{}")
    by_law: dict[str, list[dict]] = {}
    for row in _rows(files.get(dex.READINGS)):
        by_law.setdefault(str(row.get("law")), []).append(row)
    made = {"name": path.name, "made_utc": document.get("made_utc"), "laws": _laws_of(document), "readings": by_law}
    with _LOCK:
        _HELD[str(path)] = (stamp, made)
        while len(_HELD) > KEPT:
            _HELD.pop(next(iter(_HELD)))
    return made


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
        out["per_start"] = row["per_start"]
    return out


def of_law(made: dict, law: str) -> dict:
    law = str(law)
    rows = made["readings"].get(law) or []
    if not rows:
        prefix = [key for key in made["readings"] if key.startswith(law)] if len(law) >= 8 else []
        if len(prefix) == 1:
            law, rows = prefix[0], made["readings"][prefix[0]]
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


def reading(repo, law: str) -> dict:
    from graph_scale_dynamics.operations import dex
    path = (dex.written(repo) or {}).get("path")
    if not path or not Path(path).is_file():
        return {"contract": CONTRACT, "law": str(law), "dex": None, "readings": 0, "imported": 0, "here": 0,
                "sources": [], "why": "this folder has written no dex yet: its readings in the dex are read from it"}
    return of_law(held(path), law)
