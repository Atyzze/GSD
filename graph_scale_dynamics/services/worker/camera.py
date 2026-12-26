from __future__ import annotations

import base64
import binascii
import functools
import os
import zlib

import numpy as np

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import motion as M
from graph_scale_dynamics.research import shape_so_far

CONTRACT = "gsd-camera-1"
KEY = "film"
EXACTLY_TO = 12
SAID = (f"a run to {M.LARGEST:,} nodes is filmed by its own worker while it is computed, {M.A_DECADE} graphs for every tenfold of sweeps ({M.A_DECADE_LARGER} from {M.LARGER_FROM:,} nodes on), each what links came and went. "
        "The engines that make no refused move have the graph in hand at each point they record; an engine that makes every move is asked for its stretch in parts, and the points that only the parts add are left out, so the run and its record are what they are without. "
        "The film stands in the run's saved state, so it is stopped, moved and gone on with together with it. A fault in the camera ends the film and never the run")


def packed(film: bytes) -> str:
    return base64.b64encode(zlib.compress(film, 6)).decode("ascii")


def unpacked(kept: str | None) -> bytes:
    try:
        return zlib.decompress(base64.b64decode(kept or ""))
    except (zlib.error, binascii.Error, ValueError, TypeError):
        return b""


def moves_of(state: dict) -> int:
    checkpoint = state["checkpoint"]
    return int((checkpoint.get("in_segment") or {}).get("next_move") or checkpoint["cumulative_moves"])


def up_to(film: bytes, moves: int) -> bytes:
    n, frames = M.split(film)
    return M.HEAD.pack(M.MARK, n, 2) + b"".join(frame for frame in frames if round(M.sweeps_of(frame) * n) <= int(moves))


def or_the_film_ends(otherwise=lambda: None):
    def guarded(does):
        @functools.wraps(does)
        def tried(self, *given):
            try:
                return does(self, *given)
            except Exception as failed:  # noqa: BLE001
                self.on, self.fault = False, f"{type(failed).__name__}: {failed}"[:200]
                return otherwise()
        return tried
    return guarded


class Camera:
    def __init__(self):
        self.on, self.fault = False, None

    @or_the_film_ends()
    def roll(self, spec: dict, n: int, state: dict | None = None) -> None:
        self.on, self.fault, film = False, None, unpacked((state or {}).get(KEY))
        held, frames = M.split(film)
        self.on = int(n) <= M.LARGEST and (state is None or (held == int(n) and bool(frames)))
        if not self.on:
            return
        self.n, self.degree = int(n), shape_so_far.degree_of(spec)
        self.film = bytearray(M.HEAD.pack(M.MARK, self.n, 2) + b"".join(frames))
        self.links, self.last = M.graph_after(frames), round(M.sweeps_of(frames[-1]) * self.n) if frames else -1
        self.at, self.next = 0, 0
        self._further()

    def cut(self) -> None:
        self.on = False

    def _mark(self, at: int) -> int:
        return 0 if at == 0 else M.moves_at(self.n, at - 1)

    def _further(self) -> None:
        while self.next <= self.last:
            self.at += 1
            self.next = self._mark(self.at)

    def due(self, moves: int) -> bool:
        return self.on and int(moves) >= self.next

    def marks(self, start: int, end: int) -> list[int]:
        out, at = [], self.at
        while self.on and (mark := self._mark(at)) < end:
            if mark > start:
                out.append(mark)
            at += 1
        return sorted(set(out))

    @or_the_film_ends()
    def shot(self, moves: int, edges, energy: float) -> None:
        if not self.due(moves):
            return
        now = M.pairs_of(edges)
        self.film += M.packed(int(moves) / self.n, float(energy) / self.n, shape_so_far.read(self.n, now, self.degree), now - self.links, self.links - now)
        self.links, self.last = now, int(moves)
        self._further()

    @or_the_film_ends()
    def along(self, edges, whens, who, energies, moves: int, after) -> None:
        for mark in self.marks(self.last, int(moves) + 1) if self.on else []:
            made = int(np.searchsorted(whens, mark, side="right"))
            self.shot(mark, after(edges, who[:made]).tolist(), energies[made])

    @or_the_film_ends(dict)
    def kept(self, state: dict) -> dict:
        return {KEY: packed(up_to(bytes(self.film), moves_of(state)))} if self.on else {}

    @or_the_film_ends()
    def whole(self, envelope: dict) -> bytes | None:
        if not self.on:
            return None
        checkpoint = envelope["sampling_checkpoint"]
        [chain], moves = checkpoint["chains"], moves_of({"checkpoint": checkpoint})
        self.film = bytearray(up_to(bytes(self.film), moves))
        self.links = M.graph_after(M.split(bytes(self.film))[1])
        if M.pairs_of(chain["edge_list"]) != self.links:
            self.next, self.last = moves, moves - 1
            self.shot(moves, chain["edge_list"], float(chain["energy"]))
        return bytes(self.film) if self.on else None


