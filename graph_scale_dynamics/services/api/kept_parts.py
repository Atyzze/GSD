from __future__ import annotations

import copy
import threading
import time
from contextlib import contextmanager
from contextvars import ContextVar

from graph_scale_dynamics.services.api import dashboard_limit, freshness

KEPT_FROM_SECONDS = 0.05
OLDEST_SECONDS = 2.0 * freshness.MOST_REST_SECONDS
_IN_FORCE: ContextVar[Reading | None] = ContextVar("gsd_kept_parts", default=None)


class Reading:
    def __init__(self, keeper: KeptParts):
        self.keeper, self.once_seconds = keeper, 0.0

    def part(self, repo, key: tuple, compute):
        value, took = self.keeper.part(repo, key, compute)
        self.once_seconds += took if took >= KEPT_FROM_SECONDS else 0.0
        return value


class KeptParts:
    def __init__(self, open_repo, *, slots, pool=None, clock=time.monotonic, note=lambda _where, _exc: None):
        self.open_repo, self.slots, self.pool, self.clock, self.note = open_repo, slots, pool, clock, note
        self._kept: dict[tuple, tuple[float, float, object]] = {}
        self._due: dict[tuple, object] = {}
        self._behind: threading.Thread | None = None
        self._lock = threading.Lock()
        self.read = self.served = 0

    @contextmanager
    def in_force(self):
        reading = Reading(self)
        token = _IN_FORCE.set(reading)
        try:
            yield reading
        finally:
            _IN_FORCE.reset(token)

    def snapshot(self) -> dict:
        now = self.clock()
        with self._lock:
            return {"read": self.read, "served": self.served, "parts": [
                {"part": "/".join(map(str, key)), "took_seconds": round(took, 3), "age_seconds": round(now - at, 1)}
                for key, (at, took, _value) in sorted(self._kept.items(), key=lambda kept: -kept[1][1])[:8]
                if took >= KEPT_FROM_SECONDS]}

    def _read(self, key: tuple, compute, repo) -> tuple[object, float]:
        began = self.clock()
        value = compute(repo)
        at = self.clock()
        with self._lock:
            self._kept[key] = (at, at - began, value)
            self.read += 1
        return value, at - began

    def _overdue(self, key: tuple) -> float:
        at, took, _value = self._kept[key]
        return (self.clock() - at) / (freshness.REST_SHARE * took)

    def _again(self) -> None:
        while True:
            with self._lock:
                due = [key for key in self._due if key in self._kept]
                if not due:
                    self._due, self._behind = {}, None
                    return
                key = max(due, key=self._overdue)
                compute = self._due.pop(key)
            try:
                with dashboard_limit.rebuilding(self.slots, self.pool, "/".join(map(str, key))), self.open_repo() as repo:
                    self._read(key, compute, repo)
            except Exception as exc:  # noqa: BLE001
                self.note(f"kept part {key[0]}", exc)
                with self._lock:
                    self._kept.pop(key, None)

    def part(self, repo, key: tuple, compute) -> tuple[object, float]:
        now = self.clock()
        with self._lock:
            at, took, value = self._kept.get(key) or (None, 0.0, None)
            now_or_never = at is None or took < KEPT_FROM_SECONDS or now - at > OLDEST_SECONDS
            if not now_or_never and self._overdue(key) >= 1.0:
                self._due[key] = compute
                if self._behind is None:
                    self._behind = threading.Thread(target=self._again, name="gsd-kept-parts", daemon=True)
                    self._behind.start()
            self.served += 0 if now_or_never else 1
        read, spent = self._read(key, compute, repo) if now_or_never else (value, 0.0)
        return copy.deepcopy(read), spent


def part(repo, key: tuple, compute):
    reading = _IN_FORCE.get()
    return compute(repo) if reading is None else reading.part(repo, key, compute)


__all__ = ["KEPT_FROM_SECONDS", "OLDEST_SECONDS", "KeptParts", "Reading", "part"]
