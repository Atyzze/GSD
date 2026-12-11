from __future__ import annotations

import threading
import time
from collections import OrderedDict

ANSWER_SECONDS = 30.0
ANSWER_ENTRIES = 64
STALE_SECONDS = 600.0


class Waited(TimeoutError):
    pass


class AnswerCache:
    def __init__(self, *, seconds: float = ANSWER_SECONDS, entries: int = ANSWER_ENTRIES,
                 stale_seconds: float = STALE_SECONDS, clock=time.monotonic):
        self.seconds, self.entries, self.clock = float(seconds), int(entries), clock
        self.stale_seconds = float(stale_seconds)
        self.computed = self.served_stale = self.rebuilds_failed = 0
        self._answers: OrderedDict = OrderedDict()
        self._computing: dict = {}
        self._lock = threading.Lock()

    def _fresh(self, key):
        found = self._answers.get(key)
        if found is None or self.clock() - found[0] >= self.seconds:
            return None
        self._answers.move_to_end(key)
        return found

    def _stale(self, key, behind):
        found = self._answers.get(key)
        if behind is None or found is None or self.clock() - found[0] >= self.stale_seconds:
            return None, None
        self.served_stale += 1
        if key in self._computing:
            return found, None
        gate = threading.Lock()
        gate.acquire()
        self._computing[key] = gate
        return found, gate

    def _keep(self, key, value) -> None:
        with self._lock:
            self.computed += 1
            self._answers[key] = (self.clock(), value)
            self._answers.move_to_end(key)
            while len(self._answers) > self.entries:
                self._answers.popitem(last=False)

    def _rebuild(self, key, compute, gate, behind) -> None:
        try:
            with behind():
                value = compute()
            self._keep(key, value)
        except Exception:
            with self._lock:
                self.rebuilds_failed += 1
        finally:
            with self._lock:
                if self._computing.get(key) is gate:
                    del self._computing[key]
            gate.release()

    def answer(self, key, compute, *, hold=None, wait: float | None = None, behind=None):
        with self._lock:
            found = self._fresh(key)
            if found is not None:
                return found[1]
            stale, rebuilding = self._stale(key, behind)
            if stale is None:
                gate = self._computing.setdefault(key, threading.Lock())
        if stale is not None:
            if rebuilding is not None:
                threading.Thread(target=self._rebuild, args=(key, compute, rebuilding, behind),
                                 name="gsd-answer-rebuild", daemon=True).start()
            return stale[1]
        if not gate.acquire(timeout=-1 if wait is None else max(0.0, float(wait))):
            raise Waited(key)
        try:
            with self._lock:
                found = self._fresh(key)
                if found is not None:
                    return found[1]
            try:
                if hold is None:
                    value = compute()
                else:
                    with hold():
                        value = compute()
                self._keep(key, value)
            finally:
                with self._lock:
                    if self._computing.get(key) is gate:
                        del self._computing[key]
        finally:
            gate.release()
        return value

    def forget(self, kind: str, db_path: str) -> None:
        with self._lock:
            for key in [k for k in self._answers if k[:2] == (kind, db_path)]:
                self._answers[key] = (self.clock() - self.seconds, self._answers[key][1])

    def snapshot(self) -> dict:
        with self._lock:
            return {"entries": len(self._answers), "limit": self.entries, "being_computed": len(self._computing),
                    "computed": self.computed, "seconds": self.seconds, "served_stale": self.served_stale,
                    "rebuilds_failed": self.rebuilds_failed}


ANSWERS = AnswerCache()
