from __future__ import annotations

import collections
import math
from copy import deepcopy
from dataclasses import dataclass, field

from graph_scale_dynamics.dsl.dsl import fingerprint, normalize

CONTRACT = "gsd-law-edges-1"
SEEDS, AGAIN, SURE_SEEDS = 4, 8, 16
HALF, STEADY, NONE_OF = 0.5, 0.9, 6
HALVINGS, CLOSE, FIGURES = 5, 0.04, 4
OUT, OFF = (1.15, 1.4, 2.0, 4.0), (0.85, 0.6, 0.3, 0.0)
SHARE_UP, SHARE_DOWN, SHARE_CLOSE, SHARE_MOST = (0.15, 0.4, 0.7, 0.95), (0.6, 0.3, 0.0), 0.03, 0.98
BALANCE, BALANCE_CLOSE = (0.02, 0.06, 0.15, 0.35), 0.01
SLOWEST, GAIN, ROUNDS, TOGETHER = 0.25, 1.2, 4, 6
BETA, SWAP, IN_SHARE, LOCALITY, DEGREE = "beta", "swaps", "additions among in and out", "locality", " degree"
UP, DOWN = "up", "down"
HELD, LOST, OPEN, ASK = "held", "lost", "open", "ask"
FLAT, SPHERES, CURVED, LATE = "a flat closed sheet", "closed spheres", "a curved closed sheet", "not there in time"
SAID = ("what a law does is taken from its own runs: the word nine in ten of its seeds end with, from the starts that do not begin there. Then one of its parameters is moved at a time, each weight, the degree its anchor asks for, its temperature, its share of swaps, "
        "how its other moves divide into additions and deletions, and its locality, further and further until half the seeds or more end otherwise, and the step in which that happened is halved; both sides of an edge are run on as many seeds again. "
        "Between the edges the fastest law with the same end is looked for: the best values of each parameter together, then steps round the best law so far")


@dataclass
class Tally:
    asked: int = 0
    words: collections.Counter = field(default_factory=collections.Counter)
    sweeps: list = field(default_factory=list)
    seconds: list = field(default_factory=list)

    def ended(self) -> int:
        return sum(self.words.values())


@dataclass(frozen=True)
class Axis:
    name: str
    own: float
    up: tuple
    down: tuple
    close: float
    whole: bool = False


def rounded(value: float) -> float:
    return float(f"{float(value):.{FIGURES}g}") + 0.0


def _key(term: dict) -> str:
    return str(term["op"])


def drawn_axes(spec: dict) -> list[Axis]:
    out, dynamics = [], spec["dynamics"]
    for term in spec["terms"]:
        own = float(term["coeff"]["c0"])
        out.append(Axis(_key(term), own, tuple(rounded(own * step) for step in OUT), tuple(rounded(own * step) for step in OFF), CLOSE * abs(own)))
        if "k" in (term.get("params") or {}):
            k = int(term["params"]["k"])
            out.append(Axis(_key(term) + DEGREE, k, (k + 1, k + 2), tuple(at for at in (k - 1, k - 2) if at >= 1), 1.0, True))
    if not dynamics.get("zero_temperature"):
        beta = float(dynamics["beta"])
        out.append(Axis(BETA, beta, tuple(rounded(beta * step) for step in OUT[:-1]), tuple(rounded(beta * step) for step in OFF[:-1]), CLOSE * beta))
    mix = dynamics["move_mix"]
    swap, inside = float(mix.get("swap") or 0.0), float(mix["add"]) + float(mix["delete"])
    for name, own in ((SWAP, swap), (LOCALITY, float(dynamics.get("locality") or 0.0))):
        up = dict.fromkeys(at for step in SHARE_UP if (at := rounded(own + (1.0 - own) * step)) <= SHARE_MOST)
        out.append(Axis(name, own, tuple(up), tuple(dict.fromkeys(rounded(own * step) for step in SHARE_DOWN)) if own > 0 else (), SHARE_CLOSE))
    if inside > 0:
        own = rounded(float(mix["add"]) / inside)
        out.append(Axis(IN_SHARE, own, tuple(at for step in BALANCE if (at := rounded(own + step)) < 1.0), tuple(at for step in BALANCE if (at := rounded(own - step)) > 0.0), BALANCE_CLOSE))
    return out


def beside(axis: Axis, known: dict | None, side: str) -> tuple:
    steps = axis.up if side == UP else axis.down
    if not known or axis.whole:
        return steps
    held, lost = known["held_to"], known["lost_at"]
    if lost is None:
        return tuple(dict.fromkeys(value for value in (rounded((axis.own + held) / 2.0), held) if value != axis.own))
    room = max(abs(lost - held), axis.close)
    away = 1.0 if lost > held else -1.0
    near = [value for value in (rounded(held - away * 3.0 * room), held) if (value - axis.own) * away > 0]
    return tuple(dict.fromkeys([*near, lost, *(value for value in (rounded(lost + away * 3.0 * room),) if (value - steps[-1]) * away <= 0)]))


