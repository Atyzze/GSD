from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


def test_study_180_starts_four_blind_batches_and_its_focus_with_nothing_seeded(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex_groups, focus
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "180"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        kinds = sorted(str(c["spec"]["study_design"]["kind"]) for c in repo.all_campaigns()
                       if (c["spec"].get("study_design") or {}).get("study") == "180")
        assert kinds.count("blind") == 4 and "seed" not in kinds, kinds
        state = focus.load(repo)
        assert state is not None and state["study"] == "180" and state["current"] is None
        assert not state.get("regions") and not state.get("zones"), "nothing seeded in advance"
        assert dex_groups.keep(repo, None, force=True) is None and dex_groups.reading(state) is None, (
            "no dex read in: nothing to group")
