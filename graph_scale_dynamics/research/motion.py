from __future__ import annotations

import gzip
import json
import os
import struct
import time
import zlib
from pathlib import Path

from graph_scale_dynamics.research import film_pace, shape_so_far

CONTRACT = "gsd-motion-1"
MARK = b"GSM1"
KEPT_AT = ".at.gz"
HEAD, FRAME = struct.Struct("<4sII"), struct.Struct("<dfBBHII")
LARGEST = 4096
FIRST, A_DECADE, LARGER_FROM, A_DECADE_LARGER = 0.05, 24, 1025, 12
KEPT_EVERY_SECONDS = 15.0
SAID = (f"a run's graph from its first move on, {A_DECADE} times in every tenfold of sweeps ({A_DECADE_LARGER} from {LARGER_FROM:,} nodes on), each time what links came and went since the time before: the seed run again by the engine from its start, move for move. "
        "Which links there are is the run; where a node is drawn is the page's. At every place where the run was saved the graph made again is held against the saved one, link for link")
NOT_THE_RUN = "the run made again does not stand on the graph that was saved, link for link, so its way there is not shown"


class NotTheRun(ValueError):
    pass


class LookedAway(Exception):
    pass


def moves_at(n: int, at: int) -> int:
    return max(1, round(FIRST * 10 ** (at / (A_DECADE if int(n) < LARGER_FROM else A_DECADE_LARGER)) * int(n)))


def marks(n: int, last: float) -> list[float]:
    step, out, at = 1.0 / (A_DECADE if int(n) < LARGER_FROM else A_DECADE_LARGER), [], 0
    while (mark := FIRST * 10 ** (at * step)) <= last:
        out.append(float(round(mark)) if mark >= film_pace.OPENING_SWEEPS else mark)
        at += 1
    return sorted(set(out))


def pairs_of(edges) -> set[tuple[int, int]]:
    return {(int(a), int(b)) if a < b else (int(b), int(a)) for a, b in edges}


def packed(sweeps: float, energy: float, looks: dict, came: set, went: set) -> bytes:
    name = b"" if looks["looks"] == shape_so_far.OPEN else looks["looks"].encode("utf-8")[:255]
    ends = [end for held in (came, went) for pair in sorted(held) for end in pair]
    return FRAME.pack(sweeps, energy, round(255 * min(1.0, max(0.0, looks["right"]))), len(name), min(65535, looks["pieces"]), len(came), len(went)) + name + struct.pack(f"<{len(ends)}H", *ends)


def split(raw: bytes) -> tuple[int, list[bytes]]:
    if len(raw) < HEAD.size or raw[:4] != MARK:
        return 0, []
    out, at = [], HEAD.size
    while at + FRAME.size <= len(raw):
        _sweeps, _energy, _right, letters, _pieces, came, went = FRAME.unpack_from(raw, at)
        end = at + FRAME.size + letters + 4 * (came + went)
        if end > len(raw):
            break
        out.append(raw[at:end])
        at = end
    return HEAD.unpack_from(raw)[1], out


def sweeps_of(frame: bytes) -> float:
    return FRAME.unpack_from(frame)[0]


def changes_of(frame: bytes) -> tuple[list, list]:
    _sweeps, _energy, _right, letters, _pieces, came, went = FRAME.unpack_from(frame)
    ends = struct.unpack_from(f"<{2 * (came + went)}H", frame, FRAME.size + letters)
    held = list(zip(ends[::2], ends[1::2], strict=True))
    return held[:came], held[came:]


def graph_after(frames: list[bytes]) -> set[tuple[int, int]]:
    held: set[tuple[int, int]] = set()
    for frame in frames:
        came, went = changes_of(frame)
        held.difference_update(went)
        held.update(came)
    return held


