from __future__ import annotations

import statistics
from functools import lru_cache

from graph_scale_dynamics.observability import catalogue as K
from graph_scale_dynamics.observability.reading_comparison import sides_of
from graph_scale_dynamics.domain.names import LATTICES, SPACE_PROBES, TWINS

CONTRACT = "gsd-conditions-1"
AT_N = 4096
EARLY_N = 1024
ORDER = TWINS + LATTICES
SAID = {"given": "random"}
UNTOUCHED, THINNED, THICKENED, REWIRED = "untouched", "thinned", "thickened", "rewired"
BREAKING, IN_PIECES, EMPTIED, FULL, UNREAD = "breaking", "in pieces", "emptied", "full", "unread"
NOTHING, A_GRAPH, AT_WANTED = "nothing", "a graph", "a graph at the wanted degree"
MADE = (NOTHING, A_GRAPH, AT_WANTED, UNTOUCHED, IN_PIECES, FULL, UNREAD)
OWN, LINE, ANOTHER, DARK = "its own", "a line", "another", "nothing"
IS_FULL, IS_EMPTY, IS_KEPT, IS_LINE, IS_ANOTHER, IS_DARK = "full", "empty", "kept", "a line", "another", "dark"
IS_REFUSED = "refused"
IS_MOVING = "still moving"
STATES = (IS_FULL, IS_EMPTY, IS_KEPT, IS_LINE, IS_ANOTHER, IS_DARK, IS_MOVING, IS_REFUSED)
APART, RISING, EARLY = "apart", "rising", "early"
QUARTER = 0.25
APART_BEYOND = 0.5
BREAKING_BELOW = 0.9
WANTED_WITHIN = 0.5
DIGITS = 3
GROWS, CHANGES, TO_LINE, MAKES_LINE, KEEPS, NO_START_READS = "grows", "changes", "to_line", "line", "keeps", "dark"
UNREAD_CLASS = "unread"
ROLES = (GROWS, CHANGES, TO_LINE, MAKES_LINE, KEEPS, NO_START_READS, UNREAD_CLASS)
ROLE_WORDS = {GROWS: "reads above a line from empty or random",
              CHANGES: "changes a lattice, which then reads another dimension",
              TO_LINE: "turns a lattice into a line", MAKES_LINE: "makes a line from empty or random",
              KEEPS: "keeps a lattice it was given", NO_START_READS: "no start reads",
              UNREAD_CLASS: "unread: a start's seeds were not certified at rest where the class is read"}
PARKED_WHOLE = {KEEPS: "a lattice kept: no zone drawn, no search, no central law, no push",
                NO_START_READS: "no start reads: nothing to map",
                UNREAD_CLASS: "unread: no class, no zone, no search until its seeds are certified"}
ONE_ZONE_A_CLASS = (TO_LINE, MAKES_LINE)
EVERY_START = "every start"
SOUND, WORN_APART, WORN_BREAKING = 0, 1, 2


def rule(given: dict | None = None) -> dict:
    found = given or K.rule()
    return {"empty_at_most": float(found["empty_at_most"]), "full_share": float(found["full_share"]),
            "in_pieces_below": float(found["broken_below"]), "line_at_most": float(found["ring_below"]),
            "degree_within": float(found["degree_within"]), "untouched_at_most": float(found["frozen_at_most"]),
            "lattice_degrees": dict(found["lattice_degrees"]), "own_within": float(found.get("own_within", QUARTER)),
            "apart_beyond": APART_BEYOND,
            "breaking_below": BREAKING_BELOW, "wanted_within": WANTED_WITHIN, "rising_beyond": QUARTER,
            "early_n": EARLY_N}


def _num(value) -> float | None:
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def _mean(block) -> float | None:
    return _num(block.get("mean")) if isinstance(block, dict) else None


def lattice(name: str, given: dict | None = None) -> bool:
    return str(name) in rule(given)["lattice_degrees"]


def read_of(side: dict | None) -> dict[str, float]:
    out = {}
    for probe in SPACE_PROBES:
        value = _mean((side or {}).get(probe))
        if value is not None:
            out[probe] = value
    return out


def middle(read: dict[str, float]) -> float | None:
    return float(statistics.median(read.values())) if read else None


def full(side: dict | None, given: dict | None = None) -> bool:
    ended = (side or {}).get("ended_at_cap") or {}
    seeds, of = ended.get("seeds"), ended.get("of")
    return bool(isinstance(seeds, int) and isinstance(of, int) and of > 0 and seeds / of >= rule(given)["full_share"])


