from __future__ import annotations

from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-zoning-1"
KEY = "zoning"
PARKED, MAPPED, ALONE, ON_PAPER, LEFT, UNREAD = "parked", "mapped", "alone", "on paper", "left", "not read"
PASSED = "passed over"
CENTRAL = "central"
CANNOT = "cannot run here"
STATUSES = (PARKED, MAPPED, ALONE, ON_PAPER, PASSED, CANNOT, LEFT, UNREAD)
DONE = (PARKED, MAPPED, ALONE, ON_PAPER, PASSED, CANNOT)
WORDS = {PARKED: "its class keeps a lattice or reads nothing: no zone drawn",
         MAPPED: "in a zone searched and mapped: its centre, a law read alike to it, or of its candidate zone",
         ALONE: "its zone was searched and no zone stood around its centre",
         ON_PAPER: "its term set is forced on paper: written down, never run",
         PASSED: "passed over by the choice of zones: inside a zone already mapped, the central law of one, or "
                 "nothing left to draw a zone around",
         CENTRAL: "the central law of a zone the register holds: a reading inside its zone, zoned with it",
         CANNOT: "this folder's design leaves out something its make-up holds: kept as recorded, run by nothing here",
         LEFT: "its zone waits to be searched, or is being searched",
         UNREAD: "the check has not read it, or denied it"}
LISTED = 12


def on_paper(state: dict | None) -> set[str]:
    out: set[str] = set()
    for entry in ((state or {}).get("zone_chosen") or {}).get("paper") or []:
        out.update(str(law) for law in entry.get("members") or [] if law)
        if entry.get("centre"):
            out.add(str(entry["centre"]))
    return out


def nothing_to_choose(state: dict | None) -> bool:
    chosen = (state or {}).get("zone_chosen")
    current = (state or {}).get("current") or {}
    from graph_scale_dynamics.operations import focus
    busy = bool(current) and current.get("stage") not in focus.ENDED
    return chosen is not None and chosen.get("chosen") is None and not busy and not (state or {}).get("aside")


def passed(state: dict | None, zone: dict) -> bool:
    from graph_scale_dynamics.operations import dex_groups
    if zone.get("status") != dex_groups.WAITING:
        return False
    from graph_scale_dynamics.operations import dex_check
    over = (state or {}).get("passed_over") or {}
    paper = on_paper(state)
    unrunnable = dex_check.cannot(state)
    laws = [str(law) for law in zone.get("laws") or []]
    return nothing_to_choose(state) or (bool(laws) and all(law in over or law in paper or law in unrunnable
                                                           for law in laws))


def of_laws(state: dict | None) -> dict[str, str]:
    from graph_scale_dynamics.operations import dex_check, dex_groups, study_seed
    gone = study_seed.let_go(state)
    checked = {law: entry for law, entry in ((((state or {}).get(dex_check.STATE) or {}).get("laws") or {})).items()
               if str(law) not in gone}
    grouped = dex_groups.reading(state) or {}
    out = {str(law): UNREAD for law in checked}
    paper = on_paper(state)
    for law in paper:
        if law in out:
            out[law] = ON_PAPER
    for zone in grouped.get("zones") or []:
        status = zone.get("status")
        word = (PARKED if status == dex_groups.PARKED else
                PASSED if passed(state, zone) else
                LEFT if status in (dex_groups.WAITING, dex_groups.SEARCHING) else
                MAPPED if zone.get("stage") == "mapped" else ALONE)
        for law in zone.get("laws") or []:
            out[str(law)] = ON_PAPER if word == PASSED and str(law) in paper else word
    from graph_scale_dynamics.operations import register
    for law in register.central_laws(state):
        if out.get(law) == UNREAD:
            out[law] = CENTRAL
    for law in dex_check.cannot(state):
        if law in out:
            out[law] = CANNOT
    return out


NO_ZONE_WORDS = ("read in and judged, but in no zone once the classing had nothing left to read: let go, or with no "
                 "class its starts could give; named, and no longer waited for")


def classed(state: dict | None) -> bool:
    from graph_scale_dynamics.operations import dex_groups
    second = (((state or {}).get(dex_groups.STATE) or {}).get(dex_groups.SECOND)) or {}
    return not int(second.get("waiting") or 0) and (bool(second.get("done_utc")) or not second)


