from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
UI = ROOT / "graph_scale_dynamics" / "resources" / "ui"


def _campaign(repo, tmp_path) -> str:
    from tests.integration.slice_driver import every_chain_spec
    spec = json.loads(every_chain_spec(tmp_path / "spec.json", let_through=True).read_text())
    campaign_id = str(repo.create_campaign(spec, search_seed=1)["campaign_id"])
    version = repo.campaign_analysis_contract(campaign_id)
    laws = {"a": ("BASE_BLOCK_RUNNING", [64, 256], ("run_next", "keep_going", 256, 1024)),
            "b": ("PARKED", [64, 256, 1024], ("hold", "starts_alike", 1024, None)),
            "c": ("HELD", [64, 256, 1024, 4096], ("hold", "waiting", 4096, 16384)),
            "d": ("STOPPED", [64], ("stop", "empty", 64, None)),
            "e": ("PROPOSED", [], None)}
    for i, (name, (state, rungs, decision)) in enumerate(sorted(laws.items())):
        law = name.ljust(64, "1")
        reason = f"decision engine: {decision[1]}" if decision else None
        repo.insert_candidate(law, campaign_id, {"terms": [{"op": "edge_count", "params": {}, "coeff": {
            "c0": 0.1 + i, "scale": "one"}}], "dynamics": {"kind": "metropolis", "beta": 1.0}}, "metropolis", 1, state)
        repo.conn.execute("UPDATE campaign_candidates SET state=?, state_reason=? WHERE campaign_id=? AND candidate_id=?",
                          (state, reason, campaign_id, law))
        for n in rungs:
            repo.conn.execute(
                "INSERT INTO rung_summaries(campaign_id,candidate_id,n,analysis_version,summary_json,created_utc) "
                "VALUES(?,?,?,?,?,?)", (campaign_id, law, n, version, "{}", "2026-11-25T20:00:00Z"))
        if decision:
            action, rule, at_n, next_n = decision
            repo.conn.execute(
                "INSERT INTO engine_decisions(campaign_id,decision_id,candidate_id,at_n,next_n,action,rule,reason,"
                "jobs_created,rows_changed,released_hold,jobs_seen,engine,facts_json,created_utc) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (campaign_id, f"{i + 1:020d}-aaaaaaaa", law, at_n, next_n, action, rule, rule, 0, 0, False, "",
                 "test", "{}", "2026-11-25T20:00:00Z"))
    from graph_scale_dynamics.observability import score_board
    score_board.keep(repo, campaign_id, {"c".ljust(64, "1"): {"score": 7, "top_n": 4096}})
    return campaign_id


def test_the_selection_s_ladder_reads_the_same_live_from_a_bundle_s_tables_and_in_the_page(isolated_postgres_schema,
                                                                                          tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.observability import selection_ladder as SL
    from graph_scale_dynamics.reporting import study_tables
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        campaign = _campaign(repo, tmp_path)
        live = SL.facts(repo, [campaign])
        points: dict = {}
        list(study_tables.rung_rows(repo, [campaign], points))
        rows = json.loads(json.dumps(list(study_tables.law_rows(repo, [campaign], points)), default=str))
    from_bundle = SL.facts_of_rows(rows)
    assert {tuple(map(str, f[:2])): f for f in live} == {tuple(map(str, f[:2])): f for f in from_bundle}, (
        "law by law, the live folder and its bundle's tables say the same")
    ladder = {r["n"]: r for r in SL.ladder(live)}
    assert [ladder[n]["laws"] for n in (64, 256, 1024, 4096)] == [4, 3, 2, 1]
    assert ladder[1024]["under_way"] == 1, "a law running toward 1,024"
    assert ladder[1024]["settled"] == {"starts_alike": 1} and ladder[64]["settled"] == {"empty": 1}
    assert ladder[4096]["waiting"] == 1 and ladder[4096]["scoring"] == 1
    keep = {(campaign, "b".ljust(64, "1")), (campaign, "c".ljust(64, "1"))}
    node = shutil.which("node") or "/opt/node22/bin/node"
    script = ("global.window={};require(process.argv[1]);const [facts,keep]=JSON.parse(require('fs').readFileSync(0,'utf8'));"
              "process.stdout.write(JSON.stringify([window.GSD_SELECTION.ladder(facts,null),"
              "window.GSD_SELECTION.ladder(facts,new Set(keep))]))")
    out = subprocess.run([node, "-e", script, str(UI / "selection.js")], check=True, capture_output=True, text=True,
                         input=json.dumps([live, [f"{c}|{law}" for c, law in sorted(keep)]]), timeout=60)
    whole, kept = json.loads(out.stdout)
    assert whole == SL.ladder(live), "the page's ladder is the server's, row by row"
    assert kept == SL.ladder(live, keep), "and the same for a selection"
    assert [r["laws"] for r in kept] == [2, 2, 2, 1]
