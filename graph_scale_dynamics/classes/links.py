from __future__ import annotations

import collections
import math

from graph_scale_dynamics.classes.reader import NOT_READ
from graph_scale_dynamics.observability.conditions import ORDER

CONTRACT = "gsd-term-links-1"
COSTS, PAYS = "costs", "pays"
FEWEST, ODDS = 5, 0.05
SAID = ("a term costs where its weight is above zero, more of it raising the energy, and pays where it is under zero. What is counted is sets of terms, each with its "
        "side, not laws: laws of one set are often near copies. A term is said to make an end where the sets that reached it hold the term more often than sets drawn "
        f"blindly from every classed one would, and never to where they never hold it though they would; the odds that any one of all that is said is chance are under one in {round(1 / ODDS)}")


def side(weight: float) -> str:
    return COSTS if weight > 0 else PAYS


def set_of(spec: dict) -> frozenset[str]:
    return frozenset(f"{term['op']} {side(weight)}" for term in spec.get("terms") or [] if (weight := float((term.get("coeff") or {}).get("c0") or 0.0)))


def _choose(n: int, k: int) -> float:
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def odds(seen: int, of: int, holding: int, drawn: int) -> tuple[float, float]:
    whole = _choose(of, drawn)
    least, most = max(0, drawn - (of - holding)), min(holding, drawn)
    at = {x: math.exp(_choose(holding, x) + _choose(of - holding, drawn - x) - whole) for x in range(least, most + 1)}
    return min(1.0, sum(p for x, p in at.items() if x >= seen)), min(1.0, sum(p for x, p in at.items() if x <= seen))


def linked(groups: dict, every: set[frozenset[str]], kinds: int | None = None) -> dict:
    holding = collections.Counter(term for one in every for term in one)
    asked = [key for key, sets in groups.items() if len(sets) >= FEWEST]
    bar = ODDS / max(1, 2 * len(holding) * (kinds or len(asked)))
    out = {}
    for key, sets in groups.items():
        seen = collections.Counter(term for one in sets for term in one)
        row: dict = {"sets": len(sets), "of": len(every), "more": [], "never": [], "seldom": [], "absent": [], "always": sorted(term for term in seen if len(sets) > 1 and seen[term] == len(sets))}
        for term in sorted(holding):
            more, fewer = odds(seen[term], len(every), holding[term], len(sets))
            told = {"term": term, "sets": seen[term], "blind": round(len(sets) * holding[term] / len(every), 1)}
            if key in asked and more <= bar:
                row["more"].append(told)
            elif key in asked and fewer <= bar:
                row["never" if not seen[term] else "seldom"].append(told)
            elif not seen[term]:
                row["absent"].append(term)
        for part in ("more", "never", "seldom"):
            row[part].sort(key=lambda told: (-abs(told["sets"] - told["blind"]), told["term"]))
        out[key] = row
    return out


def of_classes(laws: list[tuple[int, frozenset[str]]]) -> dict[int, dict]:
    groups: dict[int, set] = collections.defaultdict(set)
    for number, one in laws:
        groups[number].add(one)
    return linked(groups, {one for _number, one in laws})


def of_ends(laws: list[tuple[dict, frozenset[str]]]) -> list[dict]:
    groups: dict[tuple[str, str], set] = collections.defaultdict(set)
    read: dict[str, set] = collections.defaultdict(set)
    for words, one in laws:
        for start, word in words.items():
            if word not in NOT_READ:
                groups[(start, word)].add(one)
                read[start].add(one)
    found = {key: row for start in ORDER for key, row in linked({key: sets for key, sets in groups.items() if key[0] == start}, read[start], kinds=len(groups)).items()}
    order = {start: i for i, start in enumerate(ORDER)}
    return [{"start": start, "word": word, **{key: row[key] for key in ("sets", "of", "more", "never", "seldom")}}
            for (start, word), row in sorted(found.items(), key=lambda one: (order.get(one[0][0], len(order)), -one[1]["sets"], one[0][1]))
            if row["more"] or row["never"] or row["seldom"]]


def by_term(laws: list[tuple[int, dict, frozenset[str]]], ends: list[dict]) -> list[dict]:
    sets: dict[str, set] = collections.defaultdict(set)
    count, classes = collections.Counter(), collections.defaultdict(set)
    for number, _words, one in laws:
        for term in one:
            sets[term].add(one)
            count[term] += 1
            classes[term].add(number)
    rows = []
    for term in sorted(sets, key=lambda name: (-len(sets[name]), name)):
        row = {"term": term, "sets": len(sets[term]), "laws": count[term], "classes": len(classes[term]), "more": [], "never": [], "seldom": []}
        for end in ends:
            for part in ("more", "never", "seldom"):
                row[part] += [{"start": end["start"], "word": end["word"], "sets": told["sets"], "blind": told["blind"], "of": end["sets"]} for told in end[part] if told["term"] == term]
        rows.append(row)
    return rows


__all__ = ["CONTRACT", "SAID", "by_term", "linked", "odds", "of_classes", "of_ends", "set_of", "side"]
