from __future__ import annotations

from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-class-pushes-1"
KEY = "class_pushes"
BY = "class {name}: its central law, to the N limit"
SAID = ("once the zoning is done, one central law a class is pushed to the largest N it fits, in the classes' order: "
        "the deepest read of the central laws of the class's mapped zones, then the first zone; it stops where not one "
        "seed fits the push's room, at its ceiling, or where its next first chunk is priced over its budget")


WAITS = "a class's central law waits on the push list while a dex read in still has laws owed their check"


def is_class_push(entry: dict | None) -> bool:
    by = str((entry or {}).get("by") or "")
    return by.startswith("class ") and by.endswith(BY.split("}", 1)[1])


def waiting(state: dict | None) -> set[str]:
    from graph_scale_dynamics.operations import dex_check, push
    if not dex_check.unjudged(state):
        return set()
    return {str(entry["law"]) for entry in push.entries(state) if entry.get("law") and is_class_push(entry)}


def chosen(state: dict | None) -> list[dict]:
    from graph_scale_dynamics.operations import dex_groups, zone_search
    groups = (state or {}).get(dex_groups.STATE) or {}
    found = groups.get("found") or {}
    named = found.get("zone_class") or {}
    zone_of = dex_groups.zone_of(state)
    reached = {str(e.get("law")): int(e.get("at_n") or 0) for e in (state or {}).get("pushed_done") or []}
    by_class: dict[str, list[dict]] = {}
    for zone in zone_search.zones(state):
        central = zone.get("central") or {}
        if not central.get("law") or zone.get("stage") != "mapped":
            continue
        number = zone_of.get(str(zone.get("centre")))
        name = named.get(str(number)) if number is not None else None
        if not name:
            continue
        law = str(central["law"])
        by_class.setdefault(str(name), []).append({"law": law, "of": central.get("of"), "label": central.get("label"),
                                                   "zone": int(number), "reached": reached.get(law, 0)})
    order = [str(entry.get("name")) for entry in found.get("classes") or []]
    order += sorted(name for name in by_class if name not in order)
    out = []
    for name in order:
        held = by_class.get(name)
        if not held:
            continue
        best = max(held, key=lambda entry: (entry["reached"], -entry["zone"]))
        out.append(dict(best, **{"class": name}))
    return out


def to_of(state: dict | None) -> int | None:
    from graph_scale_dynamics.operations import zone_search
    found = zone_search.planned(state, "class_push_to", None)
    return int(found) if found else None


def keep(state: dict) -> int:
    from graph_scale_dynamics.operations import focus, push, zoning
    if focus.by_hand(state) or not ((state.get(zoning.KEY) or {}).get("done")):
        return 0
    kept = state.setdefault(KEY, {"contract": CONTRACT, "said": SAID, "classes": {}})
    added = 0
    for entry in chosen(state):
        if entry["class"] in kept["classes"]:
            continue
        by = BY.format(name=entry["class"])
        listed = next((held for held in state.get(push.KEY) or [] if held.get("law") == entry["law"]), None)
        until = to_of(state)
        if listed is not None:
            listed.pop("until", None)
            if until:
                listed["until"] = until
            listed["by"] = by
        else:
            state["pushed_done"] = [done for done in state.get("pushed_done") or [] if done.get("law") != entry["law"]]
            push.add(state, entry["law"], str(entry.get("of")), entry.get("label"), by=by, until=until)
        kept["classes"][entry["class"]] = {"law": entry["law"], "label": entry.get("label"), "zone": entry["zone"],
                                           "from_n": entry["reached"] or None, "at": utc_now()}
        added += 1
    if added:
        state.setdefault("events", []).append({"at": utc_now(), "class_pushes": added,
                                               "why": "the zoning is done: one central law a class to the N limit"})
    return added


__all__ = ["BY", "CONTRACT", "KEY", "SAID", "WAITS", "chosen", "is_class_push", "keep", "to_of", "waiting"]
