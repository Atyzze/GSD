from __future__ import annotations



from graph_scale_dynamics.services.api import campaign_manager as CM


def test_the_campaign_rows_carry_the_graphs_beside_the_laws():
    rows = CM._rung_rows({256: 10, 1024: 4}, {256: 9}, {256: 30, 1024: 11})
    assert [(r["n"], r["laws"], r["graphs"], r["measured"]) for r in rows] == [(256, 10, 30, 9), (1024, 4, 11, 0)]
    assert "graphs" in CM._LAWS_BY_RUNG and "result_artifact IS NOT NULL" in CM._LAWS_BY_RUNG