def axes(spec: dict, known: dict | None = None) -> list[Axis]:
    drawn = drawn_axes(spec)
    return drawn if not known else [Axis(axis.name, axis.own, *(beside(axis, (known.get(axis.name) or {}).get(side), side) for side in (UP, DOWN)), axis.close, axis.whole) for axis in drawn]


def with_values(spec: dict, values: dict) -> dict:
    new = deepcopy(spec)
    held = {_key(term): term for term in new["terms"]}
    dynamics = new["dynamics"]
    mix = dynamics["move_mix"]
    swap, inside = float(mix.get("swap") or 0.0), float(mix["add"]) + float(mix["delete"])
    share = float(mix["add"]) / inside if inside else 0.5
    for name, value in values.items():
        if name == BETA:
            dynamics["beta"] = float(value)
        elif name == LOCALITY:
            dynamics["locality"] = float(value)
        elif name == SWAP:
            swap = float(value)
        elif name == IN_SHARE:
            share = float(value)
        elif name.endswith(DEGREE):
            held[name.removesuffix(DEGREE)]["params"]["k"] = int(value)
        else:
            held[name]["coeff"]["c0"] = float(value)
    if SWAP in values or IN_SHARE in values:
        dynamics["move_mix"] = {"add": float(f"{(1.0 - swap) * share:.12g}"), "delete": float(f"{(1.0 - swap) * (1.0 - share):.12g}"), "swap": swap}
    new["terms"] = [term for term in new["terms"] if float(term["coeff"]["c0"])]
    return normalize(new)


def word_of(row: dict, n: int) -> str:
    from graph_scale_dynamics.research import limit_sweep
    said = row.get("run_report") or {}
    if said.get("closed"):
        sheets = said.get("sheets") or []
        if all(one.get("flat") for one in sheets):
            return FLAT
        return SPHERES if all(one.get("name") == "sphere" for one in sheets) else CURVED
    mean = 2.0 * float(row.get("edges") or 0) / int(n)
    return limit_sweep.ended(mean, float(row.get("largest_piece") if row.get("largest_piece") is not None else 1.0), None, bool(row.get("at_cap")))


def observed(tally: Tally) -> tuple[str | None, float]:
    if not tally.ended():
        return None, 0.0
    word, count = tally.words.most_common(1)[0]
    return word, count / tally.ended()


def none_does(tally: Tally, word: str) -> bool:
    return tally.ended() >= NONE_OF and not tally.words[word]


def standing(tally: Tally | None, word: str, starts: int, seeds: int = SEEDS) -> str:
    if tally is None or tally.asked < starts * seeds:
        return ASK
    yes, no = tally.words[word], tally.ended() - tally.words[word]
    if no > (1.0 - HALF) * tally.asked:
        return LOST
    return HELD if yes >= HALF * tally.asked else OPEN


class Walk:
    def __init__(self, spec: dict, word: str, tallies: dict[str, Tally], starts: int, given_up=(), *, seeds: tuple[int, int] = (SEEDS, AGAIN), known: dict | None = None):
        self.spec, self.word, self.tallies, self.starts, self.given_up, self.seeds, self.known = spec, word, tallies, starts, set(given_up), seeds, known
        self.asks: dict[str, dict] = {}

    def law(self, values: dict) -> str | None:
        try:
            return fingerprint(with_values(self.spec, values))
        except (ValueError, KeyError):
            return None

    def look(self, values: dict, seeds: int | None = None) -> str:
        law, seeds = self.law(values), self.seeds[0] if seeds is None else seeds
        if law is None or law in self.given_up:
            return LOST
        found = standing(self.tallies.get(law), self.word, self.starts, seeds)
        if found == ASK:
            held = self.asks.setdefault(law, {"values": values, "seeds": seeds})
            held["seeds"] = max(held["seeds"], seeds)
        return found

    def side(self, axis: Axis, side: str) -> dict:
        steps = axis.up if side == UP else axis.down
        found = [self.look({axis.name: value}) for value in steps]
        low, high = axis.own, None
        for value, said in zip(steps, found, strict=True):
            if said in (ASK, OPEN):
                return self._told(axis, low, high, False)
            if said == LOST:
                high = value
                break
            low = value
        for _ in range(HALVINGS if high is not None and not axis.whole else 0):
            middle = rounded(math.copysign(math.sqrt(low * high), low) if low * high > 0 and max(abs(low), abs(high)) > 3 * min(abs(low), abs(high)) else (low + high) / 2.0)
            if abs(high - low) <= axis.close * 1.0001 or middle in (low, high):
                break
            said = self.look({axis.name: middle})
            if said in (ASK, OPEN):
                return self._told(axis, low, high, False)
            low, high = (middle, high) if said == HELD else (low, middle)
        sure = [self.look({axis.name: value}, self.seeds[1]) for value in (low, high) if value is not None and value != axis.own]
        return self._told(axis, low, high, not any(said in (ASK, OPEN) for said in sure))

    def _told(self, axis: Axis, low: float, high: float | None, closed: bool) -> dict:
        return {"held_to": low, "lost_at": high, "closed": closed, "at_held": self.shown({axis.name: low} if low != axis.own else {}), "at_lost": None if high is None else self.shown({axis.name: high})}

    def shown(self, values: dict) -> dict | None:
        law = self.law(values)
        tally = self.tallies.get(law)
        return None if tally is None else {"law": law, **told(tally, self.word)}

    def edges(self) -> dict[str, dict]:
        out = {}
        for axis in axes(self.spec, self.known):
            out[axis.name] = {"own": axis.own, **{side: self.side(axis, side) for side in (DOWN, UP) if (axis.up if side == UP else axis.down)}}
        return out


