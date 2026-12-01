from __future__ import annotations

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.observability import conditions as C

CONTRACT = "gsd-universality-1"
KEY = "universality"
EXPONENTS = ("d_s", "d_V", "d_w")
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


__all__ = ["CONTRACT", "EXPONENTS", "KEY", "alike", "apart", "card_of", "deepest", "grouped", "keep", "said_of",
           "signature"]
