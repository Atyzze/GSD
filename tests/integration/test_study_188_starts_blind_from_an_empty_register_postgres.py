from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


def test_study_188_starts_its_four_blind_batches_and_no_dex_s_campaign_until_a_dex_is_read_in(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex_check, focus
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling.job_creation import first_seed
    init_db(isolated_postgres_schema.dsn)
    design = SD.design_for(ROOT, "188")
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, design, json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        ours = {str(c["campaign_id"]): c["spec"] for c in repo.all_campaigns()
                if (c["spec"].get("study_design") or {}).get("study") == "188"}
        kinds = sorted(str(spec["study_design"]["kind"]) for spec in ours.values())
        assert kinds.count("blind") == 4 and "seed" not in kinds, kinds
        blind = [spec for spec in ours.values() if spec["study_design"]["kind"] == "blind"]
        assert all(first_seed(spec) == 3 for spec in blind), "the chains' seeds from 3, as 187's"
        searched = sorted(int(c["search_seed"]) for c in repo.all_campaigns()
                          if str(c["campaign_id"]) in ours and c["spec"]["study_design"]["kind"] == "blind")
        assert searched == sorted(design["search_seeds"]), "the design's own search seeds, one a batch"
        state = focus.load(repo)
        assert state is not None and state["study"] == "188" and state["current"] is None
        assert dex_check.scores_recorded(repo) == {}, "no dex read in: nothing recorded to verify"
