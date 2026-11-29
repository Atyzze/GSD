from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


def test_study_182_starts_four_blind_batches_and_its_focus_with_three_seeds_for_the_law_in_focus(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex_check, focus
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "182"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        ours = {str(c["campaign_id"]): c["spec"] for c in repo.all_campaigns()
                if (c["spec"].get("study_design") or {}).get("study") == "182"}
        kinds = sorted(str(spec["study_design"]["kind"]) for spec in ours.values())
        assert kinds.count("blind") == 4 and "seed" not in kinds, kinds
        state = focus.load(repo)
        assert state is not None and state["study"] == "182" and state["current"] is None
        made = state["campaigns"]
        assert ours[made[focus.SEEDS]]["default_seeds"] == ours[made[focus.NEIGHBOURS]]["default_seeds"] == 3
        assert dex_check.note_scores(repo, state) is False and dex_check.scores_recorded(repo) == {}, (
            "no dex read in: no recorded score to show")
