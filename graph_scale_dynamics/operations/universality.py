from __future__ import annotations

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.domain.names import EXPONENTS

CONTRACT = "gsd-universality-1"
KEY = "universality"
READ_STATES = (C.IS_KEPT, C.IS_ANOTHER, C.IS_LINE)
FLOOR, SIGMAS = 0.10, 3.0


def side_of(rung: dict, start: str) -> dict:
    if start in C.TWINS:
        return rung.get(start) or {}
    return (rung.get("more_given") or {}).get(start) or {}


def card_of(chains: dict | None, found: dict | None, n: int) -> dict | None:
    rung = next((r for r in (chains or {}).get("rungs") or [] if int(r.get("n") or 0) == int(n)), None)
    if rung is None or not found or int(found.get("n") or 0) != int(n):
        return None
    starts = {}
    for name, cell in (found.get("starts") or {}).items():
        side = side_of(rung, name)
        starts[name] = {"state": cell["state"],
                        "exponents": {q: [(side.get(q) or {}).get("mean"), (side.get(q) or {}).get("se")]
                                      for q in EXPONENTS}}
    return {"n": int(n), "starts": starts}


def apart(a: list, b: list) -> bool:
    if a[0] is None or b[0] is None:
        return (a[0] is None) != (b[0] is None)
    noise = SIGMAS * (sum(float(x[1]) ** 2 for x in (a, b) if x[1] is not None) ** 0.5)
    return abs(float(a[0]) - float(b[0])) > max(FLOOR, noise)


def alike(a: dict, b: dict) -> tuple[bool, str]:
    for name in sorted(set(a["starts"]) | set(b["starts"])):
        mine, theirs = a["starts"].get(name), b["starts"].get(name)
        if mine is None or theirs is None:
            return False, f"{C.said(name)} read on one only"
        if mine["state"] != theirs["state"]:
            return False, f"{C.said(name)} {mine['state']} on one, {theirs['state']} on the other"
        if mine["state"] not in READ_STATES:
            continue
        for q in EXPONENTS:
            if apart(mine["exponents"][q], theirs["exponents"][q]):
                return False, (f"{C.said(name)} {q} {mine['exponents'][q][0]} against {theirs['exponents'][q][0]}")
    return True, "every start in the same state, and d_s, d_V and d_w within a tenth or three standard errors"


def signature(card: dict) -> list:
    out = []
    for name in C.ORDER:
        cell = card["starts"].get(name)
        if cell and cell["state"] in READ_STATES:
            out.append([name, cell["state"]] + [None if cell["exponents"][q][0] is None
                                                else round(float(cell["exponents"][q][0]), 2) for q in EXPONENTS])
    return out


def said_of(card: dict) -> str:
    parts = []
    for name, state, d_s, d_V, d_w in signature(card):
        numbers = ", ".join("no reading" if v is None else f"{v:g}" for v in (d_s, d_V, d_w))
        parts.append(f"{C.said(name)} {state} ({numbers})")
    return "; ".join(parts) if parts else "no start reads a dimension"


def grouped(cards: list[dict]) -> list[dict]:
    classes: list[dict] = []
    for card in cards:
        home = next((entry for entry in classes if alike(entry["first"], card)[0]), None)
        if home is None:
            home = {"first": card, "members": []}
            classes.append(home)
        home["members"].append(card)
    out = []
    for number, entry in enumerate(classes):
        members = entry["members"]
        out.append({"name": f"U{number + 1}", "laws": [m["label"] for m in members],
                    "zones": [m["zone"] for m in members],
                    "term_sets": sorted({m["terms"] for m in members}), "n": min(m["n"] for m in members),
                    "signature": signature(entry["first"]), "said": said_of(entry["first"])})
    return out


def deepest(repo, state: dict, law: str, of: str) -> tuple[str, dict, int] | None:
    from graph_scale_dynamics.operations import dex_groups
    for campaign in (str((state.get("campaigns") or {}).get("P") or ""), str(of)):
        chains = dex_groups.chains_of(repo, campaign, law) if campaign else None
        sizes = sorted(int(r.get("n") or 0) for r in (chains or {}).get("rungs") or [])
        if sizes:
            return campaign, chains, sizes[-1]
    return None


