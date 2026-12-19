from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


def test_195_starts_paused_draws_nothing_and_its_dex_runs_on_the_rules_built_for_it(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.decisions.engine import Policy
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import focus, study
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    try:
        SD.start(repo, SD.design_for(ROOT, "195"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        made = {str(c["campaign_id"]): c["spec"]["study_design"]["kind"] for c in repo.all_campaigns()}
        blind = [cid for cid, kind in made.items() if kind == SD.BLIND]
        assert len(blind) == 1 and set(made.values()) == {SD.BLIND, "focus"}, made
        blind = blind[0]
        assert repo.conn.execute("SELECT COUNT(*) AS c FROM campaign_candidates").fetchone()["c"] == 0, "no law is drawn or listed"
        assert control.derived_state(repo.campaign(blind)) == control.PAUSED and study.law_budget(repo, blind) is None
        assert focus.by_hand(focus.load(repo))
        dex = SD.dex_campaign(repo, "195", tree=ROOT, log=lambda *_a: None)
        spec = repo.campaign(dex)["spec"]
        policy = Policy.from_spec(spec)
        assert spec["study_design"]["dex"] is True and spec["study_design"]["verify_to"] == 65536
        assert policy.any_start_climbs and policy.one_length_from == 1024 and policy.no_longer_past_budget
        assert {share for _gate, share in policy.gate_shares} == {1.0} and spec["limits"]["run_length_floor_from"] == 256
    finally:
        repo.close()
