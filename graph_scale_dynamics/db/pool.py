from __future__ import annotations

import os
import threading
from contextlib import contextmanager
from contextvars import ContextVar

from graph_scale_dynamics.db.connection import (
    STATEMENT_TIMEOUT_MS, DatabaseOperationalError, PostgresConnection, resolve_target,
)

APPLICATION = "gsd-dashboard"
SIZE = 12
WAITING = 32
WAIT_SECONDS = 2.0
STATEMENT_MS = 10_000
LOCK_MS = 1_000
IDLE_TX_MS = 30_000
LIFETIME_SECONDS = 1800.0
IDLE_SECONDS = 300.0
FULL = "the dashboard's database connections are all in use; ask again"
POOLED: ContextVar["DashboardPool | None"] = ContextVar("gsd_dashboard_pool", default=None)


def _setting(name: str, default, kind=float):
    try:
        return kind(os.environ.get(name, default))
    except (TypeError, ValueError):
        return kind(default)


class DashboardPool:
    def __init__(self, target, *, size: int | None = None, waiting: int | None = None,
                 wait_seconds: float | None = None, statement_ms: int | None = None):
        self.target = str(target)
        self.size = max(1, int(size if size is not None else _setting("GSD_DASHBOARD_POOL_SIZE", SIZE, int)))
        self.waiting = max(0, int(waiting if waiting is not None else WAITING))
        self.wait_seconds = float(wait_seconds if wait_seconds is not None else WAIT_SECONDS)
        self.statement_ms = int(statement_ms if statement_ms is not None else STATEMENT_MS)
        self.refused = 0
        self.lent = 0
        self._pool = None
        self._dsn = None
        self._lock = threading.Lock()

    @property
    def dsn(self) -> str:
        if self._dsn is None:
            self._dsn = resolve_target(self.target)
        return self._dsn

    def _configure(self, raw) -> None:
        raw.execute("SELECT set_config('lock_timeout', %s, false)", (f"{LOCK_MS}ms",))
        raw.execute("SELECT set_config('statement_timeout', %s, false)", (f"{self.statement_ms}ms",))
        raw.execute("SELECT set_config('idle_in_transaction_session_timeout', %s, false)", (f"{IDLE_TX_MS}ms",))

    @staticmethod
    def _reset(raw) -> None:
        raw.execute("UNLISTEN *")
        raw.execute("SELECT pg_advisory_unlock_all()")
        list(raw.notifies(timeout=0.0))

    def pool(self):
        with self._lock:
            if self._pool is None:
                from psycopg.rows import dict_row
                from psycopg_pool import ConnectionPool
                self._pool = ConnectionPool(
                    self.dsn, min_size=1, max_size=self.size, open=True, name=APPLICATION,
                    kwargs={"autocommit": True, "row_factory": dict_row, "application_name": APPLICATION,
                            "connect_timeout": int(os.environ.get("GSD_DATABASE_CONNECT_TIMEOUT", "10"))},
                    configure=self._configure, reset=self._reset, check=ConnectionPool.check_connection,
                    max_waiting=self.waiting, timeout=self.wait_seconds,
                    max_lifetime=LIFETIME_SECONDS, max_idle=IDLE_SECONDS)
            return self._pool

    def borrow(self):
        from psycopg_pool import PoolTimeout, TooManyRequests
        try:
            raw = self.pool().getconn(timeout=self.wait_seconds)
        except (PoolTimeout, TooManyRequests) as exc:
            with self._lock:
                self.refused += 1
            raise DatabaseOperationalError(FULL, transient=True) from exc
        statement = max(1000, int(STATEMENT_TIMEOUT_MS.get() or self.statement_ms))
        try:
            raw.execute("SELECT set_config('statement_timeout', %s, false)", (f"{statement}ms",))
        except Exception:
            self.give_back(raw)
            raise
        with self._lock:
            self.lent += 1
        return raw

    def give_back(self, raw) -> None:
        if self._pool is not None:
            self._pool.putconn(raw)

    def close(self) -> None:
        with self._lock:
            pool, self._pool = self._pool, None
        if pool is not None:
            pool.close()

    def snapshot(self) -> dict:
        with self._lock:
            pool = self._pool
            said = {"limit": self.size, "waiting_limit": self.waiting, "wait_seconds": self.wait_seconds,
                    "statement_ms": self.statement_ms, "lent": self.lent, "refused": self.refused,
                    "open": pool is not None}
        if pool is not None:
            stats = pool.get_stats()
            said.update({"connections": stats.get("pool_size", 0), "idle": stats.get("pool_available", 0),
                         "waiting": stats.get("requests_waiting", 0),
                         "wait_ms": stats.get("requests_wait_ms", 0),
                         "lost": stats.get("connections_lost", 0), "bad_returns": stats.get("returns_bad", 0)})
        return said


class PooledConnection(PostgresConnection):
    def __init__(self, owner: DashboardPool):
        self._owner = owner
        self._returned = False
        super().__init__(owner.dsn)

    def _open(self):
        return self._owner.borrow()

    def _reconnect(self) -> bool:
        old = self.raw
        try:
            old.close()
        except Exception:
            pass
        self._owner.give_back(old)
        try:
            self.raw = self._open()
        except DatabaseOperationalError:
            self._returned = True
            return False
        self.reconnects += 1
        return True

    def close(self) -> None:
        if self._returned:
            return
        self._returned = True
        self._owner.give_back(self.raw)


def pooled_for(target) -> PostgresConnection | None:
    owner = POOLED.get()
    if owner is None or owner.dsn != target:
        return None
    return PooledConnection(owner)


@contextmanager
def borrowing(owner: DashboardPool | None):
    token = POOLED.set(owner)
    try:
        yield owner
    finally:
        POOLED.reset(token)


@contextmanager
def apart():
    token = POOLED.set(None)
    try:
        yield
    finally:
        POOLED.reset(token)
