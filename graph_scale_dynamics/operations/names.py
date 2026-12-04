from __future__ import annotations

import hashlib

CONTRACT = "gsd-names-1"
KEY = "kept_names"
ZONE, OUTCOME, CLASS = "zones", "outcomes", "classes"
ROUNDED = 1
SAID = ("a zone keeps the number it was first given, found by its class's words, its terms and its dynamics, or its "
        "centre or law where it has no class; an outcome keeps its name while a new reading of it is the same outcome "
        "by the calibration's tolerance, and a new one is named from what it ends as and its (d_s, d_V, d_w) to one "
        "decimal; a class of zones is named from the outcomes its starts reach, and keeps that name")


FLAG = "kept_names"


def load(repo) -> dict:
    import json
    try:
        found = json.loads(repo.get_flag(FLAG, "") or "null")
    except (TypeError, ValueError):
        found = None
    return kept({KEY: found} if isinstance(found, dict) else {})


def merged(now: dict, mine: dict) -> dict:
    out = kept({KEY: {"contract": CONTRACT, ZONE: dict(now.get(ZONE) or {}), OUTCOME: list(now.get(OUTCOME) or []),
                      CLASS: dict(now.get(CLASS) or {}), "said": SAID}})
    used = {int(n): key for key, n in out[ZONE].items()}
    for key, number in sorted((mine.get(ZONE) or {}).items(), key=lambda item: int(item[1])):
        if key in out[ZONE]:
            continue
        if int(number) in used:
            number = max(used) + 1
        out[ZONE][key] = int(number)
        used[int(number)] = key
    names = {entry["name"] for entry in out[OUTCOME]}
    out[OUTCOME] += [dict(entry) for entry in mine.get(OUTCOME) or [] if entry.get("name") not in names]
    for key, name in (mine.get(CLASS) or {}).items():
        out[CLASS].setdefault(key, name)
    return out


def save(repo, registry: dict) -> dict:
    import json
    held = merged(load(repo), registry)
    repo.set_flag(FLAG, json.dumps(held, sort_keys=True, separators=(",", ":")))
    return held


def empty() -> dict:
    return {"contract": CONTRACT, ZONE: {}, OUTCOME: [], CLASS: {}, "said": SAID}


def kept(state: dict | None) -> dict:
    found = (state or {}).get(KEY)
    if not isinstance(found, dict) or found.get("contract") != CONTRACT:
        found = empty()
        if state is not None:
            state[KEY] = found
    for part, made in ((ZONE, dict), (OUTCOME, list), (CLASS, dict)):
        found.setdefault(part, made())
    return found


def zone_key(*, name=None, terms=None, dynamics=None, centre=None, law=None) -> str:
    if name:
        return "class:" + "|".join([str(name), ", ".join(str(t) for t in terms or []), str(dynamics or "")])
    if centre:
        return f"centre:{centre}"
    return f"law:{law}"


def zone_number(registry: dict, key: str) -> int:
    zones = registry.setdefault(ZONE, {})
    if key not in zones:
        zones[key] = max([int(n) for n in zones.values()] or [0]) + 1
    return int(zones[key])


def _short(text: str) -> str:
    return hashlib.blake2b(text.encode("utf-8"), digest_size=3).hexdigest()


def signature(first: dict, exponents=("d_s", "d_V", "d_w")) -> str:
    read = first.get("exponents") or {}
    values = []
    for q in exponents:
        value = read.get(q)
        if isinstance(value, (list, tuple)):
            value = value[0] if value else None
        values.append("-" if value is None else f"{float(value):.{ROUNDED}f}")
    return f"{first.get('state')}:" + ",".join(values)


def outcome_name(registry: dict, first: dict, same, taken_now=()) -> str:
    held = registry.setdefault(OUTCOME, [])
    for entry in held:
        if entry["name"] not in taken_now and same(entry["first"], first):
            return entry["name"]
    taken = {entry["name"] for entry in held}
    stem = "O" + _short(signature(first))
    name, more = stem, 1
    while name in taken:
        more += 1
        name = f"{stem}.{more}"
    held.append({"name": name, "first": {"state": first.get("state"), "n": int(first.get("n") or 0),
                                         "exponents": dict(first.get("exponents") or {}),
                                         "start": first.get("start"), "law": first.get("law")},
                 "signature": signature(first)})
    return name


def class_name(registry: dict, reaches: list[str]) -> str:
    held = registry.setdefault(CLASS, {})
    key = "+".join(sorted(str(name) for name in reaches))
    if key not in held:
        taken = set(held.values())
        stem = "K" + _short(key)
        name, more = stem, 1
        while name in taken:
            more += 1
            name = f"{stem}.{more}"
        held[key] = name
    return held[key]


def seeded(registry: dict, document: dict | None) -> dict:
    other = (document or {}).get(KEY) if isinstance((document or {}).get(KEY), dict) else None
    if not other or other.get("contract") != CONTRACT:
        return registry
    for key, number in (other.get(ZONE) or {}).items():
        registry.setdefault(ZONE, {}).setdefault(str(key), int(number))
    known = {entry["name"] for entry in registry.setdefault(OUTCOME, [])}
    for entry in other.get(OUTCOME) or []:
        if entry.get("name") not in known:
            registry[OUTCOME].append(dict(entry))
            known.add(entry.get("name"))
    for key, name in (other.get(CLASS) or {}).items():
        registry.setdefault(CLASS, {}).setdefault(str(key), str(name))
    return registry


__all__ = ["CLASS", "CONTRACT", "FLAG", "KEY", "OUTCOME", "ROUNDED", "SAID", "ZONE", "class_name", "empty", "kept",
           "load", "merged", "outcome_name", "save", "seeded", "signature", "zone_key", "zone_number"]
