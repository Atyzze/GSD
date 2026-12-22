from __future__ import annotations

import collections
import math

SHOWN, FEWEST, TOLD = 3, 5, 0.9
SAID = (f"the {SHOWN} classes of {FEWEST} laws or more whose eight words differ from this one's in the fewest starts, the larger first; for each, the one number of a law "
        "(its beta, a zero temperature counted as infinite; its locality and share of swaps; each term's weight, 0 where the law has not the term, and its k) whose "
        f"value above or under one threshold best tells the two apart on the dex's laws. They are told apart where that is so of {TOLD:.0%} of this class and of at most "
        f"{1 - TOLD:.0%} of the other. Laws of one searched zone are near copies, and each counts")


def numbers_of(spec: dict) -> dict[str, float]:
    dynamics = spec.get("dynamics") or {}
    cold = bool(dynamics.get("zero_temperature"))
    out = {"beta": math.inf if cold else float(dynamics.get("beta") or 0.0), "locality": float(dynamics.get("locality") or 0.0),
           "share of swaps": float((dynamics.get("move_mix") or {}).get("swap") or 0.0)}
    weights: dict[str, float] = collections.defaultdict(float)
    for term in spec.get("terms") or []:
        weights[f"weight of {term['op']}"] += float((term.get("coeff") or {}).get("c0") or 0.0)
        if (term.get("params") or {}).get("k") is not None:
            weights[f"k of {term['op']}"] = float(term["params"]["k"])
    return dict(out, **weights)


def threshold(mine: list[float], theirs: list[float]) -> tuple[float, str, float, float, float] | None:
    values = sorted(set(mine) | set(theirs))
    best = None
    for low, high in zip(values, values[1:], strict=False):
        at = low if math.isinf(high) else (low + high) / 2.0
        above = sum(1 for value in mine if value > at) / len(mine), sum(1 for value in theirs if value > at) / len(theirs)
        for side, (one, other) in (("above", above), ("under", (1.0 - above[0], 1.0 - above[1]))):
            if best is None or one - other > best[0]:
                best = (one - other, side, at, one, other)
    return best


def told_by(mine: list[dict], theirs: list[dict]) -> dict | None:
    if min(len(mine), len(theirs)) < FEWEST:
        return None
    ours, others = [numbers_of(spec) for spec in mine], [numbers_of(spec) for spec in theirs]
    found = []
    for name in sorted({name for numbers in ours + others for name in numbers}):
        split = threshold([numbers.get(name, 0.0) for numbers in ours], [numbers.get(name, 0.0) for numbers in others])
        if split is not None:
            found.append((-split[0], name, split))
    if not found:
        return None
    _rank, name, (_gain, side, at, one, other) = min(found)
    return {"what": name, "side": side, "at": at, "mine": one, "theirs": other, "told": bool(one >= TOLD and other <= 1.0 - TOLD)}


def differing(words: dict, other: dict) -> list[dict]:
    return [{"start": start, "here": word, "there": other.get(start)} for start, word in words.items() if other.get(start) != word]


def nearest(number: int, classes: dict[int, dict], specs: dict[int, list[dict]]) -> dict:
    words = classes[number]["words"]
    near = sorted((len(differing(words, row["words"])), -len(specs.get(other) or []), other) for other, row in classes.items() if other != number)
    return {"classes": [{"number": other, "laws": -laws, "differs": differing(words, classes[other]["words"]), "by": told_by(specs.get(number) or [], specs[other])}
                        for _apart, laws, other in [one for one in near if -one[1] >= FEWEST][:SHOWN]],
            "small": [{"number": other, "laws": -laws, "differs": differing(words, classes[other]["words"])} for apart, laws, other in near if apart == 1 and -laws < FEWEST]}


__all__ = ["FEWEST", "SAID", "SHOWN", "TOLD", "differing", "nearest", "numbers_of", "threshold", "told_by"]
