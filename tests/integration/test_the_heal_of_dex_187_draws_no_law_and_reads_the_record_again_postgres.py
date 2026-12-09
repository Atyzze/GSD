from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from tests.integration import test_a_dex_s_keepers_are_parked_and_what_changes_a_lattice_is_searched_postgres as T
from tests.integration import test_a_dex_without_verdicts_is_read_in_as_unverified_prior_postgres as P

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema"),
              pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")]

ROOT = Path(__file__).resolve().parents[2]


def test_the_heal_s_design_draws_no_law_and_reads_a_verdictless_record_again_whole(isolated_postgres_schema,
                                                                                    tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import focus, register, study_seed
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling import work_groups
    init_db(isolated_postgres_schema.dsn)
    design = SD.design_for(ROOT, "191")
    assert design["campaigns"] == [] and design["law_budget"] == 0 and design["groups"] == {"N": 1}
    k1, k1_spec = T._law(T.KEEPS, 0.188203)
    c1, c1_spec = T._law(T.CHANGES, 0.2)
    laws = [("S187-Z13-G0", k1, k1_spec, 27), ("S187-Z13-G1", c1, c1_spec, 3)]
    classed = {k1: T._conditions(empty="empty", bcc="kept", tesseract="dark"),
               c1: T._conditions(empty="empty", bcc="kept", tesseract="another")}
    folder = tmp_path / "import"
    folder.mkdir()
    with Repo(isolated_postgres_schema.dsn) as repo:
        first = SD.start(repo, design, json.loads(json.dumps(T.SURVEY)), tree=ROOT, log=lambda *_a: None)
        state = focus.load(repo)
        assert first == str(state["campaigns"][focus.NEIGHBOURS]), "a design that draws no law names its focus's own"
        kinds = sorted((c["spec"]["study_design"]["kind"], c["spec"]["study_design"]["group"])
                       for c in repo.all_campaigns())
        assert kinds == [("focus", "N"), ("focus", "N")], "no law drawn: the focus's two campaigns alone"
        assert state["dex_first"] is True and work_groups.shares(repo) == {"N": 1}
        from graph_scale_dynamics.operations import push_ladder, zone_search
        edges, pushed = zone_search.edges_campaign(repo, state, tree=ROOT), push_ladder.campaign(repo, state, tree=ROOT)
        assert edges and pushed and edges != pushed, (
            "the zone search's campaign and the push's are made from the design with no campaign of its own")
        focus.save(repo, state)
        dropped = P._prior_dex(tmp_path / "work", folder, laws, classed, register.host_here())
        found = D.absorb(repo, folder)
        assert [f["bundle"] for f in found] == [D.name_of(dropped)] and found[0]["laws_added"] == 2
        state = focus.load(repo)
        taken = register.held(state)
        assert taken["mode"] == register.PRIOR and taken["held"] == 0, "the record's readings are prior: all run again"
        seeded = study_seed.campaign_of(state)
        held = {r["candidate_id"] for r in repo.conn.execute(
            "SELECT candidate_id FROM campaign_candidates WHERE campaign_id=?", (str(seeded),)).fetchall()}
        assert held == {k1, c1}
        full = D.of_folder(repo, blobs=None, import_folder=folder)
        decided = {e["law"]: e["trail"].get("read_again") for e in full["laws"]}
        assert {law: (one["decision"], one["record"], one["prior"]) for law, one in decided.items() if one} == {
            k1: (D.OWED, D.name_of(dropped), True), c1: (D.OWED, D.name_of(dropped), True)}, (
            "each law read in owes its run here, its record named, the record prior")
