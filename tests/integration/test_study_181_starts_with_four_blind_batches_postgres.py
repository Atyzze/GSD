from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


def test_study_181_starts_four_blind_batches_and_its_focus_with_nothing_seeded(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex_groups, focus, zone_search
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "181"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        ours = [c for c in repo.all_campaigns() if (c["spec"].get("study_design") or {}).get("study") == "181"]
        kinds = sorted(str(c["spec"]["study_design"]["kind"]) for c in ours)
        assert kinds.count("blind") == 4 and "seed" not in kinds, kinds
        assert not any(zone_search.owned(c["spec"]) for c in ours), "the search's campaign is made by its first search"
        state = focus.load(repo)
        assert state is not None and state["study"] == "181" and state["current"] is None
        assert not state.get("regions") and not state.get("zones"), "nothing seeded in advance"
        assert focus.interval_of(state) == 60.0, "the focus steps once a minute until a search has points out"
        assert dex_groups.keep(repo, None, force=True) is None and dex_groups.zone_of(state) == {}, (
            "no dex read in: nothing to group")
