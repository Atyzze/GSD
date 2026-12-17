from __future__ import annotations

import json

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

LAW = "b" * 64


def _campaign(repo, tmp_path) -> str:
    from tests.integration.slice_driver import every_chain_spec
    spec = json.loads(every_chain_spec(tmp_path / "spec.json").read_text())
    campaign_id = str(repo.create_campaign(spec, search_seed=1)["campaign_id"])
    repo.insert_candidate(LAW, campaign_id, {"terms": [{"op": "edge_count", "params": {}, "coeff": {
        "c0": 0.5, "scale": "one"}}], "dynamics": {"kind": "metropolis", "beta": 1.0}}, "metropolis", 1, "DONE")
    return campaign_id


def _side(degree: float, d_s: float | None) -> dict:
    out = {"mean_degree": {"mean": degree, "se": 0.01, "seeds": 3}, "giant_fraction": {"mean": 1.0, "se": 0.0}}
    if d_s is not None:
        out["d_s"] = {"mean": d_s, "se": 0.02, "seeds": 3}
    return out


def _rung(n: int, seeds: int) -> dict:
    return {"n": n, "seeds": seeds, "empty": _side(0.0, None), "given": _side(6.98, None),
            "more_given": {"square": _side(4.0, 2.0)}}


def test_a_rung_summary_written_before_its_starts_were_kept_is_filled_once_and_keeps_what_it_held(
        isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.observability import rung_run, rung_starts
    from graph_scale_dynamics.operations import dex_claims, rows
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        campaign = _campaign(repo, tmp_path)
        version = repo.campaign_analysis_contract(campaign)
        for n, seeds in ((64, 3), (256, 2)):
            repo.conn.execute(
                "INSERT INTO rung_summaries(campaign_id,candidate_id,n,analysis_version,summary_json,created_utc) "
                "VALUES(?,?,?,?,?,?)", (campaign, LAW, n, version,
                                        json.dumps({"seeds": seeds, "mean_degree": {"mean": 0.0, "se": 0.0}}),
                                        "2026-12-03T00:00:00Z"))
        assert rows.rung_readings(repo, law=LAW) == [], "no start is kept in a summary the analyzer wrote before"
        before = dex_claims.FILLED[0]
        assert dex_claims.filled_starts(repo, campaign, LAW, {"rungs": [_rung(64, 3), _rung(256, 3)]})
        assert dex_claims.FILLED[0] - before == 1, "a rung read over other seeds than its summary is left alone"
        read = {row["start"]: row for row in rows.rung_readings(repo, law=LAW, n=64)}
        assert sorted(read) == ["empty", "given", "square"]
        assert (read["square"]["d_s"], read["square"]["d_s_se"], read["given"]["mean_degree"]) == (2.0, 0.02, 6.98)
        assert rows.rung_readings(repo, law=LAW, n=256) == []
        held = json.loads(repo.conn.execute("SELECT summary_json FROM rung_summaries WHERE candidate_id=? AND n=64",
                                            (LAW,)).fetchone()["summary_json"])
        assert held["seeds"] == 3 and held["mean_degree"] == {"mean": 0.0, "se": 0.0}, "what it held is kept"
        assert held["starts_contract"] == rung_starts.CONTRACT
        assert repo.fill_rung_starts(campaign, LAW, version, {64: (3, rung_starts.block(_rung(64, 3)))}) == 0, \
            "a summary is filled once"
        kept = {"seeds": [{"seed": 0, "ended": "completed", "last": 480.0, "at": {"empty": 240.0}, "checks": [[240.0, 0.004]]}]}
        ran = {64: (3, {"over_run_contract": rung_run.CONTRACT, "over_run": kept}), 256: (3, {"over_run_contract": rung_run.CONTRACT, "over_run": kept})}
        assert repo.fill_rung_starts(campaign, LAW, version, ran, "over_run_contract") == 1, "the run beside the starts, on the same seeds only"
        assert repo.fill_rung_starts(campaign, LAW, version, ran, "over_run_contract") == 0
        held = json.loads(repo.conn.execute("SELECT summary_json FROM rung_summaries WHERE candidate_id=? AND n=64",
                                            (LAW,)).fetchone()["summary_json"])
        assert rung_run.of_summary(held) == kept and held["starts_contract"] == rung_starts.CONTRACT
