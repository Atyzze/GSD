from __future__ import annotations

import time
from collections.abc import Callable

from graph_scale_dynamics.db.connection import DatabaseOperationalError

RETRY = object()


def unless_the_database_is_away(call: Callable[[], object], default=None):
    try:
        return call()
    except DatabaseOperationalError as exc:
        if not exc.transient:
            raise
        return default


class LeaseOutage:
    def __init__(self, *, lease_seconds: float, clock=None):
        self.clock = clock or time.monotonic
        self.lease_seconds = lease_seconds
        self.until = self.clock() + lease_seconds
        self.away_since: float | None = None

    def renew_with(self, renew, log, now, identity: dict, *, before_expiry=None, margin=0.0):
        try:
            held = bool(renew())
        except DatabaseOperationalError as exc:
            if not exc.transient:
                raise
            if self.away_since is None:
                self.away_since = now
                log.write("database_away", **identity, error=str(exc)[:200])
            if before_expiry is not None and now >= self.until - margin:
                before_expiry(exc)
            return None
        if self.away_since is not None:
            log.write("database_back", **identity, away_seconds=round(now - self.away_since, 1))
            self.away_since = None
        self.until = now + self.lease_seconds
        return held


def retry_fenced_write(write, *, reconcile=None, on_retry=None, on_reconciled=None, on_written=None,
                       on_timeout=None, delay, limit: float, clock=None, sleep=None):
    clock, sleep = clock or time.monotonic, sleep or time.sleep
    started = clock()
    unknown = False
    index = 0
    while True:
        waited = clock() - started
        try:
            if unknown and reconcile is not None:
                result = reconcile()
                if result is not RETRY:
                    if on_reconciled is not None:
                        on_reconciled(result, waited)
                    return result, waited
                unknown = False
            result = write(waited)
            if on_written is not None:
                on_written(clock() - started, index)
            return result, waited
        except DatabaseOperationalError as exc:
            if not exc.transient:
                raise
            unknown = unknown or bool(getattr(exc, "outcome_unknown", False))
            waited = clock() - started
            if waited >= limit:
                if on_timeout is not None:
                    on_timeout(exc, unknown)
                raise
            if on_retry is not None:
                answer = on_retry(exc, unknown, waited, index)
                if answer is not RETRY:
                    return answer, waited
            sleep(delay(index))
            index += 1