def keep(repo, state: dict) -> dict | None:
    from graph_scale_dynamics.operations import dex_groups, zone_search
    zones = [z for z in zone_search.zones(state) if (z.get("central") or {}).get("law")]
    if not zones:
        return None
    held = state.get(KEY) or {}
    cards = dict(held.get("cards") or {})
    changed = 0
    for zone in zones:
        central = zone["central"]
        law = str(central["law"])
        found = deepest(repo, state, law, str(central.get("of") or zone.get("of")))
        if found is None:
            continue
        campaign, chains, n = found
        if law in cards and int(cards[law]["n"]) >= n:
            continue
        card = card_of(chains, dex_groups.conditions_of(repo, campaign, law, n, chains), n)
        if card is None:
            continue
        cards[law] = dict(card, label=(state.get("names") or {}).get(law) or central.get("label"),
                          zone=zone.get("region") or zone.get("label"), terms=", ".join(zone.get("core") or []))
        changed += 1
    if not changed and held:
        return None
    classes = grouped([cards[law] for law in sorted(cards, key=lambda k: (cards[k]["zone"] or "", k))])
    shared = sum(1 for entry in classes if len(entry["term_sets"]) > 1)
    state[KEY] = {"contract": CONTRACT, "at": utc_now(), "cards": cards, "classes": classes, "laws": len(cards),
                  "said": (f"{len(cards):,} central laws fall into {len(classes):,} universality classes by their "
                           f"states and (d_s, d_V, d_w) at their largest size; {shared:,} of them are shared by "
                           f"more than one term set")}
    return {"laws": len(cards), "classes": len(classes), "changed": changed}


FOUND_CONTRACT = "gsd-classes-found-1"
NO_EXPONENT = "-"
OUTCOME_WORDS = {C.IS_KEPT: "a lattice kept", C.IS_ANOTHER: "another dimension", C.IS_LINE: "a line",
                 C.IS_DARK: "a graph no probe reads", C.IS_EMPTY: "nothing left", C.IS_FULL: "full, at the cap",
                 C.IS_MOVING: "still moving when its budget ended",
                 C.IS_REFUSED: "refused: its seeds not certified at rest"}
RULE = {"observed": ["what a start ends as", *EXPONENTS],
        "same": ("two readings are one outcome when the start ends as the same word and, where it reads a "
                 "dimension, each of d_s, d_V and d_w is read on both or on neither and is no further apart than "
                 "the calibration table's tolerance for that probe at that size, or three standard errors of the "
                 "seeds where those are wider"),
        "settled": ("a start counts only where its word is the same at the two largest sizes it was read at; one "
                    "that is not is unsettled and is put in no outcome"),
        "class": ("a zone's class is the outcomes its settled starts reach, whichever start reaches them; a zone "
                  "none of whose starts settled is unsettled and in no class"),
        "acts_on": "nothing: no zone is chosen, searched, parked or pushed by it"}


def settling_pair(found: dict | None) -> tuple[int, int, dict] | None:
    found = found or {}
    above, below = found.get("above") or {}, found.get("below") or {}
    if above.get("read") and above.get("states"):
        return int(found.get("n") or 0), int(above.get("n") or 0), dict(above["states"])
    if below.get("states"):
        return int(below.get("n") or 0), int(found.get("n") or 0), dict(below["states"])
    return None


def observations(found: dict | None) -> list[dict]:
    pair = settling_pair(found)
    numbers = (found or {}).get("numbers") or {}
    out = []
    for name in C.names(found):
        cell = found["starts"][name]
        other = None if pair is None else pair[2].get(name)
        read = numbers.get(name) or {}
        out.append({"start": name, "state": cell["state"], "n": int(found.get("n") or 0),
                    "exponents": {q: (list(read[q]) if read.get(q) else None) for q in EXPONENTS},
                    "settled": other is not None and other == cell["state"],
                    "sizes": None if pair is None else [pair[0], pair[1]]})
    return out


def same_outcome(a: dict, b: dict) -> bool:
    from graph_scale_dynamics.observability import schemes as S
    if a["state"] != b["state"]:
        return False
    if a["state"] not in READ_STATES:
        return True
    for q in EXPONENTS:
        mine, theirs = a["exponents"].get(q), b["exponents"].get(q)
        if (mine is None) != (theirs is None):
            return False
        if mine is not None and abs(float(mine[0]) - float(theirs[0])) > S.margin_of(q, mine, theirs, max(a["n"], b["n"])):
            return False
    return True


def _order(reading: dict) -> tuple:
    return (C.STATES.index(reading["state"]) if reading["state"] in C.STATES else len(C.STATES),
            [-1.0 if reading["exponents"].get(q) is None else float(reading["exponents"][q][0]) for q in EXPONENTS],
            str(reading.get("law") or ""), C.ORDER.index(reading["start"]) if reading["start"] in C.ORDER else 99)


def outcome_words(first: dict) -> str:
    word = OUTCOME_WORDS.get(first["state"], str(first["state"]))
    if first["state"] not in READ_STATES:
        return word
    read = ", ".join(NO_EXPONENT if first["exponents"].get(q) is None else f"{float(first['exponents'][q][0]):.2f}"
                     for q in EXPONENTS)
    return f"{word} at ({read})"


