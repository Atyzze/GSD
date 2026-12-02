from __future__ import annotations

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.operations import focus as F

CONTRACT = "gsd-focus-step-1"


def _zone_part(held: dict | None) -> str:
    from graph_scale_dynamics.operations import step_parts
    held = held or {}
    return f"{step_parts.ZONE} {held.get('label') or str(held.get('law'))[:12]}"


def _aside_of(state: dict, law: str) -> dict | None:
    from graph_scale_dynamics.operations import zone_search
    return next((held for held in zone_search.aside(state) if held.get("law") == law), None)


COUNT, CANNOT, PASSING = "the zoning's count", "reading what this folder cannot run", "the passing over after"


CLASSES = "the classes' pushes"


def _counted(repo, state: dict) -> None:
    from graph_scale_dynamics.operations import class_pushes, step_parts, zoning
    step_parts.guarded(repo, state, COUNT, lambda: zoning.keep(state), undo=False)
    step_parts.guarded(repo, state, CLASSES, lambda: class_pushes.keep(state), undo=False)


def _checkpoint(repo, state: dict) -> None:
    _counted(repo, state)
    F.save(repo, state)


def _advance_aside(repo, state: dict, law: str) -> int:
    from graph_scale_dynamics.operations import zone_search
    held = _aside_of(state, law)
    if held is None:
        return 0
    added = zone_search.advance(repo, state, held)
    if held["stage"] in F.ENDED:
        state[zone_search.ASIDE].remove(held)
        F._finish(repo, state, held)
    return added


def _advance_current(repo, state: dict) -> int:
    from graph_scale_dynamics.operations import zone_search
    current = state["current"]
    added = F.advance(repo, state)
    if current.get("search") is not None and current["stage"] not in F.ENDED:
        zone_search.step_aside(repo, state, current)
    return added


def _held_of(state: dict, law: str) -> dict | None:
    current = state.get("current") or {}
    return state["current"] if current.get("law") == law else _aside_of(state, law)


def _end_failing(repo, state: dict, law: str, part: str) -> bool:
    from graph_scale_dynamics.operations import step_parts, zone_search
    entry = step_parts.failing(state).get(part)
    held = _held_of(state, law)
    if entry is None or held is None or held.get("search") is None:
        return False
    if step_parts.hours_failing(entry) <= zone_search.wait_hours(state):
        return False
    why = f"its search {step_parts.said(entry)}; given up after {zone_search.wait_hours(state):g} h"

    def end() -> bool:
        found = _held_of(state, law)
        F._end(state, found, F.UNCONFIRMED, why)
        if found in zone_search.aside(state):
            state[zone_search.ASIDE].remove(found)
        F._finish(repo, state, found)
        step_parts.clear(state, part)
        return True

    return bool(step_parts.guarded(repo, state, f"the ending of {part}", end, default=False))


def _not_started(repo, state: dict, chosen: dict | None, part: str) -> bool:
    from graph_scale_dynamics.operations import dex_check, step_parts
    entry = step_parts.failing(state).get(part)
    if entry is None or int(entry.get("times") or 0) < step_parts.GIVEN_UP_AFTER:
        return False
    why = f"{step_parts.said(entry)}; passed over after {step_parts.GIVEN_UP_AFTER} tries"
    if dex_check.taken(state) is not None:
        dex_check.not_begun(repo, state, why)
    elif chosen is not None:
        law = str(chosen["candidate_id"])
        state.setdefault("skipped", {})[law] = {"at": utc_now(), "label": chosen.get("label"),
                                               "why": f"it could not be started: {why}"}
        state["events"].append({"at": utc_now(), "skipped": chosen.get("label") or law, "why": why[:300]})
    else:
        return False
    step_parts.clear(state, part)
    return True


