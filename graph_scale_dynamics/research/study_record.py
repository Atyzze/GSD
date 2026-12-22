from __future__ import annotations

import collections
import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.infrastructure import archives

CONTRACT = "gsd-study-record-1"
LETTERS = {"full": "F", "empty": "E", "kept": "K", "a line": "L", "another": "A", "dark": "D", "unsettled": "U", "still moving": "M"}


def letters(states: dict | None, order) -> str | None:
    if not states:
        return None
    return "".join(LETTERS.get(states.get(name), "-") for name in order)


def words_of(code: str | None, order) -> dict | None:
    if code is None:
        return None
    back = {letter: word for word, letter in LETTERS.items()}
    return {name: back.get(letter) for name, letter in zip(order, code, strict=True)}


def record_of(dex: dict, *, study: str, name: str, sha256: str) -> dict:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.observability import schemes as S
    laws, zones, classes = {}, [], collections.Counter()
    for zone in dex.get("zones") or []:
        held = 0
        for law, entry in (zone.get("laws") or {}).items():
            found = entry.get("conditions") or {}
            if not found.get("starts") or len(found["starts"]) != len(C.ORDER):
                continue
            held += 1
            above = found.get("above") or {}
            key = S.class_of("916", found)
            classes[S.class_name(key)] += 1
            seen = entry.get("seen") or [{}]
            laws[str(law)] = {"zone": zone.get("zone"), "code": seen[0].get("code"),
                              "n": int(found.get("n") or 0),
                              "words": letters({k: v["state"] for k, v in found["starts"].items()}, C.ORDER),
                              "above": letters(above.get("states") if above.get("read") else None, C.ORDER),
                              "above_n": above.get("n") if above.get("read") else None,
                              "above_seeds": above.get("seeds") if above.get("read") else None,
                              "class_916": S.class_name(key)}
        zones.append({"zone": zone.get("zone"), "key": zone.get("key"), "laws": len(zone.get("laws") or {}),
                      "read": held, "status": zone.get("status"), "deepest": zone.get("deepest"),
                      "central": zone.get("central"), "centre": zone.get("centre"),
                      "edges": len(zone.get("edges") or {})})
    return {"contract": CONTRACT, "study": str(study), "dex": name, "dex_sha256": sha256,
            "dex_made_utc": dex.get("made_utc"), "science": dex.get("science"), "order": list(C.ORDER),
            "letters": LETTERS,
            "counts": {"zones": len(zones), "laws": sum(z["laws"] for z in zones), "laws_read": len(laws),
                       "read_at_two_sizes": sum(1 for v in laws.values() if v["above"]),
                       "classes_916": len(classes)},
            "classes_916": dict(classes.most_common()), "laws": dict(sorted(laws.items())), "zones": zones}


def raw_dex(path) -> tuple[bytes, str]:
    path = Path(path)
    if path.is_file() and path.suffix == ".json":
        return path.read_bytes(), f"{path.parent.name}/{path.name}" if path.parent.name else path.name
    from graph_scale_dynamics.operations import dex as D
    found = D.files(path, (D.NAME,))
    if D.NAME not in found:
        raise ValueError(f"{path} holds no dex")
    return found[D.NAME], next((path.name[:-len(end)] for end in archives.ENDINGS if path.name.endswith(end)),
                               path.name)


def written(path: Path, *, study: str) -> dict:
    raw, name = raw_dex(path)
    return record_of(json.loads(raw), study=study, name=name, sha256=hashlib.sha256(raw).hexdigest())


def differences(record: dict, dex: dict) -> dict:
    again = record_of(dex, study=record["study"], name="", sha256="")
    mine, theirs = record["laws"], again["laws"]
    out = {"missing": sorted(set(mine) - set(theirs)), "new": sorted(set(theirs) - set(mine)),
           "words": [], "above": [], "class_916": []}
    for law in sorted(set(mine) & set(theirs)):
        for field in ("words", "above", "class_916"):
            if mine[law][field] != theirs[law][field] and (field != "above" or theirs[law]["above"] is not None):
                out[field].append({"law": law, "recorded": mine[law][field], "read": theirs[law][field]})
    return out