def slow_sweeps(tally: Tally, word: str) -> float | None:
    if not tally.ended() or tally.words[word] < STEADY * tally.ended():
        return None
    held = sorted(max(1.0, float(sweep)) for sweep in tally.sweeps)
    if not held:
        return None
    tail = held[-max(1, math.ceil(SLOWEST * len(held))):]
    return math.exp(sum(map(math.log, tail)) / len(tail))


def told(tally: Tally, word: str) -> dict:
    held, seconds = sorted(tally.sweeps), sorted(tally.seconds)
    slow = slow_sweeps(tally, word)
    other = [[name, count] for name, count in tally.words.most_common() if name != word]
    return {"yes": tally.words[word], "of": tally.ended(), "asked": tally.asked, "else": other[:3], "middle_sweep": None if not held else round(held[(len(held) - 1) // 2], 1),
            "slow_sweep": None if slow is None else round(slow, 1), "middle_seconds": None if not seconds else round(seconds[(len(seconds) - 1) // 2], 2)}


def all_closed(edges: dict) -> bool:
    return all(found[side]["closed"] for found in edges.values() for side in (DOWN, UP) if side in found)


def between(edges: dict, name: str) -> tuple[float, float]:
    held = [edges[name][side]["held_to"] for side in (DOWN, UP) if side in edges[name]] + [edges[name]["own"]]
    return min(held), max(held)


def best_values(walk: Walk, asked: dict[str, dict]) -> list[tuple[str, float, float]]:
    drawn = slow_sweeps(walk.tallies[fingerprint(walk.spec)], walk.word)
    best: dict[str, tuple[float, float]] = {}
    for law, one in asked.items():
        if len(one["values"]) != 1 or law not in walk.tallies or walk.tallies[law].ended() < walk.starts * SEEDS:
            continue
        slow = slow_sweeps(walk.tallies[law], walk.word)
        [(name, value)] = one["values"].items()
        if slow is not None and (name not in best or slow < best[name][1]):
            best[name] = (value, slow)
    gains = [(name, value, (drawn or math.inf) / slow) for name, (value, slow) in best.items()]
    return sorted((one for one in gains if one[2] >= GAIN), key=lambda one: -one[2])


def first_tries(walk: Walk, edges: dict, asked: dict[str, dict]) -> list[dict]:
    best = best_values(walk, asked)[:TOGETHER]
    out = [{name: value for name, value, _gain in best[:count]} for count in range(2, len(best) + 1)]
    out += [{one[0]: one[1], other[0]: other[1]} for at, one in enumerate(best[:4]) for other in best[at + 1:4]]
    own = {name: found["own"] for name, found in edges.items()}
    half = {name: rounded((float(own[name]) + float(value)) / 2.0) for name, value, _gain in best if not name.endswith(DEGREE)}
    return [one for one in [*out, half] if len(one) > 1]


def next_tries(values: dict, edges: dict) -> list[dict]:
    out = []
    for name, found in edges.items():
        if name.endswith(DEGREE):
            continue
        low, high = between(edges, name)
        at, room = float(values.get(name, found["own"])), high - low
        for to in (at - room / 5.0, at + room / 5.0):
            value = rounded(min(high, max(low, to)))
            if value != rounded(at) and not (value == 0.0 and name not in (SWAP, LOCALITY)):
                out.append({**values, name: value})
    return out


def fastest(tallies: dict[str, Tally], word: str, laws, enough: int) -> list[tuple[str, float]]:
    found = [(law, slow) for law in laws if law in tallies and tallies[law].ended() >= enough and (slow := slow_sweeps(tallies[law], word)) is not None]
    return sorted(found, key=lambda one: one[1])


__all__ = ["AGAIN", "NONE_OF", "none_does", "Axis", "CONTRACT", "CURVED", "FLAT", "HELD", "LATE", "LOST", "OPEN", "ASK", "ROUNDS", "SAID", "SEEDS", "SPHERES", "STEADY", "SURE_SEEDS", "Tally", "Walk", "all_closed", "axes", "best_values", "between", "fastest", "first_tries",
           "next_tries", "observed", "rounded", "slow_sweeps", "standing", "told", "with_values", "word_of"]
