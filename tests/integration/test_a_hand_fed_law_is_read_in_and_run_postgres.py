from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

pytestmark = [pytest.mark.integration, pytest.mark.postgres]

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


class Log:
    def write(self, *args, **kwargs):
        pass


def test_the_known_answers_dropped_into_a_study_s_import_folder_are_read_in_hand_fed_and_run(
        isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, focus, hand_fed, register, study_seed, zone_live
    from graph_scale_dynamics.operations import standing_controls as SC
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.services.controller.engine_campaign import run_engine_campaign

    init_db(isolated_postgres_schema.dsn)
    folder = tmp_path / "import"
    folder.mkdir()
    five = {law["label"]: law["candidate_id"] for law in SC.laws(SC.load_criterion())}
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "189"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        assert SC.repair(repo)["why"] == SC.NOT_MADE and not SC.existing(repo), "no campaign of the controls"
        state = focus.load(repo)
        assert state["dex_first"] is True and dex_check.known_first(repo, state, set()) is None, (
            "nothing read in: no law of known answer leads the zones")
        assert D.absorb(repo, folder) == [], "an empty import folder: 189 runs blind"

        shutil.copyfile(hand_fed.KNOWN_ANSWERS, folder / "known_answers.json")
        found = D.absorb(repo, folder)
        assert [(f["bundle"], f["laws_added"], f.get("hand_fed")) for f in found] == [("known_answers.json", 5, True)]
        assert D.absorb(repo, folder) == [], "read once"
        seeded = study_seed.seeded_campaign(repo, "189")
        held = {r["candidate_id"] for r in repo.conn.execute(
            "SELECT candidate_id FROM campaign_candidates WHERE campaign_id=?", (seeded,)).fetchall()}
        assert held == set(five.values()), "the five, in the study's own campaign of what is read in"
        state = focus.load(repo)
        assert study_seed.hand_fed(state) == set(five.values())
        taken = register.latest(state)
        assert taken["mode"] == register.EVERY_LAW and taken["why"].startswith("hand fed") and taken["held"] == 0
        assert zone_live.part_of(state, zone_live.DEX, seeded, five["P1"]) == "a hand-fed law, read here"
        known = dex_check.known_first(repo, state, set())
        assert known is not None and known["centre"] == five["P1"] and known["code"] == "P1", (
            "read in, the lattice law of known answer leads the zones, as 903 has it")
        spec = repo.campaign(seeded)["spec"]
        assert "ollivier_curvature" not in spec["operator_whitelist"], "189 leaves out the term C1 needs"
        curved = repo.candidate(five["C1"], seeded)["spec"]
        assert dex_check.problems_here(spec, curved) and not dex_check.problems_here(spec, curved, hand_fed=True), (
            "the draw's terms hold a law of a dex read in, not a hand-fed one")
        assert not dex_check.cannot_run(repo, state), "no hand-fed law is one this folder cannot run"
        passed = run_engine_campaign(repo, Log(), {"campaign_id": seeded, "spec": spec})
        assert passed["admitted"] == 5, passed
        sizes = {(str(row["candidate_id"]), int(row["n"])) for row in repo.conn.execute(
            "SELECT candidate_id, n FROM jobs WHERE campaign_id=? AND kind='simulate'", (seeded,)).fetchall()}
        assert {law for law, _n in sizes} == set(five.values()) and {n for _law, n in sizes} == {64}, (
            "each is run here from the first size, C1 with its term the blind draw leaves out")
