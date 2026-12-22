from __future__ import annotations

from graph_scale_dynamics.services.api import campaign_manager as manager


class _Conn:
    def __init__(self, by_sql):
        self.by_sql = by_sql

    def execute(self, sql, params=()):
        rows = self.by_sql[sql]

        class _Result:
            def fetchall(self):
                return rows
        return _Result()


class _Repo:
    def __init__(self, by_sql):
        self.conn = _Conn(by_sql)


def test_the_card_s_core_hours_carry_the_analysis_the_engine_does():
    repo = _Repo({manager._COMPUTE: [{"campaign_id": "1", "simulation_seconds": 9_500_000.0, "analysis_seconds": 0.0,
                                      "unsuccessful_seconds": 0.0}],
                  manager._ANALYSIS_COMPUTE: [{"campaign_id": "1", "analysis_seconds": 2_040_000.0}]})
    card = manager.compute_seconds(repo)["1"]
    assert card["analysis_core_seconds"] == 2_040_000.0 and card["core_seconds"] == 11_540_000.0
    assert "analysis_attempts" in manager._ANALYSIS_COMPUTE


def test_a_finished_graph_is_one_start_s_seed_once_however_many_jobs_ran_it():
    sql = manager._LAWS_BY_RUNG
    assert "COUNT(DISTINCT (candidate_id,start,seed)) FILTER (WHERE status='done' AND result_artifact IS NOT NULL) " \
           "AS finished" in sql
    assert "COUNT(DISTINCT (candidate_id,start,seed)) AS bought" in sql


