from __future__ import annotations

import json

CONTRACT = "gsd-dex-changes-1"
LISTED = 40
LAW_PARTS = ("spec", "codes", "seen", "verified", "fingerprint", "conditions", "claim")


def class_of(entry: dict) -> str | None:
    from graph_scale_dynamics.observability import conditions as C
    held = entry.get("conditions")
    if not isinstance(held, dict) or not held.get("starts"):
        return None
    try:
        return C.class_name(C.class_of(held))
    except (KeyError, TypeError, ValueError):
        return None


def _agreed(entry: dict) -> int:
    return sum(1 for check in entry.get("verified") or [] if int(check.get("agree") or 0) and not int(check.get("differ") or 0))


def _size(value) -> int:
    return len(json.dumps(value, sort_keys=True, separators=(",", ":"), default=str))


def law_view(entry: dict, sizes) -> dict:
    codes = list(entry.get("codes") or [])
    return {"code": codes[0] if codes else str(entry.get("law") or "")[:12], "codes": codes,
            "deepest": max((int(n) for n in sizes or []), default=None), "verified": _agreed(entry),
            "class": class_of(entry), "fingerprint": bool(entry.get("fingerprint")),
            "conditions": bool(entry.get("conditions")), "seen": len(entry.get("seen") or []),
            "score": entry.get("score")}


def bytes_of(laws: list[dict], rest: dict | None = None) -> dict:
    out = {part: 0 for part in LAW_PARTS}
    out["other law fields"] = 0
    for entry in laws:
        for key, value in entry.items():
            out[key if key in LAW_PARTS else "other law fields"] += _size(value)
    for key, value in (rest or {}).items():
        out[str(key)] = _size(value)
    return out


def _zones(regions) -> dict[str, dict]:
    out = {}
    for region in regions or []:
        for zone in region.get("zones") or []:
            if zone.get("centre"):
                out[str(zone["centre"])] = {"region": region.get("name"), "study": region.get("study"),
                                            "label": zone.get("label"), "stage": zone.get("stage"),
                                            "edges": len(zone.get("edges") or {})}
    return out


def view(dex: dict, name: str | None = None) -> dict:
    sizes: dict[str, set] = {}
    for row in dex.get("chains") or []:
        if row.get("n") and row.get("ran", True):
            sizes.setdefault(str(row.get("law")), set()).add(int(row["n"]))
    listed = dex["laws"].values() if isinstance(dex.get("laws"), dict) else dex.get("laws") or []
    laws = {str(entry["law"]): law_view(entry, sizes.get(str(entry["law"])) or entry.get("sizes")) for entry in listed}
    return {"name": name or (dex.get("made_by") or {}).get("folder") or dex.get("name"), "made_utc": dex.get("made_utc"),
            "laws": laws, "zones": _zones(dex.get("regions")), "chains": len(dex.get("chains") or []),
            "rungs": len(dex.get("rungs") or []), "sources": len(dex.get("sources") or []),
            "bytes": bytes_of(list(listed), {key: dex.get(key) for key in ("regions", "sources", "lucky", "hosts")
                                             if dex.get(key)})}


def view_of_parts(parts: list[dict]) -> dict | None:
    if not parts:
        return None
    laws: dict[str, dict] = {}
    chains, rungs, regions, sources = [], 0, [], 0
    for part in parts:
        for law, entry in (part.get("laws") or {}).items():
            held = laws.setdefault(str(law), {"law": str(law), "codes": [], "seen": [], "verified": []})
            for key in ("spec", "fingerprint", "conditions", "claim", "score"):
                if entry.get(key) is not None:
                    held[key] = entry[key]
            for key in ("codes", "seen", "verified"):
                held[key] += [item for item in entry.get(key) or [] if item not in held[key]]
        chains += part.get("chains") or []
        rungs += len(part.get("rungs") or [])
        regions += part.get("regions") or []
        sources += len(part.get("sources") or [])
    found = view({"laws": list(laws.values()), "chains": chains, "regions": regions},
                 name=", ".join(str(part.get("name")) for part in parts))
    return dict(found, rungs=rungs, sources=sources)


def _named(laws: dict, keys) -> list[str]:
    return sorted(str(laws[law]["code"]) for law in keys)