def moves(side: dict | None) -> list[float]:
    block = (side or {}).get("moved")
    if not isinstance(block, dict):
        return []
    each = [float(v) for v in block.get("values") or [] if _num(v) is not None]
    if each and int(block.get("seeds") or len(each)) == len(each) == int(block.get("of") or len(each)):
        return each
    median = _num(block.get("median"))
    return [] if median is None else [median]


def untouched(side: dict | None, given: dict | None = None) -> bool:
    found = moves(side)
    return bool(found) and max(found) <= rule(given)["untouched_at_most"]


def wear_of(name: str, side: dict | None, given: dict | None = None) -> str:
    held = rule(given)
    degree = _mean((side or {}).get("mean_degree"))
    if full(side, given):
        return FULL
    if degree is None:
        return UNREAD
    if degree <= held["empty_at_most"]:
        return EMPTIED
    if untouched(side, given):
        return UNTOUCHED
    giant = _mean((side or {}).get("giant_fraction"))
    if giant is not None and giant < held["in_pieces_below"]:
        return IN_PIECES
    if giant is not None and giant < held["breaking_below"]:
        return BREAKING
    ratio = degree / float(held["lattice_degrees"][name])
    return THINNED if ratio < 1.0 - held["degree_within"] else THICKENED if ratio > 1.0 + held["degree_within"] else REWIRED


def made_of(side: dict | None, wanted: float | None = None, given: dict | None = None) -> str:
    held = rule(given)
    degree = _mean((side or {}).get("mean_degree"))
    if full(side, given):
        return FULL
    if degree is None:
        return UNREAD
    if degree <= held["empty_at_most"]:
        return NOTHING
    if untouched(side, given):
        return UNTOUCHED
    giant = _mean((side or {}).get("giant_fraction"))
    if giant is not None and giant < held["in_pieces_below"]:
        return IN_PIECES
    if wanted is not None and abs(degree - float(wanted)) <= held["wanted_within"]:
        return AT_WANTED
    return A_GRAPH


@lru_cache(maxsize=1)
def table_references() -> dict:
    return references_of(None)


def references(table: dict | None = None) -> dict:
    return table_references() if table is None else references_of(table)


def references_of(table: dict | None) -> dict:
    from graph_scale_dynamics.observability import starts_reading as SR
    found = SR.table_references() if table is None else SR.references_from(table)
    out: dict = {}
    for family, by_n in found.items():
        name = (SR.LATTICES.get(family) or (None, None))[0]
        if name is None:
            continue
        for n, ref in by_n.items():
            read = read_of(ref.get("start"))
            if read:
                out.setdefault(str(name), {})[int(n)] = {probe: round(value, DIGITS) for probe, value in read.items()}
    return out


def whole_dimension(name: str) -> int | None:
    from graph_scale_dynamics.observability import starts_reading as SR
    family = SR.NAMED.get(str(name))
    return None if family is None else int(SR.LATTICES[family][1])


def own(name: str, read: dict[str, float], n: int, refs: dict | None = None, given: dict | None = None) -> bool:
    within = rule(given)["own_within"]
    ref = ((references() if refs is None else refs).get(str(name)) or {}).get(int(n)) or {}
    both = [probe for probe in read if probe in ref]
    if both:
        return all(abs(read[probe] - float(ref[probe])) <= within for probe in both)
    whole = whole_dimension(name)
    found = middle(ref) if ref else None if whole is None else float(whole)
    mid = middle(read)
    return found is not None and mid is not None and abs(mid - found) <= within


def reads_of(name: str, side: dict | None, n: int, refs: dict | None = None, given: dict | None = None) -> str:
    read = read_of(side)
    if not read:
        return DARK
    if lattice(name, given) and own(name, read, n, refs, given):
        return OWN
    return LINE if middle(read) <= rule(given)["line_at_most"] else ANOTHER


def state_of(did: str, reads: str) -> str:
    if did == FULL:
        return IS_FULL
    if did in (EMPTIED, NOTHING):
        return IS_EMPTY
    if did == UNTOUCHED or reads == OWN:
        return IS_KEPT
    return IS_LINE if reads == LINE else IS_ANOTHER if reads == ANOTHER else IS_DARK


def refused_start(side: dict | None, given: dict | None = None) -> dict | None:
    block = (side or {}).get("refused_rung")
    return block if isinstance(block, dict) and block.get("refused") and not full(side, given) else None


def still_moving(refused: dict | None) -> bool:
    lost = sum(int(count) for count in ((refused or {}).get("ends") or {}).values())
    return lost > 0 and int((refused or {}).get("out_of_budget") or 0) == lost


