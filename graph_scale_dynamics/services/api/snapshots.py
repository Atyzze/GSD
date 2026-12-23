from __future__ import annotations

import threading
import time

from graph_scale_dynamics.db import pool as db_pool
from graph_scale_dynamics.observability import incidents
from graph_scale_dynamics.operations.subprocesses import yield_this_thread
from graph_scale_dynamics.services.api import freshness

SLOTS_BUSY = "dashboard database capacity busy"
TURN_WAIT_SECONDS = 60.0


class Shelf:
    def __init__(self, name: str, build, *, slots, pool=None, turns=None, incident: str | None = None, describe=str,
                 slot_wait: float = freshness.REFRESH_SLOT_WAIT_SECONDS, turn_wait: float = TURN_WAIT_SECONDS,
                 clock=time.monotonic, steady: bool = False, on_built=None):
        self.name, self.build, self.slots, self.pool, self.turns = str(name), build, slots, pool, turns
        self.steady = bool(steady)
        self._armed: dict = {}
        self.turn_wait = float(turn_wait)
        self.waiting_turn = self.turns_given_up = 0
        self.incident, self.describe = incident or f"{name} refresh", describe
        self.slot_wait, self.clock = float(slot_wait), clock
        self.built, self.on_built = 0, on_built
        self._kept: dict = {}
        self._built_at: dict = {}
        self._took: dict = {}
        self._refreshing: set = set()
        self._errors: dict = {}
        self._first: dict = {}
        self._lock = threading.Lock()

    def read(self, key) -> tuple[dict | None, float | None, bool, str | None]:
        now = self.clock()
        with self._lock:
            kept, built = self._kept.get(key), self._built_at.get(key)
            refreshing, error = key in self._refreshing, self._errors.get(key)
        age = None if not built else max(0.0, now - built)
        return kept, age, refreshing, error

    def put(self, key, payload: dict) -> None:
        with self._lock:
            self._kept[key], self._built_at[key] = payload, self.clock()

    def took(self, key) -> float | None:
        with self._lock:
            return self._took.get(key)

    def schedule(self, key) -> bool:
        with self._lock:
            if key in self._refreshing:
                return False
            self._refreshing.add(key)
            self._first.setdefault(key, threading.Event())
        threading.Thread(target=self._refresh, args=(key,), name=f"gsd-{self.name}-{key}", daemon=True).start()
        return True

    def ask(self, key, max_age: float, *, wait: float = 0.0) -> tuple[dict | None, float | None, bool, str | None]:
        kept, age, refreshing, error = self.read(key)
        if (kept is None or age is None or age >= max_age) and not refreshing:
            self.schedule(key)
        elif self.steady and not refreshing and age is not None:
            self._arm(key, max_age - age)
        if kept is None and wait > 0:
            with self._lock:
                first = self._first.setdefault(key, threading.Event())
            first.wait(wait)
        return self.read(key)

    def _arm(self, key, seconds: float) -> None:
        with self._lock:
            if key in self._armed:
                return
            timer = threading.Timer(max(0.0, seconds), self._due, args=(key,))
            timer.name, timer.daemon = f"gsd-{self.name}-{key}-due", True
            self._armed[key] = timer
        timer.start()

    def _due(self, key) -> None:
        with self._lock:
            self._armed.pop(key, None)
        self.schedule(key)

    def mark_stale(self, matches=None) -> None:
        with self._lock:
            for key in list(self._built_at):
                if matches is None or matches(key):
                    self._built_at[key] = 0.0

    def refreshing(self) -> list:
        with self._lock:
            return sorted(self._refreshing, key=str)

    def snapshot(self) -> dict:
        with self._lock:
            return {"kept": len(self._kept), "refreshing": sorted(str(key) for key in self._refreshing),
                    "turns": None if self.turns is None else self.turns.limit, "waiting_turn": self.waiting_turn,
                    "failing": sorted(str(key) for key in self._errors), "built": self.built,
                    "slowest_ms": round(1000.0 * max(self._took.values(), default=0.0), 1)}

    def _done(self, key) -> None:
        with self._lock:
            self._refreshing.discard(key)
            first = self._first.get(key)
        if first is not None:
            first.set()

    def _refresh(self, key) -> None:
        yield_this_thread()
        if self.turns is None:
            return self._rebuild(key)
        with self._lock:
            self.waiting_turn += 1
        try:
            turn = self.turns.acquire(timeout=self.turn_wait, route=f"{self.name} rebuild")
        finally:
            with self._lock:
                self.waiting_turn -= 1
        if not turn:
            with self._lock:
                self.turns_given_up += 1
            return self._done(key)
        try:
            self._rebuild(key)
        finally:
            self.turns.release()

    def _rebuild(self, key) -> None:
        if not self.slots.acquire(timeout=self.slot_wait, route=f"{self.name} rebuild"):
            with self._lock:
                self._errors[key] = SLOTS_BUSY
            return self._done(key)
        started = time.monotonic()
        try:
            with db_pool.borrowing(self.pool):
                payload = self.build(key)
            took = time.monotonic() - started
            with self._lock:
                self._kept[key] = payload
                self._built_at[key] = self.clock()
                self._took[key] = took
                self._errors.pop(key, None)
                self.built += 1
            incidents.clear("api", self.incident)
            if self.on_built is not None:
                self.on_built(key)
        except Exception as exc:
            fault = incidents.record("api", self.incident, exc, detail=self.describe(key))
            with self._lock:
                self._errors[key] = f"{fault['error']}" + (f" at {fault['origin']}" if fault.get("origin") else "")
        finally:
            self.slots.release()
            self._done(key)
