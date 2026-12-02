from __future__ import annotations

CONTRACT = "gsd-seed-edges-1"
LAW, SEEDS, GONE, NEW, UNREAD = "the law's", "the seeds'", "not found again", "found only on the new seeds", "not read yet"
JUDGED = (LAW, SEEDS, GONE)


def edges_of(zone: dict, n: int) -> dict[tuple[str, int], dict] | None:
    held = zone.get("edges") or {}
    at = held.get(str(int(n)))
    if isinstance(at, dict) and isinstance(at.get("edges"), list):
        rows = at["edges"]
    elif held and all(isinstance(entry, dict) and "param" in entry for entry in held.values()):
        rows = list(held.values())
    else:
        return None
    return {(str(edge["param"]), int(edge["sign"])): edge for edge in rows
            if edge.get("param") is not None and edge.get("lo") is not None and edge.get("hi") is not None}


def key_of(zone: dict) -> str | None:
    central = zone.get("central") or {}
    return str(zone.get("centre") or central.get("law") or zone.get("law") or "") or None


def apart(recorded: dict, found: dict) -> dict:
    lo, hi = float(recorded["lo"]), float(recorded["hi"])
    lo_here, hi_here = float(found["lo"]), float(found["hi"])
    step = max(hi - lo, hi_here - lo_here, 1e-12)
    gap = max(lo_here - hi, lo - hi_here, 0.0)
    overlap = min(hi, hi_here) - max(lo, lo_here)
    moved = (lo_here + hi_here) / 2.0 - (lo + hi) / 2.0
    steps = round(gap / step, 3)
    return {"verdict": LAW if overlap > 0.0 or steps <= 1.0 else SEEDS, "same_bracket": overlap > 0.0,
            "steps_apart": steps, "moved": round(moved, 6), "recorded": [lo, hi], "here": [lo_here, hi_here]}


def compare(recorded_zones, new_zones, *, n: int) -> dict:
    here = {key_of(zone): zone for zone in new_zones or [] if key_of(zone)}
    zones, counts = [], {name: 0 for name in (LAW, SEEDS, GONE, NEW, UNREAD)}
    for zone in recorded_zones or []:
        was = edges_of(zone, n)
        if not was:
            continue
        key = key_of(zone)
        other = here.get(key)
        now = edges_of(other, n) if other is not None else None
        lines = []
        for (param, sign), edge in sorted(was.items()):
            if now is None:
                line = {"verdict": UNREAD}
            elif (param, sign) in now:
                line = apart(edge, now[(param, sign)])
            else:
                line = {"verdict": GONE, "recorded": [float(edge["lo"]), float(edge["hi"])]}
            counts[line["verdict"]] += 1
            lines.append(dict(line, param=param, sign=sign))
        for (param, sign), edge in sorted((now or {}).items()):
            if (param, sign) not in was:
                counts[NEW] += 1
                lines.append({"verdict": NEW, "param": param, "sign": sign,
                              "here": [float(edge["lo"]), float(edge["hi"])]})
        zones.append({"zone": zone.get("zone"), "centre": key, "label": (zone.get("central") or {}).get("label")
                      or zone.get("label"), "read": now is not None, "edges": lines})
    judged = sum(counts[name] for name in JUDGED)
    return {"contract": CONTRACT, "n": int(n), "zones": zones, "counts": counts, "judged": judged,
            "law_share": round(counts[LAW] / judged, 4) if judged else None}


def words(found: dict) -> str:
    counts = found["counts"]
    if not found["judged"]:
        return (f"no recorded edge at N={found['n']:,} read again yet ({counts[UNREAD]} not read, "
                f"{len(found['zones'])} zones with edges recorded)")
    return (f"of {found['judged']} recorded edges at N={found['n']:,} read again on the new seeds, {counts[LAW]} are the "
            f"law's ({found['law_share']:.0%}: the same bracket or a step apart), {counts[SEEDS]} moved further and "
            f"{counts[GONE]} were not found again: the seeds'; {counts[NEW]} found only on the new seeds, "
            f"{counts[UNREAD]} not read yet")


__all__ = ["CONTRACT", "GONE", "JUDGED", "LAW", "NEW", "SEEDS", "UNREAD", "apart", "compare", "edges_of", "key_of",
           "words"]
