from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from tests.integration import test_a_dex_s_keepers_are_parked_and_what_changes_a_lattice_is_searched_postgres as T
from tests.integration import test_a_dex_without_verdicts_is_read_in_as_unverified_prior_postgres as P
from tests.integration import test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres as R

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema"),
              pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")]

ROOT = Path(__file__).resolve().parents[2]


def test_191_draws_blind_from_an_empty_folder_and_reads_a_dex_uploaded_later_to_both_class_sizes(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import focus, recorded_seeds, register, study_seed
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    design = SD.design_for(ROOT, "191")
    k1, k1_spec = T._law(T.KEEPS, 0.188203)
    c1, c1_spec = T._law(T.CHANGES, 0.2)
    laws = [("S187-Z13-G0", k1, k1_spec, 27), ("S187-Z13-G1", c1, c1_spec, 3)]
    classed = {k1: T._conditions(empty="empty", bcc="kept", tesseract="dark"),
               c1: T._conditions(empty="empty", bcc="kept", tesseract="another")}
    folder = tmp_path / "import"
    folder.mkdir()
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, design, json.loads(json.dumps(T.SURVEY)), tree=ROOT, log=lambda *_a: None)
        kinds = sorted((c["spec"]["study_design"]["kind"], c["spec"]["study_design"]["group"])
                       for c in repo.all_campaigns())
        assert kinds.count(("blind", "A")) == 4 and ("seed", "N") not in kinds, (
            "four blind batches and no dex campaign before a dex is read in")
        blind = next(c for c in repo.all_campaigns() if c["spec"]["study_design"]["kind"] == "blind")
        assert blind["spec"]["study_design"]["first_seed"] == 9
        dropped = P._prior_dex(tmp_path / "work", folder, laws, classed, register.host_here())
        found = D.absorb(repo, folder)
        assert [f["bundle"] for f in found] == [D.name_of(dropped)] and found[0]["laws_added"] == 2
        state = focus.load(repo)
        assert register.latest(state)["mode"] == register.PRIOR
        from graph_scale_dynamics.services.api import focus_route as FR
        assert FR.note_upload(repo, {"name": D.name_of(dropped) + ".tar.zst", "bytes": 10, "kind": "dex"})
        noted = focus.load(repo)
        noted["events"] = [{"at": "later", "law": "x"}] * 200
        assert [u["uploaded"] for u in noted[FR.UPLOADS]] == [D.name_of(dropped) + ".tar.zst"], (
            "an upload is kept beside the events, which keep only their last 200")
        seeded = repo.campaign(study_seed.campaign_of(state))
        assert seeded["spec"]["study_design"]["kind"] == "seed" and seeded["spec"]["study_design"]["verify_to"] == 16384
        assert seeded["spec"]["budgets"]["max_n"] == 16384, (
            "a dex is read again to 16,384, both sizes a class is read at")
        assert recorded_seeds.held(repo) == {k1: {"64": [3, 4, 5]}, c1: {"64": [3, 4, 5]}}, (
            "the record's own seeds are kept for its laws' runs here")
        from graph_scale_dynamics.operations import dex_check, dex_groups
        from graph_scale_dynamics.services.api import focus_route
        assert focus_route.run_ratios_of(repo, state)["by_n"] == {}, "no law of the dex run here: no ratio to price by"
        R._controller_pass(repo, seeded["campaign_id"])
        jobs = {(str(row["candidate_id"]), int(row["seed"])): row["job_id"] for row in repo.conn.execute(
            "SELECT job_id, candidate_id, seed FROM jobs WHERE kind='simulate' AND n=64 AND campaign_id=?",
            (str(seeded["campaign_id"]),)).fetchall()}
        repo.set_flag(dex_check.SECONDS_FLAG, json.dumps({"contract": dex_check.SECONDS_CONTRACT, "bundles": [
            D.name_of(dropped)], "laws": {k1: {"64": 2.0}, c1: {"64": 4.0}}}))
        for number, (law, wall) in enumerate([(k1, 5.0), (c1, 8.0)], start=1):
            job = jobs[(law, 3)]
            repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (job,))
            repo.conn.execute(
                "INSERT INTO attempts(attempt_id,job_id,number,worker,started_utc,finished_utc,exit_code,wall_seconds) "
                "VALUES(?,?,?,?,?,?,?,?)", (f"a{number}", job, 1, "executor-1-1", "2026-12-09T13:00:00Z",
                                           "2026-12-09T13:00:09Z", 0, wall))
        focus_route._RATIOS.clear()
        assert focus_route.run_ratios_of(repo, state)["by_n"] == {}, (
            f"two laws are fewer than the {dex_groups.RATIO_FROM} a size's ratio is read from")
        monkeypatch.setattr(dex_groups, "RATIO_FROM", 2)
        focus_route._RATIOS.clear()
        assert focus_route.run_ratios_of(repo, state)["by_n"] == {"64": 2.5}, (
            "a run here took 2.5 and 2 times the seconds its record gives it: the median of the two, the larger")
