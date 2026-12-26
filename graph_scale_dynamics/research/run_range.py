from __future__ import annotations

import math

import numpy as np

from graph_scale_dynamics.dsl.dsl import beta_at, coefficient, dynamics_settings
from graph_scale_dynamics.engine import engine as E

CONTRACT = "gsd-run-range-1"
COUNTS = ("triangle_count", "triangle_edge_overlap", "square_count", "square_edge_overlap", "induced_square_count",
          "degree_neighbor_gradient")
ANCHORS = tuple(range(1, 65))
AXES = ("edge_count", "degree_square_sum", "degree_cube_sum", "degree_fourth_sum", *COUNTS,
        *(f"degree_anchor_abs {k}" for k in ANCHORS))
AT = {name: place for place, name in enumerate(AXES)}
ROUNDING = 1e-9
SAME, OTHER, UNSURE = "the same run", "another run", "too near an edge to say"
UNCOUNTED = "a term this run did not count"


def zero_temperature(law: dict) -> bool:
    return bool((law.get("dynamics") or {}).get("zero_temperature"))


def moves_of(law: dict) -> tuple:
    settings, mix = dynamics_settings(law), law["dynamics"]["move_mix"]
    return (zero_temperature(law), float(settings["locality"]), str(settings["local_move"]),
            *(float(mix.get(kind) or 0.0) for kind in ("add", "delete", "swap")))


def axis_of(term: dict) -> dict[str, float]:
    op, k = term["op"], int((term.get("params") or {}).get("k") or 0)
    if op == "wedge_count":
        return {"degree_square_sum": 0.5, "edge_count": -1.0}
    if op == "degree_anchor":
        return {"degree_square_sum": 1.0, "edge_count": -4.0 * k}
    return {f"degree_anchor_abs {k}" if op == "degree_anchor_abs" else op: 1.0}


def counts_of(law: dict) -> frozenset:
    return frozenset(term["op"] for term in law["terms"]) & frozenset(COUNTS)


def couplings(law: dict, n: int) -> np.ndarray:
    out = np.zeros((len(law["terms"]), len(AXES)))
    beta = 1.0 if zero_temperature(law) else beta_at(law, n)
    for row, term in zip(out, law["terms"], strict=True):
        for name, share in axis_of(term).items():
            if name not in AT:
                raise ValueError(f"no range is worked out for a law with {term['op']}")
            row[AT[name]] += beta * coefficient(term, int(n)) * share
    return out


class Range:
    def __init__(self, changes: np.ndarray, low: np.ndarray, high: np.ndarray, moves: tuple, counted: frozenset):
        self.changes, self.low, self.high, self.moves, self.counted = changes, low, high, moves, counted

    def of(self, law: dict, n: int) -> str:
        if moves_of(law) != self.moves:
            return OTHER
        if not counts_of(law) <= self.counted:
            return UNCOUNTED
        each = couplings(law, n)
        used = np.flatnonzero(np.abs(each).max(axis=0))
        total, size = each[:, used].sum(axis=0), np.abs(each[:, used]).sum(axis=0)
        unsure = False
        for first in range(0, len(self.changes), 4096):
            part = slice(first, first + 4096)
            change = self.changes[part][:, used]
            rise, room = change @ total, np.abs(change) @ size
            rise[np.abs(rise) <= E.EXACT_ZERO_SHARE * room] = 0.0
            room *= ROUNDING
            low, high = self.low[part], self.high[part]
            if self.moves[0]:
                taken = high <= 0.0
                if np.any(taken != (rise <= 0.0)):
                    return OTHER
                unsure = unsure or bool(np.any((rise != 0.0) & (np.abs(rise) < room)))
                continue
            if np.any((rise < low) | (rise >= high)):
                return OTHER
            unsure = unsure or bool(np.any((rise - low < room) | (high - rise < room)))
        return UNSURE if unsure else SAME

    def edges(self, law: dict, n: int) -> list[dict]:
        each = couplings(law, n)
        parts = self.changes @ each.T
        rise, out = parts.sum(axis=1), []
        for place, term in enumerate(law["terms"]):
            step, rest = parts[:, place], rise - parts[:, place]
            moved = np.abs(step) > 0.0
            with np.errstate(divide="ignore", invalid="ignore"):
                to_low, to_high = (self.low - rest) / step, (self.high - rest) / step
            above = np.concatenate([to_low[moved & (step > 0)], to_high[moved & (step < 0)]])
            below = np.concatenate([to_high[moved & (step > 0)], to_low[moved & (step < 0)]])
            shares = (min(1.0, float(np.nanmax(above, initial=-math.inf))), max(1.0, float(np.nanmin(below, initial=math.inf))))
            value = float(term["coeff"]["c0"])
            ends = sorted(share * value + 0.0 for share in shares)
            out.append({"op": term["op"], "params": dict(term.get("params") or {}), "coupling": value,
                        "from": ends[0] if math.isfinite(ends[0]) else None, "to": ends[1] if math.isfinite(ends[1]) else None})
        return out


