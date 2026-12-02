from __future__ import annotations

import math

CONTRACT = "gsd-compressed-classes-1"
LATTICES = ("square", "triangular", "cubic", "bcc", "fcc", "tesseract")
TWINS = ("empty", "given")
MAKES_A_LINE, CHANGES, TO_A_LINE, KEEPS, NOTHING = ("makes a line", "changes a lattice", "turns a lattice into a line",
                                                    "keeps a lattice", "keeps nothing")
SMALL_WORLD, IN_PIECES, OTHER_DARK = "a random graph at its degree", "in pieces", "unread otherwise"
GIANT_AT_LEAST, REACH_WITHIN = 0.99, 1.5


def role_of(states: dict) -> str:
    if any(states.get(start) == "a line" for start in TWINS):
        return MAKES_A_LINE
    if any(states.get(start) == "another" for start in LATTICES):
        return CHANGES
    if any(states.get(start) == "a line" for start in LATTICES):
        return TO_A_LINE
    if any(states.get(start) == "kept" for start in LATTICES):
        return KEEPS
    return NOTHING


def signature_of(states: dict) -> tuple[str, ...]:
    return tuple(start for start in LATTICES if states.get(start) == "kept")


def dark_of(read: dict, numbers: dict, n: int | None) -> str | None:
    if (read or {}).get("state") != "dark":
        return None
    giant = read.get("giant")
    degree = read.get("degree")
    reach = ((numbers or {}).get("reach") or [None])[0]
    if giant is not None and giant < 0.5:
        return IN_PIECES
    if (giant is not None and giant >= GIANT_AT_LEAST and reach and degree and degree > 2.1 and n
            and reach <= REACH_WITHIN * math.log(n) / math.log(degree - 1)):
        return SMALL_WORLD
    return OTHER_DARK


def settled(conditions: dict) -> dict[str, str]:
    starts = (conditions or {}).get("starts") or {}
    here = {start: (read or {}).get("state") for start, read in starts.items()}
    above = (conditions or {}).get("above") or {}
    other = (above.get("states") if above.get("read") else None) or ((conditions or {}).get("below") or {}).get("states")
    if not other:
        return here
    return {start: state for start, state in here.items() if other.get(start) in (None, state)}


def of_law(conditions: dict) -> dict | None:
    starts = (conditions or {}).get("starts") or {}
    if not starts:
        return None
    states = settled(conditions)
    darks = {start: dark_of(read, ((conditions.get("numbers") or {}).get(start)), conditions.get("n"))
             for start, read in starts.items()}
    return {"role": role_of(states), "keeps": signature_of(states),
            "twins": {start: darks.get(start) or states.get(start) for start in TWINS},
            "dark": {start: kind for start, kind in darks.items() if kind}}


def compress(zones: list[dict], found_classes: dict[int, str] | None = None) -> dict:
    groups: dict[tuple, dict] = {}
    darks = {SMALL_WORLD: 0, IN_PIECES: 0, OTHER_DARK: 0}
    laws = 0
    for zone in zones:
        central = str(((zone.get("central") or {}).get("law")) or zone.get("centre") or "")
        entries = zone.get("laws") or {}
        entry = entries.get(central) or next(iter(entries.values()), None)
        read = of_law((entry or {}).get("conditions"))
        for other in entries.values():
            held = of_law(other.get("conditions"))
            if held:
                laws += 1
                for kind in held["dark"].values():
                    darks[kind] += 1
        if read is None:
            continue
        key = (read["role"], read["keeps"])
        group = groups.setdefault(key, {"role": read["role"], "keeps": list(read["keeps"]), "zones": [], "laws": 0,
                                        "classes": set()})
        group["zones"].append(zone.get("zone"))
        group["laws"] += len(entries)
        if found_classes and found_classes.get(int(zone.get("zone") or 0)):
            group["classes"].add(found_classes[int(zone["zone"])])
    out = sorted(({**group, "classes": sorted(group["classes"])} for group in groups.values()),
                 key=lambda g: (-len(g["zones"]), g["role"], g["keeps"]))
    roles: dict[str, int] = {}
    for group in out:
        roles[group["role"]] = roles.get(group["role"], 0) + len(group["zones"])
    return {"contract": CONTRACT, "groups": out, "roles": roles, "zones": sum(len(g["zones"]) for g in out),
            "laws": laws, "dark": darks}


def words(found: dict, classes: int | None = None) -> str:
    dark = found["dark"]
    whole = sum(dark.values())
    said = (f"{found['zones']} zones in {len(found['groups'])} groups of role and kept lattices, "
            + (f"where the register finds {classes} classes; " if classes else "; ")
            + ", ".join(f"{role} {count}" for role, count in sorted(found["roles"].items(), key=lambda kv: -kv[1])))
    if whole:
        said += (f"; of {whole} unread starts, {dark[SMALL_WORLD]} are {SMALL_WORLD} "
                 f"({dark[SMALL_WORLD] / whole:.0%}), {dark[IN_PIECES]} {IN_PIECES}, {dark[OTHER_DARK]} {OTHER_DARK}")
    return said


__all__ = ["CHANGES", "CONTRACT", "GIANT_AT_LEAST", "IN_PIECES", "KEEPS", "LATTICES", "MAKES_A_LINE", "NOTHING",
           "OTHER_DARK", "REACH_WITHIN", "SMALL_WORLD", "TO_A_LINE", "TWINS", "compress", "dark_of", "of_law",
           "role_of", "settled", "signature_of", "words"]
