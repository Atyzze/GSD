from __future__ import annotations

import threading
import time
from contextlib import contextmanager

from graph_scale_dynamics.db import pool as db_pool
from graph_scale_dynamics.db.connection import STATEMENT_TIMEOUT_MS
from graph_scale_dynamics.observability import dashboard_timing
from graph_scale_dynamics.services.api.answer_cache import ANSWERS, Waited

SLOT_WAIT_SECONDS = 2.0
CONTROL_WAIT_SECONDS = 10.0
FIRST_WAIT_SECONDS = 5.0
REBUILD_SLOT_WAIT_SECONDS = 16.0
VIEWER_STATEMENT_SECONDS = 30.0
DEADLINE_HEADER = "X-GSD-Deadline-At"
DEADLINE_MARGIN_SECONDS = 0.25
HOLDERS_SHOWN = 8
BUSY = {"error": "dashboard database capacity busy", "retryable": True}
CONTROL_BUSY = {"error": "the control lane is busy with another action; try again", "retryable": True}
LATE = {"error": "not started: the page that asked had stopped waiting", "retryable": True}

LIMITED_ROUTES = (
    ("api", "performance"), ("api", "stranded"), ("api", "schema"), ("api", "calibration"),
    ("api", "supervisor-log"), ("api", "runtime-imports"),
)


class Busy(RuntimeError):
    pass


class Late(RuntimeError):
    pass


class Slots:
    def __init__(self, count: int, name: str, *, clock=time.monotonic):
        self.name, self.limit, self._clock = str(name), max(1, int(count)), clock
        self._free = threading.BoundedSemaphore(self.limit)
        self._lock = threading.Lock()
        self._held: dict[int, list[tuple[str, float]]] = {}
        self.waiting = self.taken = self.refused = 0

    def acquire(self, blocking: bool = True, timeout: float | None = None, route: str | None = None) -> bool:
        with self._lock:
            self.waiting += 1
        try:
            got = self._free.acquire(blocking, timeout) if blocking else self._free.acquire(False)
        finally:
            with self._lock:
                self.waiting -= 1
        with self._lock:
            if got:
                self.taken += 1
                self._held.setdefault(threading.get_ident(), []).append(
                    (route or threading.current_thread().name, self._clock()))
            else:
                self.refused += 1
        return got

    def release(self) -> None:
        with self._lock:
            ident = threading.get_ident()
            if ident not in self._held and self._held:
                ident = min(self._held, key=lambda key: self._held[key][0][1])
            rows = self._held.get(ident)
            if rows:
                rows.pop()
                if not rows:
                    del self._held[ident]
        self._free.release()

    @property
    def in_use(self) -> int:
        with self._lock:
            return sum(len(rows) for rows in self._held.values())

    def snapshot(self) -> dict:
        now = self._clock()
        with self._lock:
            holders = sorted(((route, now - since) for rows in self._held.values() for route, since in rows),
                             key=lambda held: -held[1])
            return {"name": self.name, "limit": self.limit, "in_use": len(holders), "waiting": self.waiting,
                    "taken": self.taken, "refused": self.refused,
                    "oldest_seconds": round(holders[0][1], 3) if holders else None,
                    "holders": [{"route": route, "held_seconds": round(age, 3)} for route, age in holders[:HOLDERS_SHOWN]]}


def limited(parts: list[str]) -> bool:
    return any(tuple(parts[:len(route)]) == route for route in LIMITED_ROUTES)


def deadline_of(handler) -> float | None:
    headers = getattr(handler, "headers", None)
    raw = headers.get(DEADLINE_HEADER) if headers is not None else None
    try:
        return float(raw) if raw else None
    except (TypeError, ValueError):
        return None


def remaining(handler, *, clock=time.time) -> float | None:
    at = deadline_of(handler)
    return None if at is None else at - clock()


def late(handler) -> bool:
    left = remaining(handler)
    return left is not None and left <= 0


def first_wait(handler) -> float:
    left = remaining(handler)
    return FIRST_WAIT_SECONDS if left is None else max(0.0, min(FIRST_WAIT_SECONDS, left - DEADLINE_MARGIN_SECONDS))


def slot_wait(handler) -> float:
    left = remaining(handler)
    return SLOT_WAIT_SECONDS if left is None else max(0.0, min(SLOT_WAIT_SECONDS, left / 2.0))


def statement_ms(handler) -> int:
    left = remaining(handler)
    seconds = VIEWER_STATEMENT_SECONDS if left is None else min(VIEWER_STATEMENT_SECONDS,
                                                                left - DEADLINE_MARGIN_SECONDS)
    return max(1000, int(seconds * 1000))


@contextmanager
def viewer(handler):
    token = STATEMENT_TIMEOUT_MS.set(statement_ms(handler))
    found = getattr(handler, "dashboard_capacity", None)
    try:
        with db_pool.borrowing(getattr(found, "pool", None)):
            yield
    finally:
        STATEMENT_TIMEOUT_MS.reset(token)


@contextmanager
def held(handler, slots, route: str):
    if late(handler):
        raise Late(route)
    if not slots.acquire(timeout=slot_wait(handler), route=route):
        raise Busy(route)
    try:
        if late(handler):
            raise Late(route)
        yield
    finally:
        slots.release()


@contextmanager
def answering_later(handler):
    handler._holding = []
    try:
        yield
    finally:
        held_answers, handler._holding = handler._holding, None
        for args in held_answers or ():
            handler._send_bytes(*args)


def kept(handler, *answer) -> bool:
    if getattr(handler, "_holding", None) is None:
        return False
    handler._holding.append(answer)
    return True


def controlling(handler, slots) -> bool:
    if slots.acquire(timeout=CONTROL_WAIT_SECONDS, route=handler._route_path()):
        return True
    handler._json(dict(CONTROL_BUSY), 503)
    return False


def refuse(handler, why: BaseException):
    return handler._json(dict(LATE if isinstance(why, Late) else BUSY), 503)


def within(handler, slots, answer, route: str, clock=None):
    clock = clock or dashboard_timing.RequestClock(route)
    with answering_later(handler):
        try:
            with held(handler, slots, route):
                clock.mark("slot_wait")
                answer()
        except (Busy, Late) as why:
            clock.mark("slot_wait")
            clock.finish("capacity_busy" if isinstance(why, Busy) else "late")
            return refuse(handler, why)
    clock.finish()
    return None


def cached(handler, key: tuple, compute):
    found = getattr(handler, "dashboard_capacity", None)
    slots = None if found is None else found.dashboard
    route = "/".join(str(part) for part in ("api", key[0], *key[2:]))
    left = remaining(handler)
    try:
        return ANSWERS.answer(key, compute, hold=(lambda: held(handler, slots, route)) if slots is not None else None,
                              wait=VIEWER_STATEMENT_SECONDS if left is None else max(0.0, left),
                              behind=(lambda: rebuilding(slots, found.pool, route)) if slots is not None else None)
    except Waited as exc:
        raise Busy(route) from exc


@contextmanager
def rebuilding(slots, pool, route: str):
    if not slots.acquire(timeout=REBUILD_SLOT_WAIT_SECONDS, route=f"{route} rebuild"):
        raise Busy(route)
    try:
        with db_pool.borrowing(pool):
            yield
    finally:
        slots.release()


def serve(handler, slots, get):
    route = handler._route_path()
    with viewer(handler):
        if not limited([part for part in route.split("/") if part]):
            return get()
        return within(handler, slots, get, route)
