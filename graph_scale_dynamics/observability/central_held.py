from __future__ import annotations

from graph_scale_dynamics.artifact_store import central_store as C

CONTRACT = "gsd-central-held-1"
HELD, PARTIAL, OUTDATED, MISSING = "held", "partial", "outdated", "missing"
STATUSES = (HELD, PARTIAL, OUTDATED, MISSING)
WORDS = {HELD: "every size the register asks, on as many seeds as it asks, at the version in force",
         PARTIAL: "some of it at the version in force, not all its sizes or seeds yet",
         OUTDATED: "read only at another version: read again",
         MISSING: "not read"}
SAID = ("what every class's central law must hold: each entry of the measurement register with a requirement of the "
        "central laws, read on each class's central law at the sizes it names, on as many seeds, at its version; a "
        "reading at another version is outdated and read again, one not held is missing")


def required(register: dict | None = None) -> list[dict]:
    from graph_scale_dynamics.observability import measurement_register as R
    register = R.load() if register is None else register
    out = []
    for entry in register["entries"]:
        need = entry.get("of_central_laws")
        if need:
            out.append({"name": str(entry["name"]), "sizes": [int(n) for n in need["sizes"]],
                        "seeds": int(need["seeds"]), "version": str(need["version"]), "from": need.get("from"),
                        "reads": need.get("reads"), "said": need.get("said")})
    return out


def _sized(held: dict[int, list[int]] | None) -> dict[int, set[int]]:
    return {int(n): {int(s) for s in seeds} for n, seeds in (held or {}).items()}


def status_of(requirement: dict, held: dict[str, dict[int, list[int]]]) -> dict:
    now = C.slug(requirement["version"])
    current = _sized(held.get(now))
    other: dict[int, set[int]] = {}
    for version, sizes in held.items():
        if version != now:
            for n, seeds in _sized(sizes).items():
                other.setdefault(n, set()).update(seeds)
    sizes, owed = {}, []
    for n in requirement["sizes"]:
        at, before = current.get(int(n), set()), other.get(int(n), set()) - current.get(int(n), set())
        if len(at) >= requirement["seeds"]:
            word = HELD
        elif at:
            word = PARTIAL
        elif before:
            word = OUTDATED
        else:
            word = MISSING
        sizes[str(int(n))] = {"status": word, "seeds": sorted(at), "outdated": sorted(before)}
        if word != HELD:
            owed.append({"n": int(n), "seeds": requirement["seeds"] - len(at), "outdated": sorted(before)})
    words = [cell["status"] for cell in sizes.values()]
    if all(word == HELD for word in words):
        word = HELD
    elif any(word in (HELD, PARTIAL) for word in words):
        word = PARTIAL
    elif any(word == OUTDATED for word in words):
        word = OUTDATED
    else:
        word = MISSING
    return {"status": word, "version": requirement["version"], "sizes": sizes, "owed": owed}


def held_of(store: C.CentralStore | None, carried: dict | None, requirement: str, law: str) -> dict:
    found: dict[str, dict[int, list[int]]] = {}
    for version, sizes in ((carried or {}).get((requirement, law)) or {}).items():
        for n, seeds in sizes.items():
            found.setdefault(version, {})[int(n)] = sorted(set(found.get(version, {}).get(int(n), [])) | set(seeds))
    if store is not None:
        for version, sizes in store.held(requirement, law).items():
            for n, seeds in sizes.items():
                found.setdefault(version, {})[int(n)] = sorted(set(found.get(version, {}).get(int(n), [])) | set(seeds))
    return found


def carried_by(document: dict | None) -> dict[tuple[str, str], dict[str, dict[int, list[int]]]]:
    out: dict[tuple[str, str], dict[str, dict[int, list[int]]]] = {}
    for row in ((document or {}).get("central") or {}).get("readings") or []:
        key = (str(row["requirement"]), str(row["law"]))
        sizes = out.setdefault(key, {}).setdefault(C.slug(row["version"]), {})
        sizes[int(row["n"])] = sorted(set(sizes.get(int(row["n"]), [])) | {int(s) for s in row.get("seeds") or []})
    return out


def overview(centres: list[dict], *, store: C.CentralStore | None = None, carried: dict | None = None,
             register: dict | None = None) -> dict:
    needs = required(register)
    laws, counts = [], {need["name"]: dict.fromkeys(STATUSES, 0) for need in needs}
    for centre in centres:
        held = {}
        for need in needs:
            found = status_of(need, held_of(store, carried, need["name"], centre["law"]))
            held[need["name"]] = found
            counts[need["name"]][found["status"]] += 1
        laws.append({"law": centre["law"], "class": centre.get("class"), "number": centre.get("number"),
                     "held": held})
    return {"contract": CONTRACT, "said": SAID, "words": WORDS, "requirements": needs, "laws": laws,
            "counts": counts}


def function_of(reference: str):
    import importlib
    path, _, symbol = str(reference).partition("::")
    return getattr(importlib.import_module(path.removesuffix(".py").replace("/", ".")), symbol)


def of_dex(document: dict, *, store: C.CentralStore | None = None, carried: dict | None = None,
           carried_rows: list[dict] | None = None, register: dict | None = None) -> dict:
    from graph_scale_dynamics.research.own_space_screen import centres
    found = overview(centres(document), store=store, carried=carried, register=register)
    readings, made = [], set()
    for need in found["requirements"]:
        said = function_of(need["said"]) if need.get("said") else None
        for row in found["laws"]:
            for size, cell in row["held"][need["name"]]["sizes"].items():
                if store is None or not cell["seeds"]:
                    continue
                kept = store.readings(need["name"], need["version"], row["law"], int(size))
                records = [record for reading in kept for record in reading.get("records") or []]
                if not records:
                    continue
                readings.append({"requirement": need["name"], "version": need["version"], "law": row["law"],
                                 "n": int(size), "seeds": sorted({int(r["seed"]) for r in kept}),
                                 "said": said(records) if said else None})
                made.add((need["name"], C.slug(need["version"]), row["law"], int(size)))
    for row in carried_rows or []:
        key = (str(row["requirement"]), C.slug(row["version"]), str(row["law"]), int(row["n"]))
        if key not in made:
            readings.append(dict(row))
            made.add(key)
    laws = [dict(row, held={name: {key: value for key, value in cell.items() if key != "owed"}
                             for name, cell in row["held"].items()}) for row in found["laws"]]
    return dict(found, laws=laws, readings=readings)


def by_law(found: dict | None) -> dict[str, dict[str, dict]]:
    return {str(row["law"]): {name: {"status": cell["status"],
                                     "sizes": {n: size["status"] for n, size in cell["sizes"].items()}}
                              for name, cell in row["held"].items()}
            for row in (found or {}).get("laws") or []}


def owed(found: dict) -> list[dict]:
    out = []
    for need in found.get("requirements") or []:
        for row in found.get("laws") or []:
            for size, cell in row["held"][need["name"]]["sizes"].items():
                if cell["status"] != HELD:
                    out.append({"requirement": need["name"], "version": need["version"], "law": row["law"],
                                "class": row.get("class"), "n": int(size),
                                "seeds": need["seeds"] - len(cell["seeds"]), "outdated": list(cell["outdated"])})
    return sorted(out, key=lambda one: (one["n"], [n["name"] for n in found["requirements"]].index(one["requirement"])))


__all__ = ["CONTRACT", "HELD", "MISSING", "OUTDATED", "PARTIAL", "SAID", "STATUSES", "WORDS", "by_law", "carried_by",
           "function_of", "held_of", "of_dex", "overview", "owed", "required", "status_of"]
