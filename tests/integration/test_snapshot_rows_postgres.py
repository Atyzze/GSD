from __future__ import annotations


import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")


def test_a_streamed_query_that_fails_fails_as_the_repository_reports_it(isolated_postgres_schema):
    from graph_scale_dynamics.db.connection import DatabaseOperationalError
    from graph_scale_dynamics.db.repo import Repo, init_db
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        with pytest.raises(DatabaseOperationalError):
            list(repo.conn.stream("SELECT no_such_column FROM measurements WHERE campaign_id=?", ("x",)))
        assert [row["one"] for row in repo.conn.stream("SELECT 1 AS one WHERE ?=?", (2, 2))] == [1]
