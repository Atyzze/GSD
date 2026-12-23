from __future__ import annotations

import collections

CONTRACT = "gsd-classes-1"
ROW = "classes"
UNSETTLED = "unsettled"
ANCHORS = ("d1", "d2", "d3", "d4")
SHORT = {"empty": "empty", "given": "random", "square": "square", "triangular": "triangular", "cubic": "cubic",
         "bcc": "bcc", "fcc": "fcc", "tesseract": "tesseract"}
RULE = {"class": ("a law's class is the word each of its eight starts ends as where that word is the same at the "
                  "size it was read at and the size above, and unsettled where it is not (reading B, "
                  "class_reading_1_judged.json); scheme 916's class is its projection"),
        "outcomes": ("beside the class, each start that reads a dimension and holds is named by the calibration "
                     "table's lattice it cannot be told from (d1 to d4, by the instrument's margin at the nearest "
                     "size), the rest grouped by complete linkage at the same margin, apart by word and by which "
                     "probes read; order-free"),
        "acts_on": "nothing: parking, the zones' order and the push read scheme 916 as before"}


NOT_READ = ("refused", "unread")


def whole(words) -> bool:
    return bool(words) and not any(word in NOT_READ for word in words)


def settled_words(found: dict) -> tuple:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.observability import schemes as S
    view = S.settled(found) or found
    starts = view.get("starts") or {}
    return tuple(str((starts.get(name) or {}).get("state") or "unread") for name in C.ORDER)


def sub_words(found: dict) -> dict[str, str]:
    from graph_scale_dynamics.observability import conditions as C
    starts = (found or {}).get("starts") or {}
    return {name: str((starts.get(name) or {}).get("did") or "unread") for name in C.ORDER}


def name_of(key: tuple) -> str:
    from graph_scale_dynamics.observability import conditions as C
    groups: dict[str, list[str]] = collections.defaultdict(list)
    for name, word in zip(C.ORDER, key, strict=True):
        groups[word].append(SHORT.get(name, name))
    order = ("kept", "another", "a line", "dark", "empty", "full", "still moving", UNSETTLED, "unread")
    return "; ".join(f"{word}: {', '.join(groups[word])}" for word in sorted(groups, key=lambda w: (
        order.index(w) if w in order else len(order), w)))


def projection(found: dict) -> str:
    from graph_scale_dynamics.observability import schemes as S
    return S.class_name(S.class_of("916", found))


def laws_of(zones: list[dict], conditions: dict[str, dict]) -> dict[str, dict]:
    from graph_scale_dynamics.observability import conditions as C
    out = {}
    for zone in zones:
        for law in zone.get("laws") or []:
            found = conditions.get(str(law)) or {}
            if len(found.get("starts") or {}) == len(C.ORDER):
                out[str(law)] = found
    return out


def read(zones: list[dict], conditions: dict[str, dict], table: dict | None) -> dict:
    from graph_scale_dynamics.classes import outcomes as O
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.operations import universality as U
    laws = laws_of(zones, conditions)
    readings = [dict(reading, law=law) for law, found in sorted(laws.items())
                for reading in U.observations(found) if reading["settled"]]
    labels = O.anchored(readings, O.references(table))
    zone_of = {str(law): int(zone.get("number") or zone.get("zone") or 0) for zone in zones
               for law in zone.get("laws") or []}
    classes: dict[tuple, dict] = {}
    law_class = {}
    for law, found in sorted(laws.items()):
        key = settled_words(found)
        entry = classes.setdefault(key, {"key": list(key), "name": name_of(key), "laws": [], "zones": set(),
                                         "projections": collections.Counter(), "outcomes": collections.Counter()})
        entry["laws"].append(law)
        entry["zones"].add(zone_of.get(law))
        entry["projections"][projection(found)] += 1
        for start in C.ORDER:
            if (law, start) in labels:
                entry["outcomes"][labels[(law, start)]] += 1
        law_class[law] = entry["name"]
    outcomes: dict[str, dict] = {}
    for reading in readings:
        label = labels[O.key_of(reading)]
        held = outcomes.setdefault(label, {"name": label, "readings": 0, "laws": set(), "starts": collections.Counter()})
        held["readings"] += 1
        held["laws"].add(reading["law"])
        held["starts"][reading["start"]] += 1
    listed = sorted(classes.values(), key=lambda entry: (-len(entry["laws"]), entry["name"]))
    return {"contract": CONTRACT, "rule": RULE,
            "classes": [{"name": entry["name"], "key": entry["key"], "laws": len(entry["laws"]),
                         "zones": sorted(z for z in entry["zones"] if z is not None),
                         "projection_916": dict(entry["projections"].most_common()),
                         "outcomes": dict(entry["outcomes"].most_common())} for entry in listed],
            "law_class": law_class,
            "outcomes": [{"name": held["name"], "readings": held["readings"], "laws": len(held["laws"]),
                          "starts": {name: held["starts"][name] for name in C.ORDER if held["starts"][name]}}
                         for held in sorted(outcomes.values(), key=lambda h: (-h["readings"], h["name"]))],
            "counts": {"laws": len(laws), "classes": len(listed), "readings": len(readings),
                       "outcomes": len(outcomes),
                       "anchored": sum(1 for label in labels.values() if label.rsplit(" ", 1)[-1] in ANCHORS),
                       "unsettled_words": sum(key.count(UNSETTLED) for key in (settled_words(f) for f in laws.values()))}}
