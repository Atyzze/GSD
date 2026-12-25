from __future__ import annotations

import json

from graph_scale_dynamics.domain.model import utc_now

FLAG = "fleet_mode"
PUSH, ZONE, BLIND = "push", "zone", "blind"
NAMES = {PUSH: "the N-push", ZONE: "the zone search", BLIND: "the blind ladder"}
ZONE_PARTS = ("N", "S", "E", "V")


def zone_work(state: dict) -> str | None:
    from graph_scale_dynamics.operations import dex_check, focus
    if dex_check.first(state) and dex_check.records(state) and not state.get(dex_check.ZONE):
        return "the dex read in is being checked"
    current = state.get("current") or {}
    if current and current.get("stage") not in focus.ENDED:
        return f"{current.get('label') or str(current.get('law'))[:12]} is in focus"
    aside = [held for held in state.get("aside") or [] if held.get("stage") not in focus.ENDED]
    if aside:
        return f"{aside[0].get('label') or str(aside[0].get('law'))[:12]} has its edges read"
    if dex_check.taken(state):
        return "a zone is chosen and waits to be taken"
    from graph_scale_dynamics.operations import register
    again = register.verifying(state)
    if again:
        return f"{len(again)} zone{'' if len(again) == 1 else 's'} of the register read again here"
    owed = dex_check.unjudged(state)
    if owed:
        bundle, left = next(iter(owed.items()))
        return f"{left:,} law{'' if left == 1 else 's'} of {bundle} read in, read again here before the blind draw"
    return None


def kind_of(spec: dict | None) -> str:
    design = (spec or {}).get("study_design") or {}
    part = (design.get("focus") or {}).get("part")
    if design.get("kind") == "focus" and part in ZONE_PARTS or design.get("kind") == "seed":
        return ZONE
    if design.get("kind") == "focus" and part in ("D", "P"):
        return PUSH
    return BLIND


def drawn_blind(repo) -> set[str]:
    return {str(c["campaign_id"]) for c in repo.all_campaigns() if kind_of(c.get("spec")) == BLIND}


def waiting_in(repo) -> set[str]:
    conn = getattr(repo, "conn", None)
    if conn is None:
        return set()
    found = conn.execute(
        "SELECT DISTINCT campaign_id FROM jobs WHERE kind='simulate' AND status IN ('queued','leased') "
        "UNION SELECT DISTINCT campaign_id FROM analysis_queue WHERE status IN ('queued','leased')").fetchall()
    return {str(row["campaign_id"]) for row in found}


def compute(repo, state: dict | None) -> dict | None:
    from graph_scale_dynamics.operations import by_hand
    found = _compute(repo, state)
    return dict(found, names=by_hand.MODE_NAMES) if found is not None and by_hand.kept(state) else found


def _compute(repo, state: dict | None) -> dict | None:
    from graph_scale_dynamics.operations import push, push_ladder, push_reach
    if not state or state.get("stopped"):
        return None
    active = [c for c in repo.all_campaigns() if str(c.get("status") or "active") == "active"]
    by = {ZONE: [], BLIND: [], PUSH: []}
    for c in active:
        by[kind_of(c.get("spec"))].append(str(c["campaign_id"]))
    why = zone_work(state)
    beside = ZONE if why is not None else BLIND
    zone = by[ZONE] if why is not None else []
    waiting = waiting_in(repo) if why is None else set()
    held = [c for c in by[ZONE] if c in waiting]
    also = (f"; the runs left queued in {len(held)} zone campaign{'' if len(held) == 1 else 's'} are served "
            f"before the blind ladder" if held else "")
    first = push.ahead(state, {})
    if first is not None:
        camp = str(push_ladder.campaign(repo, state))
        label = (state["contenders"].get(first) or {}).get("label") or first[:12]
        side = [str(law) for law in state.get(push_ladder.SIDE) or [] if str(law) != str(first)]
        kept = push_reach.level_of(state, first)
        operator = pressed_push(state, first)
        return {"mode": PUSH, "campaigns": [camp] + [c for c in zone + held + by[BLIND] if c != camp],
                "laws": [first] + side, "beside": beside, "first": [c for c in zone if c != camp],
                "side_to": push_ladder.side_to(state), "room": kept, "pressed": operator,
                "why": f"{label} is first on the push list{'' if kept == push_reach.BOTH else ', with ' + push_reach.KEEPS[kept]}"
                       f"{PRESSED_WORDS if operator else ''}"
                       f"; {NAMES[beside]} runs beside it on what the push leaves free{also}"}
    if why is not None:
        return {"mode": ZONE, "campaigns": zone + by[BLIND], "first": zone, "beside": BLIND, "laws": [], "why": why}
    return {"mode": BLIND, "campaigns": held + by[BLIND], "laws": [], "why": f"no law is pushed and no zone has work{also}"}


