from __future__ import annotations

import collections
import copy
import math

from graph_scale_dynamics.research import class_limits as CL
from graph_scale_dynamics.research import frozen_paper as FP
from graph_scale_dynamics.research.range_edges import STARTS

CONTRACT = "gsd-class-limits-run-1"
NAME = "class_limits_run.json"
AT_N, SWEEPS, STAGES, SEEDS, MORE_SEEDS = 1024, 1000, 8, (0, 1), (2, 3, 4)
NUMBERS = "the law's own"
KEPT, KEPT_AT, IN_PIECES, NONE_LEFT, STRING_DEGREES = "keeps its lattice", 0.5, 0.5, 0.1, (1.5, 2.1)
OUT, OFF = (0.1, 0.3, 0.7, 1.5, 3.0), (0.1, 0.3, 0.6, 0.85, 1.0)
NEAR, REACH, HALVINGS, CLOSE = 0.03, 4.0, 4, 0.0601
TOUCHING, BESIDE_A_LOCK, ROUNDING = 1e-5, 1e-6, 1e-12
LOCALITIES, SWAPS = (0.0, 0.25, 0.5, 0.75, 0.9, 0.95, 0.98, 0.995), (0.0, 0.02, 0.1, 0.3, 0.5, 0.7, 0.9, 0.97)
COLD, HEATS, WARMER, COOLER = -4.0, (-3.0, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0), (0.1, 0.3, 0.6, 1.0), (0.1, 0.3, 0.6, 1.0, 2.0)
TEMPERATURE, LOCALITY, SWAP, PROOF = "temperature", "locality", "swap", "proof"
RULE = (f"every start of a law run once at N={AT_N:,} for {SWEEPS:,} sweeps with one parameter changed: stepped out until a start's word is another, then halved, and both sides of the "
        "edge run once more on another seed. A word is where the start ended: at the cap, empty, its lattice half kept or more, strings, pieces or a web. A start whose word differs "
        "between two seeds as drawn is left out. A start proved unable to move is not run, but for once beside each edge that would take it apart, where it must not move. Every run has the law's own random "
        "numbers, so at zero temperature a run says between which values of a weight it would be the same to the bit: it is not made again there, and an edge lies between the last value of the one run and the first of the other. "
        "The law as drawn is run on three more seeds from every start")


def ended(mean_degree: float, largest: float, left: float | None, at_cap: bool) -> str:
    if at_cap:
        return CL.AT_CAP
    if mean_degree < NONE_LEFT:
        return CL.EMPTIES
    if left is not None and left >= KEPT_AT:
        return KEPT
    if STRING_DEGREES[0] <= mean_degree <= STRING_DEGREES[1]:
        return CL.STRINGS
    return CL.PIECES if largest < IN_PIECES else CL.WEB


def with_parameter(spec: dict, name, value: float, n: int = AT_N) -> dict:
    out = copy.deepcopy(spec)
    dynamics = out["dynamics"]
    if isinstance(name, int):
        out["terms"][name]["coeff"]["c0"] *= value / CL.weights(spec, n)[name]
    elif name == TEMPERATURE:
        dynamics["zero_temperature"] = value <= 0
        if value > 0:
            dynamics["beta"] = 1.0 / value
    elif name == LOCALITY:
        dynamics["locality"] = value
    elif name == SWAP:
        dynamics["move_mix"] = {"add": (1.0 - value) / 2.0, "delete": (1.0 - value) / 2.0, "swap": value}
    else:
        raise ValueError(f"no parameter {name!r}")
    return out