def between(before: dict | None, after: dict) -> dict:
    if before is None:
        return {"contract": CONTRACT, "since": None, "words": ["the first dex of this folder: nothing was read in to compare it with"]}
    was, now = before["laws"], after["laws"]
    both = [law for law in now if law in was]
    new, gone = [law for law in now if law not in was], [law for law in was if law not in now]
    deeper = sorted(({"code": now[law]["code"], "from": was[law]["deepest"], "to": now[law]["deepest"]} for law in both
                     if (now[law]["deepest"] or 0) > (was[law]["deepest"] or 0)), key=lambda row: (-row["to"], row["code"]))
    classed = sorted(({"code": now[law]["code"], "was": was[law]["class"], "now": now[law]["class"]} for law in both
                      if now[law]["class"] != was[law]["class"]), key=lambda row: row["code"])
    verified = [law for law in both if now[law]["verified"] > was[law]["verified"]]
    zones_new = sorted(str(zone.get("label") or centre[:12]) for centre, zone in after["zones"].items()
                       if centre not in before["zones"])
    sizes = sorted(set(before["bytes"]) | set(after["bytes"]))
    grown = {key: [int(before["bytes"].get(key, 0)), int(after["bytes"].get(key, 0))] for key in sizes
             if before["bytes"].get(key, 0) != after["bytes"].get(key, 0)}
    counts = {key: [len(before[key]) if isinstance(before[key], dict) else int(before[key]),
                    len(after[key]) if isinstance(after[key], dict) else int(after[key])]
              for key in ("laws", "zones", "chains", "rungs", "sources")}
    out = {"contract": CONTRACT, "since": before.get("name"), "since_utc": before.get("made_utc"), "counts": counts,
           "laws_new": _named(now, new)[:LISTED], "laws_new_count": len(new),
           "laws_gone": _named(was, gone)[:LISTED], "laws_gone_count": len(gone),
           "read_deeper": deeper[:LISTED], "read_deeper_count": len(deeper),
           "class_changed": classed[:LISTED], "class_changed_count": len(classed),
           "classed_first": sum(1 for row in classed if row["was"] is None),
           "verified_more": len(verified), "zones_new": zones_new[:LISTED], "zones_new_count": len(zones_new),
           "bytes": grown, "bytes_total": [sum(before["bytes"].values()), sum(after["bytes"].values())]}
    out["words"] = words(out)
    return out


def _mb(n: int) -> str:
    return f"{int(n) / 1e6:.2f} MB"


def words(found: dict) -> list[str]:
    if found.get("since") is None:
        return list(found.get("words") or [])
    counts = found["counts"]
    lines = [f"since {found['since']}: {counts['laws'][0]:,} laws then, {counts['laws'][1]:,} now "
             f"({found['laws_new_count']} new, {found['laws_gone_count']} gone); {counts['zones'][0]} zones then, "
             f"{counts['zones'][1]} now; {counts['chains'][0]:,} chains then, {counts['chains'][1]:,} now"]
    if found["laws_new"]:
        lines.append(f"new laws: {', '.join(found['laws_new'][:12])}"
                     + (f" and {found['laws_new_count'] - 12} more" if found["laws_new_count"] > 12 else ""))
    if found["zones_new"]:
        lines.append(f"new zones around: {', '.join(found['zones_new'][:12])}"
                     + (f" and {found['zones_new_count'] - 12} more" if found["zones_new_count"] > 12 else ""))
    if found["read_deeper_count"]:
        top = found["read_deeper"][0]
        lines.append(f"{found['read_deeper_count']} laws read to a larger size, the deepest {top['code']} "
                     f"from {int(top['from'] or 0):,} to {int(top['to']):,}")
    if found["verified_more"]:
        lines.append(f"{found['verified_more']} laws verified once more, chain by chain")
    if found["class_changed_count"]:
        moved = found["class_changed_count"] - found["classed_first"]
        lines.append(f"{found['classed_first']} laws classed for the first time"
                     + (f", {moved} moved to another class" if moved else ""))
    total = found["bytes_total"]
    if total[0] != total[1]:
        parts = sorted(found["bytes"].items(), key=lambda kv: -(kv[1][1] - kv[1][0]))
        lines.append(f"its laws and regions, written compactly, went from {_mb(total[0])} to {_mb(total[1])}: "
                     + ", ".join(f"{key} {'+' if after >= before else '-'}{_mb(abs(after - before))}"
                                 for key, (before, after) in parts[:5]))
    return lines


__all__ = ["CONTRACT", "LAW_PARTS", "between", "bytes_of", "class_of", "law_view", "view", "view_of_parts", "words"]