PRESSED_WORDS = (", pushed by the operator: its seeds take a slot within seconds as a press does: what they did not start gives its slot "
                 "up first, the newest run of it, then the oldest of what they did, each saved")


def pressed_push(state: dict | None, law: str) -> dict | None:
    from graph_scale_dynamics.operations import push, push_ladder
    entry = next((e for e in push.entries(state) if str(e["law"]) == str(law)), None)
    if entry is None or entry.get("by") != push.BY_THE_OPERATOR:
        return None
    now = (state or {}).get(push_ladder.NOW) or {}
    mine = str(now.get("law")) == str(law)
    at_once = now.get("at_once") if mine else None
    return {"law": str(law), "at_once": int(at_once or push_ladder.SEEDS), "since": push.since_of(entry),
            "twins": [str(job) for job in (now.get("twins") or [])] if mine else []}


def first_campaigns(mode: dict | None) -> tuple[str, ...]:
    return tuple(str(c) for c in (mode or {}).get("first") or ())


def side_to(order: dict | None) -> int:
    from graph_scale_dynamics.scheduling.fleet_halves import EXTENSION_FROM_N
    return int((order or {}).get("side_to") or EXTENSION_FROM_N - 1)


def pushed_may_run(order: dict | None, law: str, n: int) -> bool:
    laws = [str(x) for x in (order or {}).get("laws") or []]
    if not laws:
        return True
    if str(law) not in laws:
        return False
    return laws.index(str(law)) == 0 or int(n) <= side_to(order)


def push_campaign(mode: dict | None) -> str | None:
    if not mode or mode.get("mode") != PUSH or not mode.get("campaigns"):
        return None
    return str(mode["campaigns"][0])


def zone_beside(mode: dict | None) -> bool:
    return bool(mode) and (mode.get("mode") == ZONE or (mode.get("mode") == PUSH and mode.get("beside") == ZONE))


def keep(repo, state: dict | None) -> dict | None:
    found = compute(repo, state)
    getter, setter = getattr(repo, "get_flag", None), getattr(repo, "set_flag", None)
    if not callable(getter) or not callable(setter):
        return found
    was = here(repo)
    if found is None:
        if was is not None:
            setter(FLAG, "")
        return None
    same = was is not None and all(was.get(k) == found.get(k)
                                   for k in ("mode", "campaigns", "first", "laws", "beside", "side_to", "room",
                                             "pressed", "names"))
    found["since"] = was["since"] if same and was.get("since") else utc_now()
    if not same or was.get("why") != found["why"]:
        setter(FLAG, json.dumps(found, sort_keys=True))
    return found


def here(repo) -> dict | None:
    getter = getattr(repo, "get_flag", None)
    if not callable(getter):
        return None
    try:
        found = json.loads(getter(FLAG, "") or "null")
    except (TypeError, ValueError):
        return None
    return found if isinstance(found, dict) and found.get("mode") in NAMES else None


def pushing(repo) -> dict | None:
    found = here(repo)
    if found is None or found["mode"] != PUSH or not found.get("campaigns") or not found.get("laws"):
        return None
    return {"campaign": push_campaign(found), "laws": [str(x) for x in found["laws"]], "host": True,
            "side_to": found.get("side_to"), "room": found.get("room"), "pressed": found.get("pressed")}


__all__ = ["BLIND", "FLAG", "NAMES", "PRESSED_WORDS", "PUSH", "ZONE", "compute", "drawn_blind", "first_campaigns",
           "here", "keep", "kind_of", "pressed_push", "push_campaign", "pushed_may_run", "pushing", "side_to",
           "waiting_in", "zone_beside", "zone_work"]
