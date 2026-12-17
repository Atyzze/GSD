from __future__ import annotations

from graph_scale_dynamics.db.control_documents import study_mutation

from graph_scale_dynamics.db.control_documents import ControlDocument

import json
import time

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.observability import conditions as C

CONTRACT = "gsd-scouts-1"
KEY, HITS = "scouts", "hits"
SEEN_FLAG = "scouts_seen"
EVERY_SECONDS = 30.0
BUDGET = 24
BASE_N, UP_N, DEEP_N, HIT_TO = 4096, 16384, 65536, 262144
AT_ONCE = 16
LADDER = (64, 256, 1024, 4096, 16384, 65536, 262144, 1048576)
ERRORS = (ArithmeticError, KeyError, LookupError, TypeError, ValueError)
_LAST: dict[str, float] = {}


def plan_of(state: dict | None) -> dict | None:
    from graph_scale_dynamics.operations import dex_groups, focus, zone_search
    second = None if focus.by_hand(state) else dex_groups.second_plan(state)
    if second is None:
        return None
    return {"second": second, "up_n": int(second["n"]),
            "deep_n": int(zone_search.planned(state, "scout_to", DEEP_N)),
            "hit_to": int(zone_search.planned(state, "hit_to", HIT_TO)),
            "at_once": int(zone_search.planned(state, "scouts_at_once", AT_ONCE)),
            "wait_hours": float(second["wait_hours"])}


def seen(repo) -> dict[str, list[str]]:
    return ControlDocument(repo, SEEN_FLAG, default={}).read()


def hit_of(found: dict | None) -> list[dict]:
    starts = (found or {}).get("starts") or {}
    return [{"start": name, "d": starts[name].get("d"), "degree": starts[name].get("degree"),
             "giant": starts[name].get("giant")}
            for name in C.TWINS if name in starts and starts[name]["state"] == C.IS_ANOTHER]


def deeper_than(n: int, most: int) -> int | None:
    return next((size for size in LADDER if size > int(n) and size <= int(most)), None)


def name_of(repo, state: dict, campaign_id: str, law: str) -> str:
    from graph_scale_dynamics.operations import focus
    return (state.get("names") or {}).get(str(law)) or focus.label(repo, str(campaign_id), str(law))


def note_hit(repo, state: dict, law: str, of: str, n: int, found: dict, plan: dict, by: str) -> bool:
    from graph_scale_dynamics.operations import push
    made = hit_of(found)
    held = state.setdefault(HITS, [])
    known = next((entry for entry in held if entry["law"] == str(law)), None)
    if not made or (known is not None and int(known["n"]) >= int(n)):
        return False
    label = name_of(repo, state, of, law)
    entry = {"law": str(law), "of": str(of), "label": label, "n": int(n), "starts": made, "by": by, "at": utc_now()}
    if known is None:
        held.append(entry)
    else:
        known.update(entry)
    until = deeper_than(n, plan["hit_to"])
    first = made[0]
    said = (f"{C.said(first['start'])} reads {first['d']:g} at N={int(n):,}" if first.get("d") is not None
            else f"{C.said(first['start'])} reads above a line at N={int(n):,}")
    if until is not None and push.add(state, str(law), str(of), label, by=f"a lucky hit: {said}", until=until):
        entry["pushed_to"] = until
    state.setdefault("events", []).append({"at": utc_now(), "lucky_hit": label, "n": int(n), "why": said, "by": by,
                                           "pushed_to": entry.get("pushed_to")})
    return True


def search_laws(state: dict) -> list[tuple[str, int]]:
    from graph_scale_dynamics.operations import zone_search
    out = []
    searches = [(state.get("current") or {}).get("search")] + [held.get("search") for held in state.get("aside") or []]
    searches += [done.get("search") for done in state.get("done") or []]
    for search in searches:
        if not search:
            continue
        confirm = int(search.get("confirm_n") or UP_N)
        for entry in (search.get("off") or {}).values():
            if entry.get("law") and entry.get("verdict") is not None and not entry.get("unread"):
                out.append((str(entry["law"]), zone_search.JUDGE_N))
        for line in (search.get("lines") or {}).values():
            out += [(str(step["law"]), zone_search.JUDGE_N) for step in (line.get("steps") or {}).values()
                    if step.get("law") and step.get("verdict") in (zone_search.ALIKE, zone_search.OTHER)]
        for edge in (search.get("edges") or {}).values():
            if edge.get("held") is not None and not edge.get("unread"):
                out += [(str(law), confirm) for law in (edge.get("lo_law"), edge.get("hi_law")) if law]
    return out