class Reel:
    def __init__(self, path: Path, n: int, degree: int | None):
        self.path, self.n, self.degree, self.held, self.count, self.last = Path(path), int(n), degree, set(), 0, -1.0

    @property
    def beside(self) -> Path:
        return self.path.with_suffix(KEPT_AT)

    def begin(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.beside.unlink(missing_ok=True)
        self.path.write_bytes(HEAD.pack(MARK, self.n, 2))
        self.held, self.count, self.last = set(), 0, -1.0

    def add(self, stage: dict) -> None:
        now = pairs_of(stage["edges"])
        frame = packed(float(stage["sweeps"]), float(stage["energy"]) / self.n, shape_so_far.read(self.n, now, self.degree), now - self.held, self.held - now)
        with open(self.path, "ab") as out:
            out.write(frame)
        self.held, self.count, self.last = now, self.count + 1, float(stage["sweeps"])

    def keep(self, chain) -> None:
        part = self.beside.with_name(self.beside.name + ".part")
        with gzip.open(part, "wt", encoding="utf-8", compresslevel=1) as out:
            json.dump({"contract": CONTRACT, "at": chain.at, "bytes": self.path.stat().st_size, "checkpoint": chain.checkpoint}, out)
        os.replace(part, self.beside)

    def taken_up(self, chain) -> bool:
        try:
            with gzip.open(self.beside, "rt", encoding="utf-8") as found:
                kept = json.load(found)
            raw = self.path.read_bytes()[:int(kept["bytes"])]
        except (OSError, ValueError, KeyError, EOFError, zlib.error):
            return False
        n, frames = split(raw)
        if kept.get("contract") != CONTRACT or n != self.n or len(raw) != int(kept["bytes"]) or not frames:
            return False
        os.truncate(self.path, len(raw))
        chain.checkpoint, chain.at = kept["checkpoint"], int(kept["at"])
        self.held, self.count, self.last = graph_after(frames), len(frames), sweeps_of(frames[-1])
        return True


def opening(chain, last: int) -> list[dict]:
    first = min(film_pace.OPENING_SWEEPS, last)
    end, looks = chain.to(first), marks(chain.n, first)
    fine = film_pace.opening(chain.spec, chain.n, chain.seed, chain.given, first)
    if pairs_of(fine[-1]["edges"]) == pairs_of(end["edges"]):
        at = {0, len(fine) - 1, *(max(place for place, stage in enumerate(fine) if stage["sweeps"] <= mark) for mark in looks)}
        return [fine[place] for place in sorted(at)]
    chain.checkpoint, chain.at = None, 0
    return [fine[0], *(chain.to(sweeps) for sweeps in sorted({round(mark) for mark in looks if mark >= 1} | {first}))]


def stands_at(chain, moves: int) -> dict:
    return chain.until(moves) if moves % chain.n else chain._stage(chain.checkpoint, moves // chain.n)


def follow(chain, reel: Reel, goal: dict, *, watched=lambda: True) -> None:
    from graph_scale_dynamics.research import film as F
    last, saved, wanted = int(goal["moves"]) // chain.n, [time.monotonic()], [0]

    def looked() -> None:
        if not watched():
            reel.keep(chain)
            raise LookedAway
        if time.monotonic() - saved[0] >= KEPT_EVERY_SECONDS:
            reel.keep(chain)
            saved[0] = time.monotonic()

    def told(at: int) -> None:
        if at < wanted[0]:
            looked()
    if not reel.taken_up(chain):
        chain.checkpoint, chain.at = None, 0
        reel.begin()
        for stage in opening(chain, last):
            reel.add(stage)
    if last < chain.at:
        return
    for mark in marks(chain.n, last):
        if mark > max(chain.at, reel.last):
            wanted[0] = int(mark)
            reel.add(chain.to(wanted[0], told))
            looked()
    if chain.at < last:
        wanted[0] = last
        chain.to(last, told)
    reel.keep(chain)
    end = stands_at(chain, int(goal["moves"]))
    if F.graph_digest(end["edges"]) != goal["graph"] if goal.get("graph") else F.differs(F.end_of(end["edges"], chain.n), goal["record"]):
        raise NotTheRun(NOT_THE_RUN)
    if goal.get("record") is not None and pairs_of(end["edges"]) != reel.held:
        reel.add(end)


__all__ = ["CONTRACT", "KEPT_AT", "LARGEST", "LookedAway", "NOT_THE_RUN", "NotTheRun", "Reel", "SAID", "changes_of", "follow", "graph_after", "marks", "moves_at", "opening", "packed", "split", "stands_at", "sweeps_of"]