CAMERA = Camera()


def parts_of(begin: int, start: int, total: int, points: int, marks: list[int]) -> list[tuple[int, int, int]]:
    every, checked = max(1, (total - begin) // max(1, points)), E.WORK_CHECK_MOVES
    fine = begin + EXACTLY_TO * every
    whole = {mark + -(mark - begin) % every for mark in marks if mark > fine}
    early = [mark for mark in marks if mark <= fine]
    ends = {*early, *(range(begin + (start - begin) // every * every + 1, early[-1], every) if early else ())}
    out, at = [], start
    for end in sorted(end for end in ends | whole if start < end < total):
        counted = (end - begin) // every
        out.append((end, begin, counted) if end > fine else (end, begin + max(0, (at - begin - 1) // checked * checked), 1))
        at = end
    return [*out, (total, begin, points)]


class Filmed:
    def __init__(self, runner, *, to_the_end: bool = False):
        self.runner, self.to_the_end = runner, to_the_end

    def __getattr__(self, name):
        return getattr(self.__dict__["runner"], name)

    @property
    def to_its_end(self):
        return Filmed(self.runner, to_the_end=True)

    def __call__(self, ctx, rng, state, energy, points, *, start_move=0, segment_start=None, **given):
        start, total = int(start_move), int(ctx.total_moves)
        begin = start if segment_start is None else int(segment_start)
        if not CAMERA.on or start >= total:
            return self.runner(ctx, rng, state, energy, points, start_move=start_move, segment_start=segment_start, **given)
        if start == 0:
            CAMERA.shot(0, state.edge_list, energy)
        late_from = begin + (E.ACCOUNTING_LATE_QUARTERS * (total - begin)) // 4
        parts = parts_of(begin, start, total, points, CAMERA.marks(start, total if self.to_the_end else late_from + 1))
        return self._in_parts(parts, begin, late_from, max(1, (total - begin) // max(1, points)), ctx, rng, state, energy, start, total, **given)

    def _in_parts(self, parts, begin, late_from, every, ctx, rng, state, energy, start, total, *, trajectory=None, stop_file=None, accounting=None, work_room=None, work_weights=None, **held):
        acc, trajectory, at, ended = accounting if accounting is not None else E.new_accounting(), list(trajectory or []), start, None
        before = 0 if work_room is None else E.units_of_an_accounting(acc, work_weights)
        spent = lambda: E.units_of_an_accounting(acc, work_weights) - before  # noqa: E731
        try:
            for end, from_, points in parts:
                room = {} if work_room is None else {"work_room": max(0, int(work_room) - spent()), "work_weights": work_weights}
                already = 0 if work_room is None else spent()
                there, ctx.total_moves = len(trajectory), end
                state, energy, rows, held["attempted"], held["proposed"], held["accepted"], held["late_change"], held["peak_edge_count"], ended = self.runner(
                    ctx, rng, state, energy, points, start_move=at, segment_start=from_, trajectory=trajectory, stop_file=stop_file, accounting=acc, **room, **held)
                capped = ended is not None and ended["reason"] == "mean_degree_cap"
                trajectory = rows if end == total else rows[:there] + [
                    row for place, row in enumerate(rows[there:], there + 1) if (int(row["move"]) - begin) % every == 0 or (capped and place == len(rows))]
                if ended is None and end < total:
                    CAMERA.shot(end, state.edge_list, energy)
                    if work_room is not None and spent() >= int(work_room) and (end - begin) % E.WORK_CHECK_MOVES == 0:
                        ended, already = {"reason": "work_budget", "at_move": end - 1, "units": spent()}, 0
                    elif stop_file is not None and os.path.exists(stop_file):
                        ended = {"reason": "stop_requested", "at_move": end - 1}
                if ended is not None:
                    if end < total:
                        acc["late"] = {"from_move": late_from, **E._accounting_block()}
                    ended = {**ended, **({"trajectory_points": len(trajectory)} if "trajectory_points" in ended else {}), **({"units": int(ended["units"]) + already} if "units" in ended else {})}
                    break
                at = end
        finally:
            ctx.total_moves = total
        if ended is None:
            CAMERA.shot(total, state.edge_list, energy)
        return state, energy, trajectory, held["attempted"], held["proposed"], held["accepted"], held["late_change"], held["peak_edge_count"], ended


def simulate_of(name: str):
    from graph_scale_dynamics.services.worker import engine_registry as R
    from graph_scale_dynamics.services.worker import law_at_size, random_sources
    runner, draws = R.runner_of(name)

    def run_simulation(candidate_spec: dict, n: int, seed: int, **given) -> dict:
        return law_at_size.simulation(candidate_spec, n, seed, chain_runner=random_sources.runner_for(seed, Filmed(runner), draws, name), **given)
    return run_simulation


__all__ = ["CAMERA", "CONTRACT", "Camera", "Filmed", "KEY", "SAID", "moves_of", "packed", "parts_of", "simulate_of", "unpacked", "up_to"]
