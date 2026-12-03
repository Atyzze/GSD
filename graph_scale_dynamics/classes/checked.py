from __future__ import annotations

import collections
import random

CONTRACT = "gsd-class-reader-checked-1"


def held_of(dex: dict) -> tuple[list[dict], dict[str, dict]]:
    zones = [{"number": zone.get("zone"), "laws": list((zone.get("laws") or {}).keys())} for zone in dex.get("zones") or []]
    conditions = {str(law): entry["conditions"] for zone in dex.get("zones") or []
                  for law, entry in (zone.get("laws") or {}).items() if isinstance(entry.get("conditions"), dict)}
    return zones, conditions


def law_sets(labels: dict[tuple, str]) -> dict[str, tuple]:
    by_law = collections.defaultdict(set)
    for (law, _start), label in labels.items():
        by_law[law].add(label)
    return {law: tuple(sorted(found)) for law, found in by_law.items()}


def pairs_moved(a: dict, b: dict) -> float:
    laws = sorted(set(a) & set(b))
    differ = total = 0
    for i in range(len(laws)):
        for j in range(i + 1, len(laws)):
            total += 1
            differ += (a[laws[i]] == a[laws[j]]) != (b[laws[i]] == b[laws[j]])
    return differ / total if total else 0.0


def perturbed(readings: list[dict], rng: random.Random) -> list[dict]:
    return [dict(reading, exponents={probe: None if value is None else
                                     [float(value[0]) + rng.gauss(0.0, float(value[1] or 0.0)), value[1]]
                                     for probe, value in reading["exponents"].items()}) for reading in readings]


def measured(dex: dict, table: dict | None, *, orders: int = 30, draws: int = 20, seed: int = 5) -> dict:
    from graph_scale_dynamics.classes import outcomes as O
    from graph_scale_dynamics.classes import reader as R
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.operations import universality as U
    zones, conditions = held_of(dex)
    first = R.read(zones, conditions, table)
    laws = R.laws_of(zones, conditions)
    kept_916 = sum(1 for law, found in laws.items()
                   if R.projection(found) == S.class_name(S.class_of("916", found)))
    spanning = sum(1 for entry in first["classes"] if len(entry["projection_916"]) > 1)
    zone_class = {}
    for zone in dex.get("zones") or []:
        name = (zone.get("class") or {}).get("name")
        for law in zone.get("laws") or {}:
            if name and str(law) in laws:
                zone_class[str(law)] = name
    agree = sum(1 for law, name in zone_class.items() if R.projection(laws[law]) == name)
    rng = random.Random(seed)
    moved_by_order = []
    for _ in range(int(orders)):
        shuffled_zones = [dict(zone, laws=rng.sample(zone["laws"], len(zone["laws"]))) for zone in zones]
        rng.shuffle(shuffled_zones)
        names = list(conditions)
        rng.shuffle(names)
        again = R.read(shuffled_zones, {name: conditions[name] for name in names}, table)
        moved_by_order.append(sum(1 for law, name in first["law_class"].items() if again["law_class"].get(law) != name)
                              + (again["outcomes"] != first["outcomes"]))
    readings = [dict(reading, law=law) for law, found in sorted(laws.items())
                for reading in U.observations(found) if reading["settled"]]
    refs = O.references(table)
    base = law_sets(O.anchored(readings, refs))
    rng = random.Random(seed)
    noisy = [pairs_moved(base, law_sets(O.anchored(perturbed(readings, rng), refs))) for _ in range(int(draws))]
    return {"contract": CONTRACT, "counts": first["counts"],
            "laws_keeping_their_916_class": [kept_916, len(laws)],
            "classes_holding_two_916_classes": spanning,
            "laws_whose_916_class_is_their_zone_s": [agree, len(zone_class)],
            "laws_moved_by_order": [min(moved_by_order), max(moved_by_order)] if moved_by_order else [0, 0],
            "orders": int(orders),
            "law_pairs_moved_by_noise": round(sum(noisy) / len(noisy), 5) if noisy else 0.0, "draws": int(draws),
            "largest_classes": [{"name": entry["name"], "laws": entry["laws"], "projection_916": entry["projection_916"]}
                                for entry in first["classes"][:8]],
            "outcomes": first["outcomes"]}