def of_start(name: str, side: dict | None, n: int, *, below: dict | None = None, early: dict | None = None,
             wanted: float | None = None, refs: dict | None = None, given: dict | None = None) -> dict:
    refused = refused_start(side, given)
    if refused is not None:
        return {"state": IS_MOVING if still_moving(refused) else IS_REFUSED, "did": UNREAD, "reads": DARK, "flags": [], "d": None, "degree": None,
                "moved": None, "giant": None, "refused": refused["refused"], "seeds": refused["seeds"]}
    held = rule(given)
    is_lattice = lattice(name, given)
    did = wear_of(name, side, given) if is_lattice else made_of(side, wanted, given)
    read = read_of(side)
    mid = middle(read)
    flags = []
    if "d_s" in read and "d_V" in read and abs(read["d_s"] - read["d_V"]) > held["apart_beyond"]:
        flags.append(APART)
    before = middle(read_of(below))
    if mid is not None and before is not None and mid - before > held["rising_beyond"]:
        flags.append(RISING)
    if is_lattice and early is not None and untouched(early, given):
        flags.append(EARLY)
    found = moves(side)
    degree = _mean((side or {}).get("mean_degree"))
    giant = _mean((side or {}).get("giant_fraction"))
    reads = reads_of(name, side, n, refs, given)
    return {"state": state_of(did, reads) if is_lattice or did != UNTOUCHED else state_of(A_GRAPH, reads),
            "did": did, "reads": reads, "flags": flags,
            "d": None if mid is None else round(mid, DIGITS),
            "degree": None if degree is None else round(degree, DIGITS),
            "moved": round(max(found), 6) if found else None, "giant": None if giant is None else round(giant, DIGITS)}


def wanted_degree(spec: dict | None) -> int | None:
    from graph_scale_dynamics.research import degree_screen
    if not spec:
        return None
    try:
        return degree_screen.screen(spec).get("degree")
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return None


def of_chains(chains: dict | None, at_n: int = AT_N, *, wanted: float | None = None, refs: dict | None = None,
              given: dict | None = None) -> dict | None:
    by_n = {int(r.get("n") or 0): sides_of(r) for r in (chains or {}).get("rungs") or [] if int(r.get("n") or 0) <= int(at_n)}
    if int(at_n) not in by_n:
        return None
    sizes = sorted(by_n)
    below = by_n[sizes[-2]] if len(sizes) > 1 else {}
    early = by_n.get(int(rule(given)["early_n"])) if int(at_n) >= int(rule(given)["early_n"]) else None
    starts = {name: of_start(name, side, int(at_n), below=below.get(name), early=(early or {}).get(name), wanted=wanted,
                             refs=refs, given=given)
              for name, side in sorted(by_n[int(at_n)].items())}
    return {"contract": CONTRACT, "n": int(at_n), "starts": starts}


def names(found: dict | None) -> list[str]:
    starts = (found or {}).get("starts") or {}
    return [name for name in ORDER if name in starts] + sorted(name for name in starts if name not in ORDER)


def said(name: str) -> str:
    return SAID.get(name, name)


def kept(cell: dict | None) -> bool:
    return bool(cell) and cell.get("state") == IS_KEPT


def refused_names(found: dict | None) -> list[str]:
    starts = (found or {}).get("starts") or {}
    above = ((found or {}).get("above") or {}).get("states") or {}
    return sorted({name for name, cell in starts.items() if cell.get("state") == IS_REFUSED}
                  | {str(name) for name, state in above.items() if state == IS_REFUSED})


def role(found: dict | None) -> str:
    if refused_names(found):
        return UNREAD_CLASS
    starts = (found or {}).get("starts") or {}
    twins = [starts[name] for name in TWINS if name in starts]
    lattices = [cell for name, cell in starts.items() if name not in TWINS]
    if any(cell["state"] == IS_ANOTHER for cell in twins):
        return GROWS
    if any(cell["state"] == IS_LINE for cell in twins):
        return MAKES_LINE
    if any(cell["state"] == IS_ANOTHER for cell in lattices):
        return CHANGES
    if any(cell["state"] == IS_LINE for cell in lattices):
        return TO_LINE
    return KEEPS if any(kept(cell) for cell in lattices) else NO_START_READS


