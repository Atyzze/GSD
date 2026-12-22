from __future__ import annotations

CONTRACT = "gsd-focus-folds-1"
FOLDS = {
    "done": ("focus", "done"),
    "queue": ("focus", "queue"),
    "regions": ("focus", "regions"),
    "seeded": ("focus", "seeded"),
    "dex_laws": ("focus", "dex_check", "laws"),
    "zones_done": ("focus", "dex_check", "zones"),
    "differs": ("groups", "differs"),
    "outcomes": ("groups", "found", "outcomes"),
    "unread": ("groups", "unread"),
    "made": ("groups", "made"),
    "unsettled": ("groups", "unsettled"),
    "classes": ("groups", "classes"),
    "alone": ("groups", "zones"),
    "pushes_ended": ("push", "done"),
    "classes_written": ("dex", "class_table", "classes"),
}
KEPT = {
    "alone": ("number", "status", "laws", "class"),
    "classes": ("number", "name", "parked"),
}
UNDRAWN = {("groups", "zones"): ("said", "words")}


def alone(zone) -> bool:
    return isinstance(zone, dict) and len(zone.get("laws") or []) == 1


def _picked(name: str, row) -> bool:
    return alone(row) if name == "alone" else isinstance(row, dict)


def _parent(payload: dict, path: tuple[str, ...], *, copy: bool):
    here = payload
    for key in path[:-1]:
        below = here.get(key) if isinstance(here, dict) else None
        if not isinstance(below, dict):
            return None
        if copy:
            below = dict(below)
            here[key] = below
        here = below
    return here if isinstance(here, dict) else None


def _fold(parent: dict, key: str, name: str) -> int | None:
    found = parent.get(key)
    if isinstance(found, dict):
        if not found:
            return None
        parent[key] = {}
        return len(found)
    if not isinstance(found, list) or not found:
        return None
    if name not in KEPT:
        parent[key] = []
        return len(found)
    picked = [row for row in found if _picked(name, row)]
    if not picked:
        return None
    parent[key] = [dict({k: row[k] for k in KEPT[name] if k in row}, folded=True) if _picked(name, row) else row
                   for row in found]
    return len(picked)


def slim(payload: dict) -> dict:
    out = dict(payload)
    for path, keys in UNDRAWN.items():
        parent = _parent(out, path, copy=True)
        rows = None if parent is None else parent.get(path[-1])
        if isinstance(rows, list):
            parent[path[-1]] = [{k: v for k, v in row.items() if k not in keys} if isinstance(row, dict) else row
                                for row in rows]
    folded: dict[str, int] = {}
    for name, path in FOLDS.items():
        parent = _parent(out, path, copy=True)
        if parent is None:
            continue
        count = _fold(parent, path[-1], name)
        if count is not None:
            folded[name] = count
    if folded:
        out["folded"] = folded
    return out


def rows(payload: dict, name: str):
    if name not in FOLDS:
        raise ValueError(f"no fold named {name!r}: one of {', '.join(FOLDS)}")
    path = FOLDS[name]
    parent = _parent(payload, path, copy=False)
    found = None if parent is None else parent.get(path[-1])
    if isinstance(found, dict):
        return found
    if not isinstance(found, list):
        return []
    return [row for row in found if alone(row)] if name == "alone" else found


def fold(payload: dict, name: str) -> dict:
    found = rows(payload, name)
    return {"contract": CONTRACT, "name": name, "count": len(found), "rows": found}


__all__ = ["CONTRACT", "FOLDS", "KEPT", "UNDRAWN", "alone", "fold", "rows", "slim"]