def outcomes_of(readings: list[dict], registry: dict | None = None) -> tuple[list[dict], dict[tuple, str]]:
    from graph_scale_dynamics.operations import names as N
    found: list[dict] = []
    where: dict[tuple, str] = {}
    for reading in sorted((r for r in readings if r["settled"]), key=_order):
        home = next((entry for entry in found if same_outcome(entry["first"], reading)), None)
        if home is None:
            name = (f"O{len(found) + 1}" if registry is None else
                    N.outcome_name(registry, reading, same_outcome, {entry["name"] for entry in found}))
            home = {"name": name, "first": reading, "readings": 0, "starts": {}, "laws": set()}
            found.append(home)
        home["readings"] += 1
        home["starts"][reading["start"]] = home["starts"].get(reading["start"], 0) + 1
        home["laws"].add(str(reading.get("law")))
        where[(str(reading.get("law")), reading["start"])] = home["name"]
    out = [{"name": entry["name"], "state": entry["first"]["state"],
            "exponents": {q: (None if entry["first"]["exponents"].get(q) is None
                              else round(float(entry["first"]["exponents"][q][0]), 3)) for q in EXPONENTS},
            "reads": entry["first"]["state"] in READ_STATES, "readings": entry["readings"],
            "laws": len(entry["laws"]), "starts": {name: entry["starts"][name] for name in C.ORDER
                                                   if name in entry["starts"]},
            "said": outcome_words(entry["first"])} for entry in found]
    return out, where


def found(zones: list[dict], conditions: dict[str, dict], registry: dict | None = None) -> dict:
    from graph_scale_dynamics.operations import names as N
    readings = [dict(reading, law=str(law)) for zone in zones for law in zone.get("laws") or []
                if conditions.get(str(law)) for reading in observations(conditions[str(law)])]
    outcomes, where = outcomes_of(readings, registry)
    place = {entry["name"]: index for index, entry in enumerate(outcomes)}
    said = {entry["name"]: entry["said"] for entry in outcomes}
    classes: dict[tuple, dict] = {}
    by_start: set[tuple] = set()
    placed, unsettled = {}, []
    for zone in zones:
        first = next((str(law) for law in zone.get("laws") or [] if conditions.get(str(law))), None)
        if first is None:
            continue
        mine = observations(conditions[first])
        reaches = sorted({where[(first, r["start"])] for r in mine if r["settled"]}, key=lambda name: place[name])
        loose = [r["start"] for r in mine if not r["settled"]]
        if not reaches:
            unsettled.append(int(zone["number"]))
            continue
        by_start.add(tuple(where.get((first, name)) for name in C.ORDER))
        entry = classes.setdefault(tuple(reaches), {"reaches": reaches, "zones": [], "laws": 0, "term_sets": set(),
                                                    "unsettled_starts": 0})
        entry["zones"].append(int(zone["number"]))
        entry["laws"] += len(zone.get("laws") or [])
        entry["term_sets"].add(", ".join(zone.get("terms") or []))
        entry["unsettled_starts"] += len(loose)
        placed[int(zone["number"])] = tuple(reaches)
    ranked = sorted(classes.values(), key=lambda entry: (-entry["laws"], [place[n] for n in entry["reaches"]]))
    names = {tuple(entry["reaches"]): (f"K{rank + 1}" if registry is None else N.class_name(registry, entry["reaches"]))
             for rank, entry in enumerate(ranked)}
    listed = [{"name": names[tuple(entry["reaches"])], "reaches": entry["reaches"],
               "said": "; ".join(said[name] for name in entry["reaches"]), "zones": sorted(entry["zones"]),
               "laws": entry["laws"], "term_sets": len(entry["term_sets"]),
               "unsettled_starts": entry["unsettled_starts"]} for entry in ranked]
    loose_readings = sum(1 for reading in readings if not reading["settled"])
    held = sum(entry["readings"] for entry in outcomes)
    most = sorted(outcomes, key=lambda entry: -entry["readings"])
    large = [entry for entry in most if held and entry["readings"] >= 0.02 * held]
    return {"contract": FOUND_CONTRACT, "at": utc_now(), "rule": dict(RULE, named=N.SAID if registry is not None
                                                                     else "by rank"),
            "outcomes": outcomes, "classes": listed,
            "zone_class": {str(number): names[key] for number, key in sorted(placed.items())},
            "unsettled": {"zones": sorted(unsettled), "readings": loose_readings},
            "counts": {"zones": len(zones), "classed": len(placed), "readings": len(readings), "settled": held,
                       "outcomes": len(outcomes), "classes": len(listed), "by_start": len(by_start),
                       "large_outcomes": len(large),
                       "large_share": round(sum(entry["readings"] for entry in large) / held, 4) if held else None},
            "said": (f"{len(readings):,} readings of {len(zones):,} zones' starts: {held:,} settled, in "
                     f"{len(outcomes):,} outcomes the instrument tells apart, {len(large):,} of them holding "
                     f"{sum(entry['readings'] for entry in large):,}; {loose_readings:,} unsettled and in none; the "
                     f"zones reach them in {len(listed):,} combinations ({len(by_start):,} if which start reaches "
                     f"which also counts); nothing acts on it")}


__all__ = ["CONTRACT", "EXPONENTS", "FOUND_CONTRACT", "KEY", "RULE", "alike", "apart", "card_of", "deepest", "found",
           "grouped", "keep", "observations", "outcomes_of", "said_of", "same_outcome", "settling_pair", "signature"]
