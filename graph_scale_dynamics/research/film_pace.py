from __future__ import annotations

import math

import numpy as np

CONTRACT = "gsd-film-pace-1"
OPENING_SWEEPS = 64
FINE_SWEEPS = 8
LOOKS_A_SWEEP = 32
LOOKS_A_DOUBLING = 16
FEWEST_MOVES = 1
FIRST_LOOK = 0.5
A_STAGE = 0.02
MOST_STAGES = 260
SECONDS_A_CHANGE = 5.0
MOST_SECONDS = 40.0
FEWEST_FRAMES, MOST_FRAMES = 2, 45
QUIETEST = 2 / 3
SAID = ("a film's time goes by the logarithm of the sweeps, and slower where the graph changes most: the share of nodes that change places in the degree distribution between two looks, above what this run does anyway, "
        f"is given {SECONDS_A_CHANGE:g} seconds for each whole turnover, so the first sweeps are shown move by move; the run itself is the same")


class Cutting:
    def __init__(self, runner, cuts, seen):
        self.runner, self.cuts, self.seen = runner, sorted(int(cut) for cut in cuts), seen

    def __getattr__(self, name):
        return getattr(self.runner, name)

    def __call__(self, ctx, rng, state, energy, points, *, start_move=0, attempted=None, proposed=None, accepted=None, trajectory=None, late_change=None,
                 peak_edge_count=None, late_from_move=None, segment_start=None, accounting=None, **more):
        whole, at, out = int(ctx.total_moves), int(start_move), None
        self.seen(at, state, energy, proposed, accepted)
        try:
            for cut in [*(cut for cut in self.cuts if at < cut < whole), whole]:
                ctx.total_moves = cut
                out = self.runner(ctx, rng, state, energy, 1, start_move=at, attempted=attempted, proposed=proposed, accepted=accepted, peak_edge_count=peak_edge_count, **more)
                state, energy, _points, attempted, proposed, accepted, _late, peak_edge_count, ended = out
                at = cut
                self.seen(at, state, energy, proposed, accepted)
                if ended is not None:
                    break
        finally:
            ctx.total_moves = whole
        return out


def runner_of(seed: int):
    from graph_scale_dynamics.engine import engine
    from graph_scale_dynamics.services.worker import engine_registry as R
    from graph_scale_dynamics.services.worker import engine_rs, random_sources
    name = R.maker_of(R.DEFAULT_ENGINE, seed)
    if R.ENGINES[name].reference or not R.available_engines()[name]["available"]:
        return engine.run_chain, tuple(random_sources.SOURCES), R.REFERENCE
    return engine_rs.ChainsThroughTheBoundary(R.door_of(name)), R.ENGINES[name].draws, name


def looks(n: int, sweeps: int) -> list[int]:
    apart, last = max(FEWEST_MOVES, n // LOOKS_A_SWEEP), int(n) * int(sweeps)
    fine = min(last, FINE_SWEEPS * n)
    out, at = list(range(apart, fine, apart)), float(fine)
    while at < last:
        out.append(round(at))
        at *= 2 ** (1 / LOOKS_A_DOUBLING)
    return sorted({*out, last})


def opening(spec: dict, n: int, seed: int, given: dict, sweeps: int) -> list[dict]:
    from graph_scale_dynamics.engine import engine
    from graph_scale_dynamics.services.worker import random_sources
    out = []

    def seen(at, state, energy, proposed, accepted) -> None:
        out.append({"sweeps": at / n, "edges": np.array(state.edge_list, dtype=np.int64).reshape(-1, 2), "energy": float(energy),
                    **{side: sum(int(v) for v in (held or {}).values()) for side, held in (("proposed", proposed), ("accepted", accepted))}})

    runner, draws, name = runner_of(seed)
    made = Cutting(runner, looks(n, sweeps), seen)
    engine.run_simulation(spec, n, seed, chain_runner=random_sources.runner_for(seed, made, draws, name), target_sweeps=int(sweeps), **given)
    return out


def shares(stage: dict, n: int, most: int) -> np.ndarray:
    degrees = np.bincount(np.asarray(stage["edges"], dtype=np.int64).ravel(), minlength=int(n))
    return np.bincount(np.minimum(degrees, most), minlength=most + 1) / int(n)


def turnovers(stages: list[dict], n: int) -> np.ndarray:
    if len(stages) < 2:
        return np.zeros(0)
    most = max(1, max(int(np.bincount(np.asarray(stage["edges"], dtype=np.int64).ravel(), minlength=int(n)).max()) for stage in stages))
    held = np.array([shares(stage, n, most) for stage in stages])
    return 0.5 * np.abs(np.diff(held, axis=0)).sum(1)


def clock_of(sweeps) -> np.ndarray:
    return np.log(np.asarray(sweeps, dtype=float) + FIRST_LOOK)


def chosen(stages: list[dict], n: int, grid: float) -> list[dict]:
    if len(stages) < 3:
        return stages
    turned, clock = np.concatenate([[0.0], np.cumsum(turnovers(stages, n))]), clock_of([stage["sweeps"] for stage in stages])
    apart = max(A_STAGE, turned[-1] / MOST_STAGES)
    passed = turned / apart + (clock - clock[0]) / grid
    out, last = [0], 0.0
    for at in range(1, len(stages) - 1):
        if passed[at] - last >= 1:
            out.append(at)
            last = passed[at]
    return [stages[at] for at in [*out, len(stages) - 1]]


def paces(stages: list[dict], n: int, *, frames: int, fps: int) -> list[int]:
    if len(stages) < 2:
        return []
    clock, turned = np.diff(clock_of([stage["sweeps"] for stage in stages])), turnovers(stages, n)
    late = turned[int(len(turned) * QUIETEST):]
    usual = float(np.median(late)) if len(late) else 0.0
    more = np.maximum(0.0, turned - 2 * usual) * SECONDS_A_CHANGE
    if more.sum() > MOST_SECONDS:
        more *= MOST_SECONDS / more.sum()
    wanted = frames * clock / max(1e-9, clock.sum()) + fps * more
    ends = np.round(np.cumsum(np.clip(wanted, FEWEST_FRAMES, MOST_FRAMES))).astype(int)
    return [int(step) for step in np.diff(np.concatenate([[0], ends]))]


__all__ = ["CONTRACT", "Cutting", "OPENING_SWEEPS", "SAID", "chosen", "looks", "opening", "paces", "turnovers"]