def _start_next(repo, state: dict, ranked: list) -> dict | None:
    from graph_scale_dynamics.operations import step_parts
    choice = {}

    def choose() -> bool:
        choice["law"] = F._chosen(repo, state, None, ranked)
        return True

    if not step_parts.guarded(repo, state, step_parts.NEXT, choose, default=False):
        step_parts.guarded(repo, state, f"{PASSING} {step_parts.NEXT}",
                           lambda: _not_started(repo, state, None, step_parts.NEXT), default=False)
        return None
    chosen = choice["law"]
    if chosen is None:
        return None
    part = f"the start of {chosen.get('label') or chosen.get('code') or str(chosen['candidate_id'])[:12]}"
    began = step_parts.guarded(repo, state, part, lambda: F.start_next(repo, state, chosen=chosen, ranked=ranked) is not None,
                               default=False)
    if not began:
        step_parts.guarded(repo, state, f"{PASSING} {part}", lambda: _not_started(repo, state, chosen, part),
                           default=False)
        return None
    return state.get("current")


def _shown(repo, state: dict, ranked: list) -> None:
    from graph_scale_dynamics.operations import zone_search
    state["depths"] = {law: dict(F.depth_of(repo, state, law, entry["of"]), label=entry["label"], of=entry["of"])
                       for law, entry in state["contenders"].items()}
    for law, entry in F.depth_ceilings(repo, state).items():
        if law in state["depths"]:
            state["depths"][law]["ceiling"] = entry
    state["queue"] = F.queue_of(state, ranked)
    state["lists"] = F.lists_of(repo, state, ranked)
    if state.get("current") and state["current"].get("stage") not in F.ENDED:
        state["current"]["depth"] = state["current"].get("depth") or (state["depths"].get(state["current"]["law"]) or {})
        state["current"]["needs"] = F.needs(state, state["current"])
        stamped = state["current"].setdefault("needs_at", {})
        for need in state["current"]["needs"]:
            if need["done"]:
                stamped.setdefault(need["what"], utc_now())
            else:
                stamped.pop(need["what"], None)
    for held in zone_search.aside(state):
        held["needs"] = F.needs(state, held)
    state["waits"] = F.waits_of(repo, state)
    for held in [state.get("current")] + list(state.get("aside") or []):
        if held and held.get("search"):
            zone_search.named(state, held)
    F.recoded(repo, state)
    state["typical"] = F.typical_of(repo, state)


def run(repo, state: dict) -> dict:
    from graph_scale_dynamics.operations import dex_check, step_parts, zone_search
    F.renew_depth(repo, state)
    F.tidy_depth(repo, state)
    ranked = [] if dex_check.waiting(state) else F.best(repo, state["study"])
    F.set_aside(repo, state, ranked)
    added = len(F.contenders(repo, state, ranked))
    step_parts.guarded(repo, state, CANNOT, lambda: dex_check.cannot_run(repo, state), undo=False)
    for law in [str(held.get("law")) for held in zone_search.aside(state)]:
        part, ended = _zone_part(_aside_of(state, law)), len(state["done"])
        added += step_parts.guarded(repo, state, part, lambda: _advance_aside(repo, state, law), default=0)
        _end_failing(repo, state, law, part)
        if len(state["done"]) != ended:
            _checkpoint(repo, state)
    current = state.get("current")
    if current is not None and current["stage"] not in F.ENDED:
        law, part = str(current["law"]), _zone_part(current)
        added += step_parts.guarded(repo, state, part, lambda: _advance_current(repo, state), default=0)
        if _end_failing(repo, state, law, part):
            _checkpoint(repo, state)
        current = state.get("current")
    if current is not None and current["stage"] in F.ENDED:
        step_parts.guarded(repo, state, f"the ending of {_zone_part(current)}",
                           lambda: F._finish(repo, state, state["current"]))
        if state.get("current") is None:
            _checkpoint(repo, state)
    if state.get("current") is None:
        current = _start_next(repo, state, ranked)
        added += len(current["points"]) if current else 0
    current = state.get("current")
    added += 1 if F.depth_next(repo, state, ranked) else 0
    state["zone_first"] = F.zone_first(repo, state)
    step_parts.guarded(repo, state, step_parts.SHOWN, lambda: _shown(repo, state, ranked), undo=False)
    state["events"] = state["events"][-200:]
    _counted(repo, state)
    F.note_parts(repo, state)
    F.save(repo, state)
    return {"stage": (current or {}).get("stage"), "added": added, "label": (current or {}).get("label")}


__all__ = ["CONTRACT", "run"]
