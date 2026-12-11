from __future__ import annotations

import pytest

from graph_scale_dynamics.db import pool as db_pool
from graph_scale_dynamics.db.connection import (
    STATEMENT_TIMEOUT_MS, DatabaseOperationalError, PostgresConnection, connect_database,
)

pytestmark = [pytest.mark.integration, pytest.mark.postgres]


@pytest.fixture
def owner(isolated_postgres_schema):
    found = db_pool.DashboardPool(isolated_postgres_schema.reference, size=1, waiting=0, wait_seconds=0.5)
    yield found
    found.close()


def _one(conn, sql: str):
    return next(iter(conn.execute(sql).fetchone().values()))


def test_a_viewer_s_connection_is_lent_from_the_pool_and_given_back(owner, isolated_postgres_schema):
    with db_pool.borrowing(owner):
        first = connect_database(isolated_postgres_schema.reference)
        assert isinstance(first, db_pool.PooledConnection)
        pid = _one(first, "SELECT pg_backend_pid()")
        assert _one(first, "SHOW application_name") == db_pool.APPLICATION
        assert _one(first, "SELECT current_schema()") == isolated_postgres_schema.schema
        first.close()
        first.close()
        again = connect_database(isolated_postgres_schema.reference)
        assert _one(again, "SELECT pg_backend_pid()") == pid, "the connection was opened again, not lent again"
        again.close()
    plain = connect_database(isolated_postgres_schema.reference)
    try:
        assert type(plain) is PostgresConnection and _one(plain, "SHOW application_name") != db_pool.APPLICATION
    finally:
        plain.close()
    said = owner.snapshot()
    assert said["lent"] == 2 and said["connections"] == 1 and said["refused"] == 0, said


def test_each_loan_takes_the_time_its_asker_has_left(owner, isolated_postgres_schema):
    with db_pool.borrowing(owner):
        conn = connect_database(isolated_postgres_schema.reference)
        assert _one(conn, "SHOW statement_timeout") == "10s"
        conn.close()
        token = STATEMENT_TIMEOUT_MS.set(1500)
        try:
            conn = connect_database(isolated_postgres_schema.reference)
            assert _one(conn, "SHOW statement_timeout") == "1500ms"
            with pytest.raises(DatabaseOperationalError):
                conn.execute("SELECT pg_sleep(3)")
            conn.close()
        finally:
            STATEMENT_TIMEOUT_MS.reset(token)
        conn = connect_database(isolated_postgres_schema.reference)
        assert _one(conn, "SELECT 1") == 1, "a connection whose statement was cancelled is lent again whole"
        conn.close()


def test_what_a_loan_left_on_the_session_is_cleared_before_the_next(owner, isolated_postgres_schema):
    with db_pool.borrowing(owner):
        conn = connect_database(isolated_postgres_schema.reference)
        conn.execute("LISTEN gsd_work")
        conn.execute("SELECT pg_advisory_lock(4242)")
        conn.close()
        conn = connect_database(isolated_postgres_schema.reference)
        assert _one(conn, "SELECT count(*) FROM pg_listening_channels()") == 0
        assert _one(conn, "SELECT count(*) FROM pg_locks WHERE locktype = 'advisory' AND pid = pg_backend_pid()") == 0
        conn.close()


def test_a_full_pool_refuses_at_once_and_says_to_ask_again(owner, isolated_postgres_schema):
    with db_pool.borrowing(owner):
        held = connect_database(isolated_postgres_schema.reference)
        try:
            with pytest.raises(DatabaseOperationalError) as refused:
                connect_database(isolated_postgres_schema.reference)
            assert refused.value.transient and str(refused.value) == db_pool.FULL
        finally:
            held.close()
        connect_database(isolated_postgres_schema.reference).close()
    assert owner.snapshot()["refused"] == 1


def test_a_connection_the_server_ended_is_replaced(owner, isolated_postgres_schema):
    with db_pool.borrowing(owner):
        conn = connect_database(isolated_postgres_schema.reference)
        pid = _one(conn, "SELECT pg_backend_pid()")
        with db_pool.apart():
            killer = connect_database(isolated_postgres_schema.reference)
            try:
                killer.execute("SELECT pg_terminate_backend(?)", (pid,))
            finally:
                killer.close()
        assert _one(conn, "SELECT 1") == 1
        assert _one(conn, "SELECT pg_backend_pid()") != pid
        conn.close()
        after = connect_database(isolated_postgres_schema.reference)
        assert _one(after, "SELECT 1") == 1
        after.close()