def from_searches(repo, state: dict, plan: dict, budget: int) -> int:
    from graph_scale_dynamics.operations import dex_groups
    campaign = str((state.get("campaigns") or {}).get("E") or "")
    if not campaign:
        return 0
    held = seen(repo)
    mine = set(held.get(campaign) or [])
    looked = 0
    for law, n in search_laws(state):
        key = f"{law[:12]}:{n}"
        if key in mine:
            continue
        if looked >= budget:
            break
        mine.add(key)
        looked += 1
        chains = dex_groups.chains_of(repo, campaign, law)
        found = dex_groups.conditions_of(repo, campaign, law, n, chains) if chains else None
        if found and int(found.get("n") or 0) == int(n):
            note_hit(repo, state, law, campaign, n, found, plan, "a law a zone search ran")
    if looked:
        held[campaign] = sorted(mine)
        repo.set_flag(SEEN_FLAG, json.dumps(held, separators=(",", ":")))
    return looked


def blind_campaigns(repo) -> list[str]:
    from graph_scale_dynamics.operations import modes
    return [str(c["campaign_id"]) for c in repo.all_campaigns()
            if modes.kind_of(c.get("spec")) == modes.BLIND and not known_answers(c.get("spec"))
            and str(c.get("status") or "active") in ("active", "completed")]


def known_answers(spec: dict | None) -> bool:
    from graph_scale_dynamics.operations import standing_controls
    spec = spec or {}
    return str(spec.get("name") or "") == standing_controls.NAME or bool(spec.get("controls_criterion"))


def decided(repo, campaign_id: str, n: int) -> list[str]:
    return [str(row["candidate_id"]) for row in repo.conn.execute(
        "SELECT candidate_id FROM engine_decisions_latest WHERE campaign_id=? AND at_n>=? ORDER BY candidate_id",
        (str(campaign_id), int(n))).fetchall()]


def look(repo, state: dict, plan: dict, budget: int) -> int:
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.operations import dex_groups, focus, zone_search
    held = state[KEY]
    name = S.in_force(state)
    marks = seen(repo)
    waiting = sum(1 for entry in held["up"].values() if not entry.get("above"))
    looked = 0
    for campaign in blind_campaigns(repo):
        mine = set(marks.get(campaign) or [])
        for law in decided(repo, campaign, BASE_N):
            if law[:12] in mine:
                continue
            if looked >= budget:
                break
            chains = dex_groups.chains_of(repo, campaign, law)
            found = dex_groups.conditions_of(repo, campaign, law, BASE_N, chains) if chains else None
            looked += 1
            if not found or int(found.get("n") or 0) != BASE_N:
                mine.add(law[:12])
                continue
            role = S.class_of(name, found)[0]
            held["looked"] = int(held.get("looked") or 0) + 1
            note_hit(repo, state, law, campaign, BASE_N, found, plan, "a law drawn blind")
            if role in C.PARKED_WHOLE:
                mine.add(law[:12])
                continue
            if waiting >= plan["at_once"]:
                continue
            spec = focus._spec_of(repo, campaign, law)
            zone_search.bought(repo, zone_search.edges_campaign(repo, state), spec, plan["up_n"],
                               seeds=plan["second"]["seeds"])
            held["up"][law] = {"of": campaign, "at": utc_now(), "label": focus.label(repo, campaign, law),
                               "class": S.named(name, found), "states": {s: cell["state"]
                                                                        for s, cell in found["starts"].items()}}
            waiting += 1
            mine.add(law[:12])
        marks[campaign] = sorted(mine)
    if looked:
        repo.set_flag(SEEN_FLAG, json.dumps(marks, separators=(",", ":")))
    return looked


