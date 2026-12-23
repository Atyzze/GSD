from __future__ import annotations

import copy
import math

from graph_scale_dynamics.research import class_limits as CL
from graph_scale_dynamics.research import frozen_paper as FP

CONTRACT = "gsd-class-limits-run-1"
NAME = "class_limits_run.json"
AT_N, SWEEPS, SEEDS = 1024, 1000, (0, 1)
STARTS = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")
KEPT, KEPT_AT, IN_PIECES, NONE_LEFT, STRING_DEGREES = "keeps its lattice", 0.5, 0.5, 0.1, (1.5, 2.1)
OUT, OFF = (0.1, 0.3, 0.7, 1.5, 3.0), (0.1, 0.3, 0.6, 0.85, 1.0)
NEAR, REACH, HALVINGS, CLOSE = 0.03, 4.0, 4, 0.0601
LOCALITIES, SWAPS = (0.0, 0.25, 0.5, 0.75, 0.9, 0.95, 0.98, 0.995), (0.0, 0.02, 0.1, 0.3, 0.5, 0.7, 0.9, 0.97)
COLD, HEATS, WARMER, COOLER = -4.0, (-3.0, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0), (0.1, 0.3, 0.6, 1.0), (0.1, 0.3, 0.6, 1.0, 2.0)
TEMPERATURE, LOCALITY, SWAP = "temperature", "locality", "swap"
RULE = (f"every start of a law run once at N={AT_N:,} for {SWEEPS:,} sweeps with one parameter changed: stepped out until a start's word is another, then halved, and both sides of the "
        "edge run once more on another seed. A word is where the start ended: at the cap, empty, its lattice half kept or more, strings, pieces or a web. A start whose word differs "
        "between two seeds as drawn is left out, and a start proved unable to move is not run")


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
    def __init__(self, spec: dict, word, n: int = AT_N):
        self.spec, self.n, self._word, self.said, self.runs = spec, int(n), word, {}, 0
        words = {start: [self.word(spec, start, seed, None, None) for seed in SEEDS] for start in STARTS}
        self.base = {start: found[0] for start, found in words.items() if len(set(found)) == 1}
        self.order = list(self.base)

    def word(self, spec: dict, start: str, seed: int, name, value) -> str:
        key = (name, value, start, seed)
        if key not in self.said:
            if start != FP.RANDOM and FP.zero_temperature(spec) and FP.untouched(spec, start, self.n):
                self.said[key] = CL.EMPTIES if start == FP.EMPTY else KEPT
            else:
                self.said[key] = self._word(spec, start, seed)
                self.runs += 1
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
        for _ in range(HALVINGS):
            if paper is not None and low < paper < high and high - low <= CLOSE * paper:
                break
            middle = (low + high) / 2.0
            if self.others(name, at(middle)):
                high = middle
            else:
                low = middle
        return {"same_to": at(low), "other_at": at(high), "to": self.others(name, at(high), every=True), "again": self.others(name, at(high), every=True, seed=SEEDS[1]),
                "same_again": not self.others(name, at(low), every=True, seed=SEEDS[1])}

    def weights(self) -> list[dict]:
        told, out = CL.limits(self.spec, self.n), []
        paper = {row["term"]: row for row in told["parameters"]}
        for i, value in enumerate(CL.weights(self.spec, self.n)):
            row = {"term": CL.name_of(self.spec["terms"][i]), "value": value}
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
        if FP.zero_temperature(self.spec):
            rises = sorted(rise for start in CL.starts() if not isinstance(rows := CL.rows_of(self.spec, start, self.n), str) for _kind, counts in rows
                           if (rise := abs(math.fsum(c * r for c, r in zip(CL.weights(self.spec, self.n), counts, strict=True)))) > 0)
            middle = rises[len(rises) // 2]
            return {"value": 0.0, "up": self.edge(TEMPERATURE, HEATS, lambda step: middle * 10.0 ** step, same_to=COLD)}
        own = 1.0 / float(self.spec["dynamics"]["beta"])
        return {"value": own, "up": self.edge(TEMPERATURE, WARMER, lambda step: own * 10.0 ** step), "down": self.edge(TEMPERATURE, COOLER, lambda step: own * 10.0 ** -step)}

    def shares(self, name: str) -> dict:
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

    def reading(self) -> dict:
        out = {"base": self.base, "unsteady": [start for start in STARTS if start not in self.base], "weights": self.weights(), TEMPERATURE: self.temperature(),
               LOCALITY: self.shares(LOCALITY), SWAP: self.shares(SWAP)}
        return dict(out, runs=self.runs)


__all__ = ["AT_N", "CONTRACT", "KEPT", "LOCALITIES", "LOCALITY", "NAME", "RULE", "SEEDS", "STARTS", "SWAP", "SWAPS", "SWEEPS", "Sweep", "TEMPERATURE", "ended",
           "with_parameter"]