def class_of(found: dict | None) -> list:
    starts = (found or {}).get("starts") or {}
    order = names(found)
    lattices = [name for name in order if name not in TWINS]
    held = [name for name in lattices if kept(starts[name])]
    which = role(found)
    if which == UNREAD_CLASS:
        return [UNREAD_CLASS]
    if which == KEEPS:
        return [KEEPS, held]
    if which == MAKES_LINE:
        lines = [name for name in order if starts[name]["state"] == IS_LINE]
        return [MAKES_LINE, [EVERY_START] if len(lines) == len(order) else lines]
    if which == TO_LINE:
        return [TO_LINE, [name for name in lattices if starts[name]["state"] == IS_LINE], held]
    if which == CHANGES:
        return [CHANGES, [name for name in lattices if starts[name]["state"] == IS_ANOTHER], held]
    if which == GROWS:
        return [GROWS, [name for name in order if starts[name]["state"] == IS_ANOTHER], held]
    return [NO_START_READS]


def _listed(items: list[str]) -> str:
    return " and ".join(said(name) for name in items) if len(items) < 3 else (
        ", ".join(said(name) for name in items[:-1]) + f" and {said(items[-1])}")


def class_name(key: list) -> str:
    which = key[0]
    if which == KEEPS:
        return f"keeps {_listed(key[1])}"
    if which == MAKES_LINE:
        return f"makes a line from {_listed(key[1])}"
    held = f", keeps {_listed(key[2])}" if len(key) > 2 and key[2] else ""
    if which == TO_LINE:
        return f"turns {_listed(key[1])} into a line{held}"
    if which == CHANGES:
        return f"changes {_listed(key[1])}{held}"
    if which == GROWS:
        return f"reads above a line from {_listed(key[1])}{held}"
    if which == UNREAD_CLASS:
        return ROLE_WORDS[UNREAD_CLASS]
    return ROLE_WORDS[NO_START_READS]


def worn(found: dict | None) -> int:
    starts = (found or {}).get("starts") or {}
    changed = [cell for cell in starts.values() if cell["state"] == IS_ANOTHER]
    if any(cell["did"] in (BREAKING, IN_PIECES) for cell in changed):
        return WORN_BREAKING
    return WORN_APART if any(APART in cell["flags"] for cell in changed) else SOUND


def moves_a_kept_lattice(found: dict | None) -> bool:
    starts = (found or {}).get("starts") or {}
    return any(kept(cell) and cell["did"] != UNTOUCHED for name, cell in starts.items() if name not in TWINS)


def compared(a: dict | None, b: dict | None) -> list[str]:
    both = set((a or {}).get("starts") or {}) & set((b or {}).get("starts") or {})
    return [name for name in ORDER if name in both] + sorted(name for name in both if name not in ORDER)


def differing(a: dict | None, b: dict | None) -> list[dict]:
    out = []
    for name in compared(a, b):
        x, y = a["starts"][name], b["starts"][name]
        if x["state"] != y["state"]:
            out.append({"start": name, "was": x["state"], "now": y["state"]})
    return out


def alike(a: dict | None, b: dict | None) -> tuple[bool | None, str]:
    shared = compared(a, b)
    if not shared:
        return None, "no start read on both"
    if a.get("n") != b.get("n"):
        return None, f"read to N={int(a.get('n') or 0):,} and to N={int(b.get('n') or 0):,}: not compared"
    found = differing(a, b)
    if not found:
        return True, f"every one of its {len(shared)} starts in the same condition at N={int(a['n']):,}"
    first = found[0]
    more = f", and {len(found) - 1} more start{'' if len(found) == 2 else 's'}" if len(found) > 1 else ""
    return False, f"the {said(first['start'])} start is {first['was']} on one and {first['now']} on the other{more}"


def words(found: dict | None) -> str:
    starts = (found or {}).get("starts") or {}
    out = []
    for name in names(found):
        cell = starts[name]
        flags = f" ({', '.join(cell['flags'])})" if cell.get("flags") else ""
        at = f" at {cell['d']:g}" if cell.get("d") is not None else ""
        out.append(f"{said(name)}: {cell['state']} ({cell['did']}, reads {cell['reads']}{at}){flags}")
    return "; ".join(out)


def strip(found: dict | None) -> list[list]:
    starts = (found or {}).get("starts") or {}
    return [[name, starts[name]["state"], starts[name]["did"], starts[name]["reads"], starts[name].get("d"),
             list(starts[name].get("flags") or [])] for name in names(found)]


def _zone_order(zone: dict) -> tuple:
    return (ROLES.index(zone["role"]), int(zone["worn"]), -len(zone["laws"]), -int(zone["best"]), zone["laws"][0])


