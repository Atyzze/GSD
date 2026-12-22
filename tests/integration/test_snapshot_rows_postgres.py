from __future__ import annotations

import json

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

SPEC = {"terms": [{"op": "edge_count", "params": {}, "coeff": {"c0": 0.1, "scale": "one"}}],
        "dynamics": {"kind": "metropolis", "beta": 1.0}}


def _metrics(i: int) -> dict:
    return {"d_s": {"d_s": round(1 + i / 1000, 3), "window": [i % 7, i % 11]}, "mean_degree": i % 9,
            "probe_seconds": {"d_s": 0.25}, "reading": f"law {i}"}


def test_a_streamed_query_that_fails_fails_as_the_repository_reports_it(isolated_postgres_schema):
    from graph_scale_dynamics.db.connection import DatabaseOperationalError
    from graph_scale_dynamics.db.repo import Repo, init_db
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        with pytest.raises(DatabaseOperationalError):
            list(repo.conn.stream("SELECT no_such_column FROM measurements WHERE campaign_id=?", ("x",)))
        assert [row["one"] for row in repo.conn.stream("SELECT 1 AS one WHERE ?=?", (2, 2))] == [1]


def _settled(repo, campaign_id: str, law: str, now: str) -> None:
    for i, (rule, at_n, next_n, facts) in enumerate((("start", None, 64, {}),
                                                     ("d_s_settled", 64, 256, {"mean_degree_settled": True,
                                                                               "d_s": 2.01, "window": [3, 9]}))):
        repo.conn.execute(
            "INSERT INTO engine_decisions(campaign_id,decision_id,candidate_id,at_n,next_n,action,rule,reason,"
            "priority,queue_order,jobs_created,rows_changed,released_hold,jobs_seen,engine,facts_json,created_utc) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (campaign_id, f"{campaign_id}-{i}", law, at_n, next_n, "run_next", rule, rule, None, None, 3, 3, False,
             "", "decision-engine-2", json.dumps(facts), now))