def reading(state: dict | None) -> dict | None:
    from graph_scale_dynamics.operations import dex_check, dex_groups, zone_live
    if not dex_check.first(state):
        return None
    laws = of_laws(state)
    grouped = dex_groups.reading(state) or {}
    zones = grouped.get("zones") or []
    offered = [zone for zone in zones if zone.get("status") != dex_groups.PARKED]
    left = [zone for zone in offered if zone.get("status") in (dex_groups.WAITING, dex_groups.SEARCHING)
            and not passed(state, zone)]
    by = {status: sum(1 for word in laws.values() if word == status) for status in STATUSES if status != CANNOT}
    for word in (CENTRAL, CANNOT):
        if word in laws.values():
            by[word] = sum(1 for found in laws.values() if found == word)
    checked = (state or {}).get(dex_check.STATE) or {}
    grouped_yet = bool(zones)
    denied = {str(law) for law, entry in (checked.get("laws") or {}).items() if entry.get("verdict") == "denied"}
    settled = bool(laws) and grouped_yet and checked.get("done_utc") is not None and not left \
        and not (state or {}).get("aside")
    nowhere = sorted(law for law, word in laws.items() if word == UNREAD and law not in denied)
    done = settled and (by[UNREAD] <= len(denied) or classed(state))
    over = [zone for zone in offered if passed(state, zone)]
    searched = [zone for zone in offered if zone not in left and zone not in over]
    since = zone_live.when(checked.get("done_utc"))
    now = zone_live.when(utc_now())
    hours = None if since is None or now is None else max(0.0, (now - since).total_seconds() / 3600.0)
    pace = None if not hours or not searched else len(searched) / hours
    searching = [zone for zone in left if zone.get("status") == dex_groups.SEARCHING]
    return {"contract": CONTRACT, "laws": len(laws), "by": by, "words": dict(WORDS),
            "zones": {"offered": len(offered), "searched": len(searched),
                      "mapped": sum(1 for zone in searched if zone.get("stage") == "mapped"), "left": len(left),
                      "passed_over": len(over), "searching": len(searching),
                      "waiting": len(left) - len(searching)},
            "now": [{"zone": zone["number"], "place": offered.index(zone) + 1, "of": len(offered),
                     "class": zone.get("name"), "laws": len(zone.get("laws") or [])} for zone in searching],
            "left": [{"zone": zone["number"], "class": zone.get("name"), "laws": len(zone.get("laws") or []),
                      "status": zone.get("status")} for zone in left[:LISTED]],
            "done": done, "since_utc": checked.get("done_utc"),
            "in_no_zone": {"laws": len(nowhere), "listed": [law[:12] for law in nowhere[:LISTED]],
                           "words": NO_ZONE_WORDS} if done and nowhere else None,
            "hours": None if hours is None else round(hours, 2),
            "zones_an_hour": None if pace is None else round(pace, 2),
            "hours_left": None if not pace or done else round(len(left) / pace, 1),
            "said": said(by, len(left), done, None if not pace or done else len(left) / pace,
                         len(nowhere) if done else 0)}


def said(by: dict, left: int, done: bool, hours_left: float | None, nowhere: int = 0) -> str:
    parts = ", ".join(f"{by[status]:,} {status}" for status in DONE + (CENTRAL,) if by.get(status))
    if done:
        named = f"; {nowhere:,} in no zone" if nowhere else ""
        return f"the zoning is done: every law is {parts or 'accounted for'}{named}"
    more = f"; {by[LEFT]:,} laws in {left} zone{'' if left == 1 else 's'} left" if left else ""
    unread = f"; {by[UNREAD]:,} not read yet" if by.get(UNREAD) else ""
    pace = f", about {hours_left:.1f} h at the pace so far" if hours_left is not None else ""
    return f"the zoning: {parts or 'no law placed yet'}{more}{pace}{unread}"


def keep(state: dict) -> dict | None:
    found = reading(state)
    if found is None:
        return None
    was = state.get(KEY) or {}
    found["done_utc"] = was.get("done_utc") if found["done"] and was.get("done_utc") else (utc_now() if found["done"] else None)
    if found["done"] and not was.get("done"):
        state.setdefault("events", []).append({"at": utc_now(), "zoning": "done", "why": found["said"]})
    state[KEY] = found
    return found


__all__ = ["ALONE", "CANNOT", "CENTRAL", "CONTRACT", "DONE", "KEY", "LEFT", "MAPPED", "ON_PAPER", "PARKED", "PASSED", "STATUSES", "UNREAD",
           "WORDS", "keep", "nothing_to_choose", "of_laws", "on_paper", "passed", "reading", "said"]
