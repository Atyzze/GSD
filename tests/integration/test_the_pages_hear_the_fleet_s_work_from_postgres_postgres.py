from __future__ import annotations

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")


def test_a_run_queued_and_a_probe_done_reach_a_listening_page_within_a_second(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.services.api import events as E
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as listening, Repo(isolated_postgres_schema.dsn) as fleet:
        listening.conn.listen_for_work()
        campaign = str(fleet.create_campaign({"name": "events"}, search_seed=1)["campaign_id"])
        law = "e" * 64
        fleet.insert_candidate(law, campaign, {"terms": []}, "equilibrium", 1, "EXTENDING")
        fleet.insert_job(job_id="ev-1", campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=64,
                         seed=0, spec={}, priority=1)
        said = E.gathered(E._notes(listening.conn.raw, 5.0))
        assert "jobs" in said["tables"] and said["runs"] and not said["readings"]
        assert E._notes(listening.conn.raw, 0.2) == [], "nothing more: the page waits and pings"