class _Heard:
    def __init__(self, rng, watch):
        self._rng, self._watch = rng, watch

    def __getattr__(self, name):
        return getattr(self._rng, name)

    def random(self):
        value = self._rng.random()
        self._watch.drawn(value)
        return value


class Watch:
    def __init__(self):
        self.seen: dict[tuple, list[float]] = {}
        self.toggles, self.undoing, self.waiting, self.tested = [], 0, None, None

    def _bound(self, key: tuple, taken: bool, at: float) -> None:
        held = self.seen.setdefault(key, [-math.inf, math.inf])
        if taken:
            held[1] = min(held[1], at)
        else:
            held[0] = max(held[0], at)

    def _settle(self) -> None:
        for key, rise in self.toggles:
            self._bound(key, rise <= 0.0, 0.0)
        self.toggles = []

    def drawn(self, value: float) -> None:
        self.tested = None
        if self.waiting is None:
            return
        key, rise, ratio, swap = self.waiting
        self.waiting = None
        at = ratio - math.log(value + 1e-300)
        self._bound(key, rise < at, at)
        self.undoing = 4 if swap and not rise < at else 0

    def _ratio(self, ctx, state, edge: tuple, adding: bool) -> float:
        if self.tested == edge:
            return 0.0
        count, most = len(state.edges), ctx.max_edges
        if adding:
            return math.log(ctx.p_del * (most - count)) - math.log(ctx.p_add * (count + 1))
        return math.log(ctx.p_add * count) - math.log(ctx.p_del * (most - count + 1))

    def __call__(self, ctx, rng, state, energy, points, **given):
        if getattr(ctx, "local_walk", False) or ctx.proposal_locality or getattr(ctx, "cooling_moves", None):
            raise ValueError("a run's range is worked out for the fleet's own moves alone")
        inner, change, tests = ctx.apply_edge, E.swap_change, state.tests_edge
        zero, beta = bool(ctx.zero_temperature), float(ctx.beta)

        def apply_edge(at_state, u, v, adding, at_energy):
            deltas, rise = inner(at_state, u, v, adding, at_energy)
            if self.undoing:
                self.undoing -= 1
                return deltas, rise
            own = 0 if adding else 1
            du, dv = sorted((len(at_state.adj[u]) - own, len(at_state.adj[v]) - own))
            key = (1 if adding else -1, du, dv, *(int(deltas[name]) for name in COUNTS))
            if zero:
                self.toggles.append((key, rise))
            else:
                self.waiting = (key, beta * rise, self._ratio(ctx, at_state, (u, v), adding), False)
            return deltas, rise

        def swap_change(terms, moved):
            rise = change(terms, moved)
            key = (0, 0, 0, *(int(sum(one[name] for one in moved)) for name in COUNTS))
            if zero:
                del self.toggles[-4:]
                self._settle()
                self._bound(key, rise <= 0.0, 0.0)
                self.undoing = 0 if rise <= 0.0 else 4
            else:
                self.waiting = (key, beta * rise, 0.0, True)
            return rise

        def tests_edge(u, v):
            self.tested = (u, v)
            return tests(u, v)

        state.tests_edge = tests_edge
        E.swap_change = swap_change
        try:
            return E.run_chain(E.ChainContext(**dict(vars(ctx), apply_edge=apply_edge)), _Heard(rng, self), state, energy,
                               points, **given)
        finally:
            E.swap_change = change
            del state.tests_edge
            self._settle()

    def range(self, law: dict) -> Range:
        held = np.array(list(self.seen), dtype=np.int64).reshape(-1, 3 + len(COUNTS))
        sign, one, two = held[:, 0], held[:, 1], held[:, 2]
        toggled = np.abs(sign)

        def of_degree(rise):
            return sign * (rise(one) + rise(two))

        columns = [sign, of_degree(lambda d: 2 * d + 1), of_degree(lambda d: (d + 1) ** 3 - d ** 3),
                   of_degree(lambda d: (d + 1) ** 4 - d ** 4), *held[:, 3:].T,
                   *(toggled * of_degree(lambda d, k=k: np.abs(d + 1 - k) - np.abs(d - k)) for k in ANCHORS)]
        bounds = np.array(list(self.seen.values()), dtype=float).reshape(-1, 2)
        return Range(np.stack(columns, axis=1).astype(float), bounds[:, 0], bounds[:, 1], moves_of(law), counts_of(law))


def watched(law: dict, n: int, seed: int, **given) -> tuple[dict, Range]:
    from graph_scale_dynamics.services.worker import law_at_size
    watch = Watch()
    envelope = law_at_size.simulation(law, int(n), int(seed), chain_runner=watch, **given)
    return envelope, watch.range(law)


__all__ = ["AXES", "CONTRACT", "OTHER", "Range", "SAME", "UNCOUNTED", "UNSURE", "Watch", "counts_of", "couplings", "moves_of", "watched"]
