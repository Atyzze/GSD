from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.db.repo import Repo, init_db
from graph_scale_dynamics.operations import standing_controls as SC

pytestmark = [pytest.mark.integration, pytest.mark.postgres]


class Log:
    def write(self, *args, **kwargs):
        pass


def _as_998_made_it(repo, criterion) -> str:
    from graph_scale_dynamics.operations import campaign_control as control
    spec = SC.campaign_spec(criterion)
    spec.setdefault("engine", {}).setdefault("policy", {})["promising_bar"] = False
    return str(control.create_campaign(repo, spec, reason="the standing controls", search_seed=542)["campaign_id"])


def test_no_new_folder_makes_the_controls_and_a_folder_that_holds_them_keeps_them_as_they_run(
        isolated_postgres_schema):
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study
    from graph_scale_dynamics.services.api import campaign_manager
    from graph_scale_dynamics.services.controller.engine_campaign import run_engine_campaign

    criterion = SC.load_criterion()
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, control.shipped_spec(), search_seed=7, log=lambda *_: None)
        none = SC.repair(repo)
        assert none["created"] is None and none["why"] == SC.NOT_MADE and SC.render(none) == []
        assert not SC.existing(repo), "a study's folder from 1001 is given no campaign of the standing controls"
        campaign_id = _as_998_made_it(repo, criterion)
        kept = SC.repair(repo)
        assert kept["created"] is None and kept["campaign_id"] == campaign_id and kept["added"] == 5
        assert SC.render(kept) == [f"hand fed: Campaign {campaign_id}, the laws of known answer this folder was given "
                                   f"before 1001, given the 5 of them it lacked"]
        again = SC.repair(repo)
        assert again["added"] == 0 and SC.render(again) == [], "a folder that holds them keeps them as they are"
        spec = repo.campaign(campaign_id)["spec"]
        assert spec["name"] == SC.NAME and spec["controls_criterion"] == "gsd-controls-criterion-2"
        passed = run_engine_campaign(repo, Log(), {"campaign_id": campaign_id, "spec": spec})
        assert passed["admitted"] == 5 and passed["decisions"].get("run_next:start") == 5, passed
        starts = {}
        for job in repo.conn.execute("SELECT candidate_id,n,spec_json FROM jobs WHERE campaign_id=? "
                                     "AND kind='simulate'", (campaign_id,)).fetchall():
            one_shot = json.loads(job["spec_json"])["execution"]["one_shot"]
            starts[str(job["candidate_id"])] = one_shot.get("given_start")
            assert int(job["n"]) == 64
        by_label = {law["label"]: law["candidate_id"] for law in SC.laws(criterion)}
        assert starts[by_label["C1"]] == {"family": "periodic_cubic_quotient", "n": 64}
        assert starts[by_label["P1"]] == {"family": "periodic_square_lattice", "n": 64}
        shown = {c["campaign_id"]: c for c in campaign_manager.overview(repo)["campaigns"]}[campaign_id]
        assert shown["hand_fed"] and "ollivier_curvature" in shown["terms"]
        assert shown["laws_total"] == 5 and shown["graphs_total"] == 0
        assert shown["control_verdict"]["overall"] == "incomplete", "nothing read yet"


def test_a_controls_campaign_the_operator_deletes_is_not_made_again(isolated_postgres_schema):
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study

    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, control.shipped_spec(), search_seed=7, log=lambda *_: None)
        standing = _as_998_made_it(repo, SC.load_criterion())
        repo.set_campaign_status(standing, "closed")
        repo.delete_campaign(standing)
        again = SC.repair(repo)
        assert again["created"] is None and again["why"] == SC.NOT_MADE and SC.render(again) == []
        assert standing not in {c["campaign_id"] for c in repo.all_campaigns()} and not SC.existing(repo)
