from __future__ import annotations

import collections
import json
import math
import random
from pathlib import Path

CONTRACT = "gsd-class-audit-1"
LEADER, LINKAGE, GRID, ANCHORED = "first example, lowest first", "complete linkage", "fixed grid", "anchored"
GROUPINGS = (ANCHORED, LINKAGE, GRID, LEADER)
ROLE, KEY_916, SETTLED, OUTCOMES = "role", "scheme 916", "settled words", "settled words and outcomes"
DEFINITIONS = (ROLE, KEY_916, SETTLED, OUTCOMES)
DIMENSIONS = {1: "periodic_ring", 2: "periodic_square_lattice", 3: "periodic_cubic_lattice",
              4: "periodic_hypercubic_lattice_4d"}
PROBES = ("d_s", "d_V", "d_B", "d_w")
QUANTITIES = ("mean_degree", "giant_fraction", *PROBES)
FLIP_SHARES = (0.05, 0.25)
UNSETTLED = "unsettled"
WIDE_SAMPLE = 300


def load(path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def laws_of(dex: dict) -> dict[str, dict]:
    out = {}
    for zone in dex.get("zones") or []:
        for law, entry in (zone.get("laws") or {}).items():
            found = entry.get("conditions") or {}
            if found.get("starts") and found.get("numbers") and len(found["starts"]) == 8:
                out[str(law)] = found
    return out


def specs_of(dex: dict) -> dict[str, dict]:
    return {str(law): entry["spec"] for zone in dex.get("zones") or []
            for law, entry in (zone.get("laws") or {}).items() if entry.get("spec")}


def side_from(numbers: dict, rng: random.Random | None = None, without: str | None = None) -> dict:
    side = {}
    for quantity in QUANTITIES:
        value = numbers.get(quantity)
        if quantity == without or not value or value[0] is None:
            continue
        mean = float(value[0])
        if rng is not None and value[1] is not None and quantity in PROBES:
            mean += rng.gauss(0.0, float(value[1]))
        side[quantity] = {"mean": mean, "se": value[1]}
    return side


def word_of(name: str, cell: dict, side: dict, n: int) -> str:
    from graph_scale_dynamics.observability import conditions as C
    did = cell["did"]
    if cell["state"] in (C.IS_FULL, C.IS_EMPTY) or did in (C.FULL, C.EMPTIED, C.NOTHING, C.UNREAD):
        return cell["state"]
    reads = C.reads_of(name, side, n)
    if C.lattice(name):
        return C.state_of(did, reads)
    return C.state_of(C.A_GRAPH if did == C.UNTOUCHED else did, reads)


def restated(found: dict, rng: random.Random | None = None, without: str | None = None) -> dict[str, str]:
    from graph_scale_dynamics.observability import conditions as C
    n = int(found.get("n") or C.AT_N)
    numbers = found.get("numbers") or {}
    return {name: word_of(name, cell, side_from(numbers.get(name) or {}, rng, without), n)
            for name, cell in found["starts"].items()}


def drawn(found: dict, rng: random.Random) -> dict:
    moved = {}
    for name, read in (found.get("numbers") or {}).items():
        moved[name] = dict(read)
        for probe in PROBES:
            value = read.get(probe)
            if value and value[0] is not None and value[1] is not None:
                moved[name][probe] = [float(value[0]) + rng.gauss(0.0, float(value[1])), value[1]]
    again = dict(found, numbers=moved)
    words = restated(again)
    return dict(again, starts={name: dict(cell, state=words[name]) for name, cell in found["starts"].items()})


def words_back(laws: dict[str, dict]) -> int:
    return sum(1 for found in laws.values()
               if restated(found) == {name: cell["state"] for name, cell in found["starts"].items()})


def noise(laws: dict[str, dict], trials: int = 200, seed: int = 11) -> dict:
    from graph_scale_dynamics.observability import schemes as S
    rng = random.Random(seed)
    flipped, moved = collections.Counter(), collections.Counter()
    for _ in range(int(trials)):
        for law, found in laws.items():
            before, after = restated(found), restated(found, rng)
            if before == after:
                continue
            flipped[law] += 1
            one = dict(found, starts={k: dict(v, state=before[k]) for k, v in found["starts"].items()})
            two = dict(found, starts={k: dict(v, state=after[k]) for k, v in found["starts"].items()})
            if S.class_name(S.class_of("916", one)) != S.class_name(S.class_of("916", two)):
                moved[law] += 1
    return {"trials": int(trials),
            "laws_a_word_flips": {f"{share:g}": sum(1 for v in flipped.values() if v / trials >= share)
                                  for share in FLIP_SHARES},
            "laws_the_916_class_moves": {f"{share:g}": sum(1 for v in moved.values() if v / trials >= share)
                                         for share in FLIP_SHARES},
            "most": [[law[:12], round(v / trials, 3)] for law, v in flipped.most_common(10)]}


def second_size(laws: dict[str, dict]) -> dict:
    flips, read, kinds = collections.Counter(), collections.Counter(), collections.Counter()
    laws_read = laws_flipped = 0
    seeds = collections.Counter()
    for found in laws.values():
        above = found.get("above") or {}
        if not above.get("read"):
            continue
        laws_read += 1
        seeds[str(int(above.get("seeds") or 0))] += 1
        changed = False
        for name, cell in found["starts"].items():
            later = (above.get("states") or {}).get(name)
            if later is None:
                continue
            read[name] += 1
            if later != cell["state"]:
                flips[name] += 1
                kinds[f"{name}: {cell['state']} to {later}"] += 1
                changed = True
        laws_flipped += changed
    return {"laws_read_at_both": laws_read, "laws_a_word_changes": laws_flipped, "seeds_above": dict(seeds),
            "by_start": {name: [flips[name], read[name]] for name in sorted(read)},
            "kinds": kinds.most_common(12)}


def references(table: dict) -> dict[int, dict[str, dict[int, float]]]:
    found: dict = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
    for cell in (table.get("cells") or {}).values():
        for dimension, family in DIMENSIONS.items():
            if cell.get("family") != family:
                continue
            for probe in ("d_s", "d_V", "d_w"):
                channel = (cell.get("channels") or {}).get(probe) or {}
                if channel.get("valid") and channel.get("value") is not None:
                    found[dimension][probe][int(cell["n"])].append(float(channel["value"]))
    return {d: {p: {n: sum(v) / len(v) for n, v in by_n.items()} for p, by_n in probes.items()}
            for d, probes in found.items()}


def reference_at(refs: dict, dimension: int, probe: str, n: int) -> float | None:
    by_n = (refs.get(dimension) or {}).get(probe) or {}
    if not by_n:
        return None
    return by_n[min(by_n, key=lambda size: abs(math.log(size / n)))]


def readings_of(laws: dict[str, dict]) -> list[dict]:
    from graph_scale_dynamics.operations import universality as U
    return [dict(reading, law=law) for law, found in sorted(laws.items())
            for reading in U.observations(found) if reading["settled"]]


def distance(a: dict, b: dict) -> float:
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.operations import universality as U
    if a["state"] != b["state"]:
        return math.inf
    worst = 0.0
    for probe in U.EXPONENTS:
        x, y = a["exponents"].get(probe), b["exponents"].get(probe)
        if (x is None) != (y is None):
            return math.inf
        if x is None:
            continue
        worst = max(worst, abs(float(x[0]) - float(y[0])) / S.margin_of(probe, x, y, max(a["n"], b["n"])))
    return worst


def key_of(reading: dict) -> tuple:
    return reading["law"], reading["start"]


def pattern(reading: dict) -> str:
    from graph_scale_dynamics.operations import universality as U
    return "".join("-" if reading["exponents"].get(probe) is None else "x" for probe in U.EXPONENTS)


def leader(readings: list[dict], order=None) -> dict[tuple, str]:
    from graph_scale_dynamics.operations import universality as U
    groups, out = [], {}
    for reading in (sorted(readings, key=U._order) if order is None else order):
        home = next((group for group in groups if U.same_outcome(group["first"], reading)), None)
        if home is None:
            home = {"first": reading, "name": f"L{len(groups) + 1}"}
            groups.append(home)
        out[key_of(reading)] = home["name"]
    return out


def linked(members: list[dict], prefix: str) -> dict[tuple, str]:
    import numpy as np
    from scipy.cluster.hierarchy import fcluster, linkage
    from scipy.spatial.distance import squareform
    members = sorted(members, key=key_of)
    if len(members) == 1:
        return {key_of(members[0]): f"{prefix} 1"}
    size = len(members)
    matrix = np.zeros((size, size))
    for i in range(size):
        for j in range(i + 1, size):
            matrix[i, j] = matrix[j, i] = min(distance(members[i], members[j]), 1e6)
    labels = fcluster(linkage(squareform(matrix, checks=False), method="complete"), t=1.0, criterion="distance")
    return {key_of(member): f"{prefix} {int(label)}" for member, label in zip(members, labels, strict=True)}


def complete_linkage(readings: list[dict]) -> dict[tuple, str]:
    from graph_scale_dynamics.operations import universality as U
    out, kinds = {}, collections.defaultdict(list)
    for reading in readings:
        if reading["state"] not in U.READ_STATES:
            out[key_of(reading)] = reading["state"]
        else:
            kinds[(reading["state"], pattern(reading))].append(reading)
    for (state, read), members in sorted(kinds.items()):
        out.update(linked(members, f"{state} {read}"))
    return out


def grid(readings: list[dict]) -> dict[tuple, str]:
    from graph_scale_dynamics.operations import universality as U
    widths = {"d_s": 0.06, "d_V": 0.15, "d_w": 0.05}
    out = {}
    for reading in readings:
        if reading["state"] not in U.READ_STATES:
            out[key_of(reading)] = reading["state"]
            continue
        cell = []
        for probe in U.EXPONENTS:
            value = reading["exponents"].get(probe)
            if value is None:
                cell.append("-")
                continue
            margin = max(0.1, widths[probe] * abs(float(value[0])))
            cell.append(str(round(float(value[0]) / (2 * margin))))
        out[key_of(reading)] = f"{reading['state']} {','.join(cell)}"
    return out


def anchor_of(reading: dict, refs: dict) -> int | None:
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.operations import universality as U
    best = None
    for dimension in sorted(refs):
        held, worst, seen = True, 0.0, 0
        for probe in U.EXPONENTS:
            value = reading["exponents"].get(probe)
            ref = reference_at(refs, dimension, probe, int(reading["n"]))
            if value is None or ref is None:
                continue
            seen += 1
            gap = abs(float(value[0]) - ref) / S.margin_of(probe, value, [ref, None], int(reading["n"]))
            worst = max(worst, gap)
            held = held and gap <= 1.0
        if held and seen and (best is None or worst < best[1]):
            best = (dimension, worst)
    return None if best is None else best[0]


def anchored(readings: list[dict], refs: dict) -> dict[tuple, str]:
    from graph_scale_dynamics.operations import universality as U
    out, rest = {}, collections.defaultdict(list)
    for reading in readings:
        if reading["state"] not in U.READ_STATES:
            out[key_of(reading)] = reading["state"]
            continue
        dimension = anchor_of(reading, refs)
        if dimension is not None:
            out[key_of(reading)] = f"{reading['state']} d{dimension}"
        else:
            rest[(reading["state"], pattern(reading))].append(reading)
    for (state, read), members in sorted(rest.items()):
        out.update(linked(members, f"{state} unanchored {read}"))
    return out


def grouping(name: str, refs: dict):
    return {LEADER: leader, LINKAGE: complete_linkage, GRID: grid,
            ANCHORED: lambda readings: anchored(readings, refs)}[name]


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
    out = []
    for reading in readings:
        moved = {probe: None if value is None else [float(value[0]) + rng.gauss(0.0, float(value[1] or 0.0)), value[1]]
                 for probe, value in reading["exponents"].items()}
        out.append(dict(reading, exponents=moved))
    return out


def wide_pairs(readings: list[dict], labels: dict[tuple, str]) -> list[int]:
    groups = collections.defaultdict(list)
    for reading in readings:
        groups[labels[key_of(reading)]].append(reading)
    wide = total = 0
    for members in groups.values():
        sample = members if len(members) <= WIDE_SAMPLE else random.Random(3).sample(members, WIDE_SAMPLE)
        for i in range(len(sample)):
            for j in range(i + 1, len(sample)):
                total += 1
                wide += distance(sample[i], sample[j]) > 1.0
    return [wide, total]


def moved_by_order(readings: list[dict], name: str, base: dict[str, tuple], orders: int, seed: int) -> list[int]:
    if name != LEADER:
        return [0, 0]
    rng, moved = random.Random(seed), []
    members = collections.defaultdict(set)
    for law, key in base.items():
        members[key].add(law)
    for _ in range(int(orders)):
        shuffled = list(readings)
        rng.shuffle(shuffled)
        again = law_sets(leader(readings, order=shuffled))
        theirs = collections.defaultdict(set)
        for law, key in again.items():
            theirs[key].add(law)
        moved.append(sum(1 for law in base if members[base[law]] != theirs[again[law]]))
    return [min(moved), max(moved)]


def groupings(laws: dict[str, dict], refs: dict, *, draws: int = 20, orders: int = 30, seed: int = 5) -> dict:
    readings = readings_of(laws)
    out = {}
    for name in GROUPINGS:
        method = grouping(name, refs)
        labels = method(readings)
        base = law_sets(labels)
        rng = random.Random(seed)
        noisy = [pairs_moved(base, law_sets(method(perturbed(readings, rng)))) for _ in range(int(draws))]
        out[name] = {"outcomes": len(set(labels.values())), "law_classes": len(set(base.values())),
                     "pairs_further_than_the_rule": wide_pairs(readings, labels),
                     "law_pairs_moved_by_noise": round(sum(noisy) / len(noisy), 5),
                     "laws_moved_by_order": moved_by_order(readings, name, base, orders, seed)}
    from graph_scale_dynamics.operations import universality as U
    anchors = collections.Counter()
    for reading in readings:
        if reading["state"] in U.READ_STATES:
            found = anchor_of(reading, refs)
            anchors["unanchored" if found is None else f"d{found}"] += 1
    return {"readings": len(readings), "anchored_readings": dict(sorted(anchors.items())), "methods": out}


def settled_words(found: dict) -> tuple:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.observability import schemes as S
    view = S.settled(found) or found
    return tuple(view["starts"][name]["state"] for name in C.ORDER)


def definitions_of(laws: dict[str, dict], refs: dict, name: str = ANCHORED) -> dict[str, dict[str, tuple]]:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.observability import schemes as S
    labels = grouping(name, refs)(readings_of(laws))
    out: dict[str, dict[str, tuple]] = {ROLE: {}, KEY_916: {}, SETTLED: {}, OUTCOMES: {}}
    for law, found in laws.items():
        words = settled_words(found)
        out[ROLE][law] = (C.role(found),)
        out[KEY_916][law] = (json.dumps(S.class_of("916", found)),)
        out[SETTLED][law] = words
        out[OUTCOMES][law] = tuple(labels.get((law, start), word) for start, word in zip(C.ORDER, words, strict=True))
    return out


def covering(classes: dict[str, tuple], share: float = 0.9) -> int:
    counts = sorted(collections.Counter(classes.values()).values(), reverse=True)
    held = 0
    for index, count in enumerate(counts, start=1):
        held += count
        if held >= share * len(classes):
            return index
    return len(counts)


def projects(finer: dict[str, tuple], coarser: dict[str, tuple]) -> bool:
    seen: dict[tuple, tuple] = {}
    for law, key in finer.items():
        if seen.setdefault(key, coarser[law]) != coarser[law]:
            return False
    return True


def definitions(laws: dict[str, dict], refs: dict, *, name: str = ANCHORED, draws: int = 20, seed: int = 17) -> dict:
    base = definitions_of(laws, refs, name)
    rng = random.Random(seed)
    moved_pairs = collections.defaultdict(list)
    moved_laws = collections.defaultdict(collections.Counter)
    for _ in range(int(draws)):
        noisy = definitions_of({law: drawn(found, rng) for law, found in laws.items()}, refs, name)
        for definition in DEFINITIONS:
            moved_pairs[definition].append(pairs_moved(base[definition], noisy[definition]))
            for law in laws:
                moved_laws[definition][law] += base[definition][law] != noisy[definition][law]
    out = {}
    for definition in DEFINITIONS:
        classes = base[definition]
        out[definition] = {"classes": len(set(classes.values())), "classes_holding_nine_tenths": covering(classes),
                           "law_pairs_moved_by_noise": round(sum(moved_pairs[definition]) / int(draws), 5),
                           "laws_moved_in_a_draw": sum(1 for v in moved_laws[definition].values() if v),
                           "projects_onto_916": projects(classes, base[KEY_916])}
    return {"laws": len(laws), "draws": int(draws), "grouping": name, "definitions": out}


def probes_decisive(laws: dict[str, dict], refs: dict) -> dict:
    from graph_scale_dynamics.operations import universality as U
    base_words = {law: restated(found) for law, found in laws.items()}
    read = {key_of(reading): reading for reading in readings_of(laws) if reading["state"] in U.READ_STATES}
    base_anchor = {key: anchor_of(reading, refs) for key, reading in read.items()}
    out = {}
    for probe in PROBES:
        words = anchors = 0
        for law, found in laws.items():
            again = restated(found, without=probe)
            words += sum(1 for start in again if again[start] != base_words[law][start])
        for key, was in base_anchor.items():
            without = dict(read[key], exponents={q: (None if q == probe else v)
                                                 for q, v in read[key]["exponents"].items()})
            anchors += anchor_of(without, refs) != was
        total = sum(len(found["starts"]) for found in laws.values())
        out[probe] = {"words_changed": words, "of_words": total, "anchors_changed": anchors,
                      "of_anchored_readings": len(base_anchor)}
    return out


def projected(laws: dict[str, dict]) -> dict:
    from graph_scale_dynamics.observability import schemes as S
    kept = 0
    for found in laws.values():
        again = restated(found)
        rebuilt = dict(found, starts={name: dict(cell, state=again[name]) for name, cell in found["starts"].items()})
        kept += S.class_of("916", rebuilt) == S.class_of("916", found)
    return {"laws": len(laws), "keys_916_from_numbers": kept}


def zones_apart(dex: dict, laws: dict[str, dict], refs: dict) -> dict:
    labels = law_sets(anchored(readings_of(laws), refs))
    many = apart = 0
    for zone in dex.get("zones") or []:
        members = [law for law in (zone.get("laws") or {}) if law in labels]
        if len(members) < 2:
            continue
        many += 1
        apart += any(labels[law] != labels[members[0]] for law in members[1:])
    return {"zones_with_two_or_more": many, "zones_whose_members_differ": apart}


def record_faults(dex: dict) -> dict:
    found = (dex.get("classes") or {}).get("found") or {}
    names = collections.Counter(entry.get("name") for entry in found.get("outcomes") or [])
    return {"outcome_names_used_twice": sorted(name for name, count in names.items() if count > 1),
            "class_block_made": found.get("at"), "dex_made": dex.get("made_utc"),
            "class_block_zones": (found.get("counts") or {}).get("zones"), "dex_zones": len(dex.get("zones") or [])}


def audit(dex: dict, table: dict, *, trials: int = 200, draws: int = 20, orders: int = 30) -> dict:
    laws = laws_of(dex)
    refs = references(table)
    return {"contract": CONTRACT, "laws": len(laws), "words_back_from_numbers": words_back(laws),
            "noise": noise(laws, trials), "second_size": second_size(laws),
            "groupings": groupings(laws, refs, draws=draws, orders=orders), "projection": projected(laws),
            "zones": zones_apart(dex, laws, refs), "record": record_faults(dex)}