def rise(repo, state: dict, plan: dict) -> int:
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.operations import dex_groups, push, zone_search
    held = state[KEY]
    name = S.in_force(state)
    campaign = str((state.get("campaigns") or {}).get("E") or "")
    risen = 0
    for law, entry in held["up"].items():
        if entry.get("above") or not campaign:
            continue
        above = dex_groups.above_of(repo, campaign, law, plan["second"])
        if above is None and dex_groups.hours_since(entry["at"]) > plan["wait_hours"]:
            above = {"n": plan["up_n"], "read": False, "states": {},
                     "why": zone_search.why_not_whole(repo, campaign, law, plan["up_n"]) or "its reading did not come"}
        if above is None:
            continue
        entry["above"] = above
        risen += 1
        view = {"n": BASE_N, "starts": {s: {"state": word, "flags": []} for s, word in entry["states"].items()},
                "above": above}
        key = S.class_of(name, view)
        entry["settled"] = S.class_name(key)
        if above.get("read"):
            top = {"n": plan["up_n"], "starts": {s: {"state": word, "d": (above.get("d") or {}).get(s),
                                                     "degree": (above.get("degree") or {}).get(s)}
                                                 for s, word in above["states"].items()}}
            note_hit(repo, state, law, campaign, plan["up_n"], top, plan, "a scout at its second size")
        if above.get("read") and key[0] not in C.PARKED_WHOLE and plan["deep_n"] > plan["up_n"]:
            if push.add(state, str(law), campaign, entry.get("label"),
                        by=f"a scout whose words hold at N={plan['up_n']:,}: {entry['settled']}", until=plan["deep_n"]):
                entry["pushed_to"] = plan["deep_n"]
                state.setdefault("events", []).append({"at": utc_now(), "scout_pushed": entry.get("label"),
                                                       "to": plan["deep_n"], "why": entry["settled"]})
    return risen


def words(state: dict) -> str | None:
    held = (state or {}).get(KEY)
    if not held:
        return None
    up = held.get("up") or {}
    read = sum(1 for entry in up.values() if entry.get("above"))
    deep = sum(1 for entry in up.values() if entry.get("pushed_to"))
    hits = len((state or {}).get(HITS) or [])
    return (f"scouts: {int(held.get('looked') or 0):,} blind laws looked at at N={BASE_N:,}, {len(up):,} taken to "
            f"N={UP_N:,} ({read:,} read), {deep:,} pushed on; {hits:,} lucky hit{'' if hits == 1 else 's'}")


def keep(repo, state: dict, *, budget: int = BUDGET) -> dict | None:
    plan = plan_of(state)
    if plan is None:
        return None
    held = state.setdefault(KEY, {"contract": CONTRACT, "up": {}, "looked": 0, "since_utc": utc_now()})
    found = {"searched": from_searches(repo, state, plan, budget), "looked": look(repo, state, plan, budget),
             "risen": rise(repo, state, plan)}
    held["said"] = words(state)
    return found if any(found.values()) else None


@study_mutation
def tick(repo, *, now: float | None = None, force: bool = False) -> dict | None:
    from graph_scale_dynamics.operations import focus
    state = focus.load(repo)
    if not state or state.get("stopped") or plan_of(state) is None:
        return None
    clock = time.monotonic() if now is None else float(now)
    if not force and clock - _LAST.get(str(state["study"]), -1e18) < EVERY_SECONDS:
        return None
    _LAST[str(state["study"])] = clock
    from graph_scale_dynamics.operations import universality
    found = keep(repo, state)
    classed = universality.keep(repo, state)
    if found or classed:
        focus.save(repo, state)
    return dict(found or {}, universality=classed) if found or classed else None


__all__ = ["BASE_N", "CONTRACT", "DEEP_N", "ERRORS", "HITS", "HIT_TO", "KEY", "SEEN_FLAG", "UP_N", "blind_campaigns",
           "decided", "deeper_than", "from_searches", "hit_of", "keep", "known_answers", "look", "name_of", "note_hit",
           "plan_of", "rise", "search_laws", "seen", "tick", "words"]
