from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


def test_a_design_that_draws_no_law_blind_starts_its_blind_campaign_paused(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    try:
        SD.start(repo, SD.design_for(ROOT, "194"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        kinds = {str(c["campaign_id"]): c["spec"]["study_design"]["kind"] for c in repo.all_campaigns()}
        blind = [cid for cid, kind in kinds.items() if kind == SD.BLIND]
        assert len(blind) == 1, "the blind campaign stays, empty"
        campaign = repo.campaign(blind[0])
        assert control.derived_state(campaign) == control.PAUSED, (
            "1088: a law budget of 0 is no budget at all to the proposer; in the sandbox 194 drew 80 laws blind")
        assert study.law_budget(repo, blind[0]) is None
        events = [e for e in repo.campaign_events(blind[0]) if e.get("event_type") == "campaign_paused"]
        assert events and "draws no law blind" in json.dumps(events[0])
        others = [cid for cid, kind in kinds.items() if kind != SD.BLIND]
        assert all(control.derived_state(repo.campaign(cid)) != control.PAUSED for cid in others)
    finally:
        repo.close()


def test_193_s_blind_campaign_still_starts_drawing():
    from graph_scale_dynamics.operations import study_design as SD
    assert SD.design_for(ROOT, "193")["law_budget"] == 10000 and SD.design_for(ROOT, "194")["law_budget"] == 0
