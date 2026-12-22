from __future__ import annotations

CONTRACT = "gsd-dex-history-1"
GROWTH = ("laws", "readings", "zones", "classes", "chains", "verified")
KEPT_WRITES = 200
CLASSES_SHOWN = 60


def _earlier(a: str | None, b: str | None) -> str | None:
    return min(v for v in (a, b) if v) if (a or b) else None


def _later(a: str | None, b: str | None) -> str | None:
    return max(v for v in (a, b) if v) if (a or b) else None


def _node() -> dict:
    return {"first_utc": None, "last_utc": None, "runs": 0, "seeds": set(), "certified": set(), "refused": set()}


def time_of(row: dict) -> tuple[str | None, bool]:
    if row.get("recorded_utc"):
        return str(row["recorded_utc"]), True
    from graph_scale_dynamics.domain import clock
    from graph_scale_dynamics.infrastructure import archives
    for named in (row.get("source"), row.get("via")):
        found = clock.utc_of_name(archives.stem(named or ""))
        if found is not None:
            return clock.utc_text(found), False
    return None, False


def _note(node: dict, row: dict) -> None:
    utc, exact = time_of(row)
    node["dated_by_source"] = node.get("dated_by_source", 0) + (0 if exact else 1)
    node["first_utc"], node["last_utc"] = _earlier(node["first_utc"], utc), _later(node["last_utc"], utc)
    node["runs"] += 1
    seed = row.get("seed")
    node["seeds"].add(seed)
    if row.get("certified") is True:
        node["certified"].add(seed)
    elif row.get("certified") is False:
        node["refused"].add(seed)


def _closed(node: dict) -> dict:
    return {"first_utc": node["first_utc"], "last_utc": node["last_utc"], "runs": node["runs"],
            "dated_by_source": int(node.get("dated_by_source") or 0),
            "seeds": len(node["seeds"]), "certified_seeds": len(node["certified"]),
            "refused_seeds": len(node["refused"])}


def _verified(entry: dict) -> dict:
    checks = [check for check in entry.get("verified") or [] if isinstance(check, dict) and int(check.get("agree") or 0)]
    times = sorted(str(check["at"]) for check in checks if check.get("at"))
    return {"times": len(checks), "first_verified_utc": times[0] if times else None,
            "last_verified_utc": times[-1] if times else None,
            "by": sorted({f"build {check.get('build')} under {check.get('rule')}" for check in checks
                          if check.get("build") is not None and check.get("rule")})}


def class_of(entry: dict) -> str | None:
    from graph_scale_dynamics.observability import schemes as S
    found = entry.get("conditions") or {}
    if not found.get("starts"):
        return None
    try:
        return S.class_name(S.class_of(S.DEFAULT, found))
    except (KeyError, TypeError, ValueError):
        return None


def tree(dex: dict) -> dict:
    laws: dict[str, dict] = {}
    for row in dex.get("chains") or []:
        if not row.get("ran") or row.get("n") is None or row.get("law") is None:
            continue
        law = laws.setdefault(str(row["law"]), {"node": _node(), "sizes": {}})
        size = law["sizes"].setdefault(int(row["n"]), {"node": _node(), "starts": {}})
        start = size["starts"].setdefault(str(row.get("chain")), _node())
        for node in (law["node"], size["node"], start):
            _note(node, row)
    entries = {str(entry.get("law")): entry for entry in dex.get("laws") or []}
    out_laws = {}
    for law, held in sorted(laws.items()):
        entry = entries.get(law) or {}
        out_laws[law] = dict(_closed(held["node"]), verified=_verified(entry), **{"class": class_of(entry)},
                             sizes={str(n): dict(_closed(size["node"]),
                                                 starts={name: _closed(node) for name, node in sorted(size["starts"].items())})
                                    for n, size in sorted(held["sizes"].items())})
    classes: dict[str, dict] = {}
    for law, found in out_laws.items():
        name = found.get("class")
        if not name:
            continue
        held = classes.setdefault(name, {"class": name, "first_utc": None, "laws": []})
        held["first_utc"] = _earlier(held["first_utc"], found["first_utc"])
        held["laws"].append([law, found["first_utc"]])
    ordered = sorted(classes.values(), key=lambda c: (c["first_utc"] or "~", c["class"]))
    for held in ordered:
        held["laws"].sort(key=lambda pair: (pair[1] or "~", pair[0]))
    return {"contract": CONTRACT, "made_utc": dex.get("made_utc"), "laws": out_laws, "classes": ordered,
            "first_utc": min((f["first_utc"] for f in out_laws.values() if f["first_utc"]), default=None),
            "last_utc": max((f["last_utc"] for f in out_laws.values() if f["last_utc"]), default=None)}


def of_written(document: dict, chains: list[dict]) -> dict:
    laws = [dict(entry, law=law) for zone in document.get("zones") or [] for law, entry in (zone.get("laws") or {}).items()]
    return tree({"made_utc": document.get("made_utc"), "chains": chains, "laws": laws})


def of_path(path) -> dict:
    import gzip
    import json
    from graph_scale_dynamics.operations import dex as D
    found = D.files(path, (D.NAME, D.CHAINS))
    if D.NAME not in found:
        raise ValueError(f"{path} holds no dex")
    chains = [json.loads(line) for line in gzip.decompress(found.get(D.CHAINS) or b"").decode("utf-8").splitlines()
              if line.strip()] if found.get(D.CHAINS) else []
    return of_written(json.loads(found[D.NAME]), chains)


def growth(before: list[dict] | None, counts: dict, *, utc: str, path: str) -> list[dict]:
    written = list(before or [])
    written.append({"utc": utc, "path": path, **{key: int(counts.get(key) or 0) for key in GROWTH}})
    return written[-KEPT_WRITES:]


def since(written: list[dict]) -> dict | None:
    if len(written) < 2:
        return None
    last, before = written[-1], written[-2]
    return {"from_utc": before["utc"], **{key: int(last.get(key) or 0) - int(before.get(key) or 0) for key in GROWTH}}


def classes_in_order(found: dict) -> list[list]:
    return [[held["class"], held["first_utc"], len(held["laws"])] for held in found["classes"][:CLASSES_SHOWN]]


__all__ = ["CONTRACT", "GROWTH", "class_of", "classes_in_order", "growth", "of_path", "of_written", "since",
           "time_of", "tree"]
