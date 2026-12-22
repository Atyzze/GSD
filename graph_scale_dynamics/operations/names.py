from __future__ import annotations

import hashlib

CONTRACT = "gsd-names-1"
KEY = "kept_names"
ZONE, OUTCOME, CLASS, NUMBERED = "zones", "outcomes", "classes", "class_numbers"
ROUNDED = 1
SAID = ("a zone keeps the number it was first given, found by its class's words, its terms and its dynamics, or its "
        "centre or law where it has no class; an outcome keeps its name while a new reading of it is the same outcome "
        "by the calibration's tolerance, and a new one is named from what it ends as and its (d_s, d_V, d_w) to one "
        "decimal; a class of zones is named from the outcomes its starts reach, and keeps that name; a law's class, "
        "its eight settled words, keeps the number the dex first gave it, the C of the law's name")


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
                      CLASS: dict(now.get(CLASS) or {}), NUMBERED: dict(now.get(NUMBERED) or {}), "said": SAID}})
    for part in (ZONE, NUMBERED):
        numbered_beside(out[part], mine.get(part) or {})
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


def numbered_beside(held: dict, other: dict) -> dict:
    used = {int(n): key for key, n in held.items()}
    for key, number in sorted(other.items(), key=lambda item: int(item[1])):
        if key in held:
            continue
        if int(number) in used:
            number = max(used) + 1
        held[key] = int(number)
        used[int(number)] = key
    return held


def empty() -> dict:
    return {"contract": CONTRACT, ZONE: {}, OUTCOME: [], CLASS: {}, NUMBERED: {}, "said": SAID}


def kept(state: dict | None) -> dict:
    found = (state or {}).get(KEY)
    if not isinstance(found, dict) or found.get("contract") != CONTRACT:
        found = empty()
        if state is not None:
            state[KEY] = found
    for part, made in ((ZONE, dict), (OUTCOME, list), (CLASS, dict), (NUMBERED, dict)):
        found.setdefault(part, made())
    return found


def zone_key(*, name=None, terms=None, dynamics=None, centre=None, law=None) -> str:
    if name:
        return "class:" + "|".join([str(name), ", ".join(str(t) for t in terms or []), str(dynamics or "")])
    if centre:
        return f"centre:{centre}"
    return f"law:{law}"


def number_of(registry: dict, part: str, key: str) -> int:
    held = registry.setdefault(part, {})
    if key not in held:
        held[key] = max([int(n) for n in held.values()] or [0]) + 1
    return int(held[key])


def zone_number(registry: dict, key: str) -> int:
    return number_of(registry, ZONE, key)


def class_key(words) -> str:
    return "|".join(str(word) for word in words)


def class_number(registry: dict, words) -> int:
    return number_of(registry, NUMBERED, class_key(words))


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


LAWS_FLAG = "law_class_numbers"


FAR = (10 ** 12,)


def first_known(entry: dict | None) -> tuple | None:
    import re
    found = []
    for seen in (entry or {}).get("seen") or []:
        if not isinstance(seen, dict):
            continue
        code = re.fullmatch(r"S(\d+)-C(\d+)-G(\d+)", str(seen.get("code") or ""))
        if code:
            found.append(tuple(int(part) for part in code.groups()))
    return min(found) if found else None


def numbered_laws(registry: dict, conditions: dict[str, dict], first: dict | None = None) -> dict[str, int]:
    from graph_scale_dynamics.classes import reader as R
    from graph_scale_dynamics.observability import conditions as C
    order = sorted(conditions.items(), key=lambda item: ((first or {}).get(str(item[0])) or FAR, str(item[0])))
    return {str(law): class_number(registry, words) for law, found in order
            if len((found or {}).get("starts") or {}) == len(C.ORDER) and R.whole(words := R.settled_words(found))}


def law_numbers(repo) -> dict[str, int]:
    import json
    try:
        found = json.loads(repo.get_flag(LAWS_FLAG, "") or "null")
    except (TypeError, ValueError, AttributeError):
        found = None
    return {str(law): int(n) for law, n in found.items()} if isinstance(found, dict) else {}


def note_law_numbers(repo, numbers: dict[str, int]) -> dict[str, int]:
    import json
    if not numbers:
        return law_numbers(repo)
    held = dict(law_numbers(repo), **{str(law): int(n) for law, n in numbers.items()})
    repo.set_flag(LAWS_FLAG, json.dumps(held, sort_keys=True, separators=(",", ":")))
    return held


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
    numbered_beside(registry.setdefault(NUMBERED, {}), {str(key): int(n) for key, n in (other.get(NUMBERED) or {}).items()})
    return registry


__all__ = ["CLASS", "CONTRACT", "FLAG", "KEY", "LAWS_FLAG", "NUMBERED", "OUTCOME", "ROUNDED", "SAID", "ZONE",
           "class_key", "class_name", "class_number", "empty", "first_known", "kept", "law_numbers", "note_law_numbers", "number_of",
           "numbered_beside", "numbered_laws",
           "load", "merged", "outcome_name", "save", "seeded", "signature", "zone_key", "zone_number"]