class Sweep:
    def __init__(self, spec: dict, word, n: int = AT_N, *, said: list | None = None, tell=None):
        self.spec, self.n, self._word, self.tell, self.at = spec, int(n), word, tell, "as drawn"
        self.said = {(name, value, start, seed): found for name, value, start, seed, found in said or []}
        self.runs, self.told = len(self.said), 0
        self.known: dict[tuple, list[tuple[float, float, str]]] = {}
        words = {start: [self.word(spec, start, seed, None, None) for seed in SEEDS] for start in STARTS}
        self.base = {start: found[0] for start, found in words.items() if len(set(found)) == 1}
        self.order = list(self.base)

    def words(self) -> list:
        return [[*key, found] for key, found in self.said.items()]

    def word(self, spec: dict, start: str, seed: int, name, value) -> str:
        key = (name, value, start, seed)
        if key not in self.said:
            if self.tell is not None:
                self.tell(self)
            if start != FP.RANDOM and FP.zero_temperature(spec) and FP.untouched(spec, start, self.n):
                self.said[key] = CL.EMPTIES if start == FP.EMPTY else KEPT
            else:
                self.said[key] = self.known_word(start, seed, name, value) or self.learnt(spec, start, seed, name)
            self.runs = len(self.said) - self.told
        return self.said[key]

    def known_word(self, start: str, seed: int, name, value) -> str | None:
        found = self.around(start, seed, name, value)
        self.told += found is not None
        return None if found is None else found[2]

    def around(self, start: str, seed: int, name, value) -> tuple[float, float, str] | None:
        return next((one for one in self.known.get((start, seed, name), ()) if one[0] <= value <= one[1]), None) if isinstance(name, int) else None

    def learnt(self, spec: dict, start: str, seed: int, name) -> str:
        found = self._word(spec, start, seed)
        between = getattr(self._word, "between", None)
        if between is not None and (name is None or isinstance(name, int)):
            for i in range(len(between)) if name is None else (name,):
                self.known.setdefault((start, seed, i), []).append((*between[i], found))
        return found

    def run(self, spec: dict, start: str, seed: int, name, value) -> str:
        key = (name if isinstance(name, str) else f"{name[0]} {name[1]}", value, start, seed)
        if key not in self.said:
            if self.tell is not None:
                self.tell(self)
            self.said[key] = self._word(spec, start, seed)
            self.runs = len(self.said) - self.told
        return self.said[key]

    def others(self, name, value: float, *, every: bool = False, seed: int = SEEDS[0]) -> dict[str, str]:
        spec, out = with_parameter(self.spec, name, value, self.n), {}
        for start in list(self.order):
            found = self.word(spec, start, seed, name, value)
            if found != self.base[start]:
                out[start] = found
                if not every:
                    self.order.remove(start)
                    self.order.insert(0, start)
                    break
        return out

    def edge(self, name, steps, at, *, same_to: float = 0.0, paper: float | None = None) -> dict:
        low, high = same_to, None
        for step in steps:
            if self.others(name, at(step)):
                high = step
                break
            low = step
        if high is None:
            return {"same_to": at(low), "other_at": None}
        low, high = self.closed_in(name, at, low, high)
        for _ in range(HALVINGS):
            if high - low <= TOUCHING * high or paper is not None and low < paper < high and high - low <= CLOSE * paper:
                break
            middle = (low + high) / 2.0
            if self.others(name, at(middle)):
                high = middle
            else:
                low = middle
            low, high = self.closed_in(name, at, low, high)
        to = self.others(name, at(high), every=True)
        return {"same_to": at(low), "other_at": at(high), "to": to, "again": self.others(name, at(high), every=True, seed=SEEDS[1]),
                "same_again": not self.others(name, at(low), every=True, seed=SEEDS[1]), **self.proof(name, at(low), to)}

    def span(self, start: str, i: int, value: float) -> tuple[float, float] | None:
        found = self.around(start, SEEDS[0], i, value)
        if found is not None:
            return found[:2]
        rows = CL.rows_of(self.spec, start, self.n) if start != FP.RANDOM and FP.zero_temperature(self.spec) else FP.HEAT
        lock = None if isinstance(rows, str) else CL.between(rows, CL.weights(self.spec, self.n), i)
        low, high = (-math.inf, -math.inf) if lock is None else (lock[0][0], lock[1][0])
        room = BESIDE_A_LOCK * max(abs(value), max((abs(at) for at in (low, high) if math.isfinite(at)), default=0.0))
        return (low + room, high - room) if low + room <= value <= high - room else None

    def closed_in(self, i, at, low: float, high: float) -> tuple[float, float]:
        if not isinstance(i, int):
            return low, high
        own, near, far = at(0.0), at(low), at(high)
        up, room = far > near, ROUNDING * max(abs(own), abs(near), abs(far))
        changed = [span for start in self.order if self.said.get((i, far, start, SEEDS[0]), self.base[start]) != self.base[start] and (span := self.span(start, i, far))]
        held = [self.span(start, i, near) for start in self.order]
        first = min((abs(span[0 if up else 1] - own) + room for span in changed), default=high)
        last = min((abs(span[1 if up else 0] - own) - room if span else low for span in held), default=low)
        return min(max(low, last), high), max(min(high, first), low)

    def proof(self, name, value: float, starts) -> dict:
        spec = with_parameter(self.spec, name, value, self.n)
        if not FP.zero_temperature(spec):
            return {}
        locked = [start for start in starts if start != FP.RANDOM and FP.untouched(spec, start, self.n)]
        ran = {start: self.run(spec, start, SEEDS[1], (PROOF, name), value) for start in locked}
        return {"proved": {start: found == self.base[start] for start, found in ran.items()}} if ran else {}

    def weights(self) -> list[dict]:
        told, out = CL.limits(self.spec, self.n), []
        paper = {row["term"]: row for row in told["parameters"]}
        for i, value in enumerate(CL.weights(self.spec, self.n)):
            row = {"term": CL.name_of(self.spec["terms"][i]), "value": value}
            self.at = row["term"]
            for side, sign in (("down", -1.0), ("up", 1.0)):
                first = next((edge for edge in (paper.get(i) or {}).get(side) or [] if edge["does"] != "ends"), None)
                far = None if first is None else abs(first["at"] - value)
                steps = [step * abs(value) for step in (OUT if (sign > 0) == (value > 0) else OFF)]
                if far is not None and far <= REACH * abs(value):
                    steps = [s for s in steps if s < 0.6 * far] + [(1.0 - NEAR) * far, (1.0 + NEAR) * far] + [s for s in steps if s > 1.2 * far]
                row[side] = self.edge(i, steps, lambda step, value=value, sign=sign: value + sign * step, paper=far)
            out.append(row)
        return out

    def temperature(self) -> dict:
        self.at = TEMPERATURE
        if FP.zero_temperature(self.spec):
            rises = sorted(rise for start in CL.starts() if not isinstance(rows := CL.rows_of(self.spec, start, self.n), str) for _kind, counts in rows
                           if (rise := abs(math.fsum(c * r for c, r in zip(CL.weights(self.spec, self.n), counts, strict=True)))) > 0)
            middle = rises[len(rises) // 2]
            return {"value": 0.0, "up": self.edge(TEMPERATURE, HEATS, lambda step: middle * 10.0 ** step, same_to=COLD)}
        own = 1.0 / float(self.spec["dynamics"]["beta"])
        return {"value": own, "up": self.edge(TEMPERATURE, WARMER, lambda step: own * 10.0 ** step), "down": self.edge(TEMPERATURE, COOLER, lambda step: own * 10.0 ** -step)}

    def shares(self, name: str) -> dict:
        self.at = name
        own = float(self.spec["dynamics"].get("locality") or 0.0) if name == LOCALITY else FP.swap_share(self.spec)
        grid = LOCALITIES if name == LOCALITY else SWAPS
        found = {at: self.others(name, at, every=True) for at in grid}
        low, high = own, own
        below, above = [at for at in grid if at <= own], [at for at in grid if at > own]
        first_below = next((at for at in reversed(below) if found[at]), None)
        first_above = next((at for at in above if found[at]), None)
        low = min([at for at in below if first_below is None or at > first_below], default=own)
        high = max([at for at in above if first_above is None or at < first_above], default=own)
        return {"value": own, "down": {"same_to": low, "other_at": first_below, "to": found.get(first_below) or {}},
                "up": {"same_to": high, "other_at": first_above, "to": found.get(first_above) or {}}}

    def seeds(self) -> dict[str, dict[str, int]]:
        self.at = "as drawn, more seeds"
        return {start: dict(collections.Counter(self.word(self.spec, start, seed, None, None) for seed in SEEDS + MORE_SEEDS)) for start in STARTS}

    def reading(self) -> dict:
        out = {"base": self.base, "seeds": self.seeds(), "unsteady": [start for start in STARTS if start not in self.base], "weights": self.weights(), TEMPERATURE: self.temperature(),
               LOCALITY: self.shares(LOCALITY), SWAP: self.shares(SWAP)}
        return dict(out, runs=self.runs, told=self.told)


LOCK, UNLOCKED, TURNS, NEITHER = "a locked start goes at the edge worked out", "a free start is locked at the edge worked out", "at the turn of the least degree", "at no edge worked out"
ROOM = 0.04


def _kind(told: list[dict], locked: set[str], changed, low: float, high: float) -> str:
    here = [edge for edge in told if low <= edge["at"] <= high]
    if any(edge["does"] == CL.LEAVES and edge["start"] in locked and edge["start"] in changed for edge in here):
        return LOCK
    if any(edge["does"] == CL.ENTERS and edge["start"] in changed for edge in here):
        return UNLOCKED
    return TURNS if any(edge["does"] == "ends" for edge in here) else NEITHER


def beside_paper(spec: dict, reading: dict, n: int = AT_N, *, tries: int = 40) -> list[dict]:
    if not FP.zero_temperature(spec):
        return []
    told, out = CL.limits(spec, n), []
    locked = set(told["locked"])
    for i, row in enumerate(reading.get("weights") or []):
        for side in ("down", "up"):
            edge = row[side]
            if edge.get("other_at") is None:
                continue
            value, low, high = float(row["value"]), *sorted((float(edge["same_to"]), float(edge["other_at"])))
            room, half, edges, changed = ROOM * abs(edge["other_at"] - value), (high - low) / 2.0, told["parameters"][i][side], set(edge["to"])
            chance: dict[str, float] = {}
            for t in range(tries):
                at = value + (edge["other_at"] - value) * (0.4 + 1.2 * (t + 0.5) / tries)
                kind = _kind(edges, locked, changed, at - half - room, at + half + room)
                chance[kind] = chance.get(kind, 0.0) + 1.0 / tries
            out.append({"term": row["term"], "side": side, "kind": _kind(edges, locked, changed, low - room, high + room), "locked_first": bool(locked & changed), "chance": chance,
                        "again": all((edge.get("again") or {}).get(start) == word for start, word in edge["to"].items())})
    return out


def committed() -> dict[str, dict]:
    import json

    from graph_scale_dynamics.resources import committed as C
    path = C.path(NAME)
    held = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    return dict(held.get("laws") or {}) if held.get("contract") == CONTRACT else {}


def largest_piece(n: int, edges) -> int:
    parent = list(range(n))

    def root(node: int) -> int:
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for u, v in edges:
        one, two = root(u), root(v)
        if one != two:
            parent[one] = two
    sizes: dict[int, int] = {}
    for node in range(n):
        at = root(node)
        sizes[at] = sizes.get(at, 0) + 1
    return max(sizes.values())


class OnEngine:
    def __init__(self, law: str, run_simulation, n: int = AT_N, sweeps: int = SWEEPS):
        from graph_scale_dynamics.measurements import random_starts
        self.law, self.simulate, self.n, self.sweeps, self.between = law, run_simulation, int(n), int(sweeps), None
        self.drawn = random_starts.drawn_family(law, "random", float(CL.CAP))

    def __call__(self, spec: dict, start: str, seed: int) -> str:
        from graph_scale_dynamics.research import watched_runs
        if not watched_runs.can_watch(spec):
            self.between = None
            return self._word(self.simulate, spec, start, seed)
        with watched_runs.Watched(spec, self.n) as watched:
            found = self._word(watched.simulate, spec, start, seed)
        self.between = watched.between
        return found

    def _word(self, simulate, spec: dict, start: str, seed: int) -> str:
        from graph_scale_dynamics.measurements import starts
        from graph_scale_dynamics.research import film
        n, label = self.n, None if start == FP.EMPTY else self.drawn if start == FP.RANDOM else starts.named(start).family
        given = {**film.starts_for(start, label, n, seed), **film.work_of(n), "only": start, "mean_degree_cap": float(CL.CAP), "identity_fingerprint": self.law}
        checkpoint, moves, to = None, None, self.sweeps // STAGES
        while True:
            made = simulate(spec, n, seed, target_sweeps=min(to, self.sweeps), resume_checkpoint=checkpoint, **given)
            checkpoint = made["sampling_checkpoint"]
            chain = next(chain for chain in checkpoint["chains"] if chain.get("start") == start)
            at_cap = made["termination"].get("reason") == "mean_degree_cap"
            taken = sum(int(count) for count in (chain.get("accepted") or {}).values())
            if at_cap or to >= self.sweeps or taken == moves:
                break
            moves, to = taken, to * 2
        edges = [(int(u), int(v)) for u, v in chain["edge_list"]]
        begun = set() if start in (FP.EMPTY, FP.RANDOM) else {(min(u, v), max(u, v)) for u, v in FP.edges_of(start, n)}
        left = None if not begun else sum((min(u, v), max(u, v)) in begun for u, v in edges) / len(begun)
        return ended(2.0 * len(edges) / n, largest_piece(n, edges) / n, left, at_cap)


__all__ = ["AT_N", "LOCK", "NEITHER", "TURNS", "UNLOCKED", "beside_paper", "CONTRACT", "KEPT", "LOCALITIES", "LOCALITY", "NAME", "RULE", "SEEDS", "STARTS", "SWAP", "SWAPS", "SWEEPS", "Sweep", "TEMPERATURE", "committed", "ended",
           "largest_piece", "OnEngine", "with_parameter"]