def consolidated(found: dict[str, dict], families: dict[str, str], best: dict[str, int] | None = None, *,
                 key_of=None, name_of=None) -> dict:
    key_of, name_of = key_of or class_of, name_of or class_name
    laws = sorted(law for law in found if found[law] and law in families)
    keys = {law: key_of(found[law]) for law in laws}
    by_class: dict[str, list[str]] = {}
    for law in laws:
        by_class.setdefault(name_of(keys[law]), []).append(law)
    zones = []
    for name, members in by_class.items():
        which = keys[members[0]][0]
        for family in sorted({families[law] for law in members}):
            held = [law for law in members if families[law] == family]
            zones.append({"family": family, "laws": held, "role": which, "name": name, "key": keys[held[0]],
                          "worn": max(worn(found[law]) for law in held) if which in (CHANGES, GROWS) else SOUND,
                          "best": max(int((best or {}).get(law) or 0) for law in held),
                          "parked": PARKED_WHOLE.get(which)})
    zones.sort(key=_zone_order)
    offered = [zone for zone in zones if zone["parked"] is None]
    taken: dict[str, int] = {}
    kept_zones = []
    for zone in offered:
        if zone["role"] in ONE_ZONE_A_CLASS and zone["name"] in taken:
            zone["under"] = zone["name"]
            continue
        taken.setdefault(zone["name"], len(kept_zones) + 1)
        kept_zones.append(zone)
    under = [zone for zone in offered if zone.get("under")]
    whole = [zone for zone in zones if zone["parked"] is not None]
    whole.sort(key=lambda zone: (-len(zone["laws"]), zone["laws"][0]))
    ordered = kept_zones + under + whole
    for number, zone in enumerate(ordered):
        zone["number"] = number + 1
    for zone in under:
        zone["parked"] = f"its class is searched as zone {taken[zone.pop('under')]}: one zone a class of lines"
    classes = []
    for name, members in by_class.items():
        mine = [zone for zone in ordered if zone["name"] == name]
        open_zones = [zone["number"] for zone in mine if zone["parked"] is None]
        classes.append({"name": name, "role": keys[members[0]][0], "key": keys[members[0]], "laws": len(members),
                        "families": len({families[law] for law in members}),
                        "of": max(members, key=lambda law: (int((best or {}).get(law) or 0), law)),
                        "zones": [zone["number"] for zone in mine], "offered": open_zones,
                        "parked": None if open_zones else mine[0]["parked"],
                        "moves": sum(1 for law in members if moves_a_kept_lattice(found[law]))})
    classes.sort(key=lambda entry: (entry["parked"] is not None, min(entry["zones"])))
    number_of = {}
    for number, entry in enumerate(classes):
        entry["number"] = number + 1
        number_of[entry["name"]] = number + 1
    for zone in ordered:
        zone["class"] = number_of[zone["name"]]
    return {"contract": CONTRACT, "n": AT_N, "laws": len(laws), "families": len({families[law] for law in laws}),
            "zones": ordered, "classes": classes, "offered": len(kept_zones),
            "parked": {"zones": len(ordered) - len(kept_zones),
                       "laws": sum(len(zone["laws"]) for zone in ordered if zone["parked"] is not None),
                       "classes": sum(1 for entry in classes if entry["parked"] is not None)},
            "alone": sum(1 for zone in kept_zones if len(zone["laws"]) == 1)}


__all__ = ["A_GRAPH", "ANOTHER", "APART", "AT_N", "AT_WANTED", "BREAKING", "CHANGES", "CONTRACT", "DARK", "EARLY",
           "EARLY_N", "EMPTIED", "EVERY_START", "FULL", "GROWS", "IN_PIECES", "IS_ANOTHER", "IS_DARK",
           "IS_EMPTY", "IS_FULL", "IS_KEPT", "IS_LINE", "IS_MOVING", "IS_REFUSED", "KEEPS", "LINE", "MADE", "STATES", "state_of",
           "MAKES_LINE", "NOTHING", "NO_START_READS", "ONE_ZONE_A_CLASS", "ORDER", "OWN", "PARKED_WHOLE", "QUARTER",
           "REWIRED", "RISING", "ROLES", "ROLE_WORDS", "SOUND", "SPACE_PROBES", "THICKENED", "THINNED",
           "TO_LINE", "TWINS", "UNREAD", "UNREAD_CLASS", "UNTOUCHED", "WORN_APART", "WORN_BREAKING", "alike", "class_name",
           "class_of", "compared", "consolidated", "differing", "full", "kept", "lattice", "made_of", "middle",
           "moves", "moves_a_kept_lattice", "names", "of_chains", "of_start", "own", "read_of", "reads_of",
           "references", "references_of", "refused_names", "refused_start", "role", "rule", "said", "still_moving", "sides_of", "strip", "table_references", "untouched", "wanted_degree", "wear_of",
           "whole_dimension", "words", "worn"]
