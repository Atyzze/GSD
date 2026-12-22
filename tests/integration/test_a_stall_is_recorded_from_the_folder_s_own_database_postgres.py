from __future__ import annotations

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

LAW = "law-stall".ljust(64, "0")


def test_a_stall_is_read_from_the_database_as_it_stands_and_kept_beside_the_folder(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.observability import fleet_stalls as S
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        campaign = str(repo.create_campaign({"name": "stall"}, search_seed=3)["campaign_id"])
        repo.insert_candidate(LAW, campaign, {"terms": []}, "equilibrium", 1, "BASE_BLOCK_RUNNING")
        for seed in range(3):
            repo.insert_job(job_id=f"stall-{seed}", campaign_id=campaign, candidate_id=LAW, kind="simulate", stage="rung_n1024",
                            n=1024, seed=seed, replicate=0, spec={}, priority=64, requested_by="test", sealed=False)
        repo.emit("memory_admission_deferred", {"job_id": "stall-0", "n": 1024, "refusal": "transient_launch_ramp"})
        repo.emit("memory_admission_deferred", {"job_id": "stall-1", "n": 1024, "refusal": "transient_launch_ramp"})
        repo.emit("something_else", {"n": 64})
        repo.heartbeat("executor-2-41", {"slot": 2, "role": "simulation", "worked": False}, paced=True)
        assert S.observe(repo, tmp_path, limit=16, in_flight=13, at="t0") is None, "three free slots is no stall"
        row = S.observe(repo, tmp_path, limit=16, in_flight=2, at="t1")
        assert row["waiting"] == 3 and row["in_flight"] == 2 and row["limit"] == 16
        assert row["deferred"] == {"transient_launch_ramp at N=1024": 2}, "only the deferrals, by reason and size"
        assert row["slots"] and row["slots"][0]["slot"] == 2 and row["slots"][0]["worked"] is False
        assert isinstance(row["busy"], list) and all({"process", "state", "wait", "blocked_by"} <= set(one) for one in row["busy"])
        assert S.kept(tmp_path)[-1]["at"] == "t1" and len(S.kept(tmp_path)) == 1
        found = S.summary(S.kept(tmp_path))
        assert found["with_claims_deferred_in_the_minute_before"] == [{"what": "transient_launch_ramp at N=1024", "moments": 1}]


def test_a_stall_says_why_each_waiting_seed_was_not_taken_by_the_claim_s_own_clauses(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.observability import fleet_stalls as S
    from graph_scale_dynamics.services.worker import main as W
    armed = {"execution": {"one_shot": {"run_length_floor_from": 256}}}
    other = "law-idle".ljust(64, "0")
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        one = str(repo.create_campaign({"name": "one"}, search_seed=3)["campaign_id"])
        idle = str(repo.create_campaign({"name": "idle"}, search_seed=4)["campaign_id"])
        repo.insert_candidate(LAW, one, {"terms": []}, "equilibrium", 1, "BASE_BLOCK_RUNNING")
        repo.insert_candidate(other, idle, {"terms": []}, "equilibrium", 1, "BASE_BLOCK_RUNNING")
        for n in (256, 1024, 4096):
            repo.insert_job(job_id=f"one-{n}", campaign_id=one, candidate_id=LAW, kind="simulate", stage=f"rung_n{n}",
                            n=n, seed=0, replicate=0, spec=armed, priority=64, requested_by="test", sealed=False)
        repo.insert_job(job_id="idle-256", campaign_id=idle, candidate_id=other, kind="simulate", stage="rung_n256",
                        n=256, seed=0, replicate=0, spec=armed, priority=64, requested_by="test", sealed=False)
        repo.conn.execute("UPDATE jobs SET next_attempt_utc='2999-01-01T00:00:00Z' WHERE job_id='one-4096'")
        repo.set_workers_target(idle, 0)
        found = {(entry["reason"], entry["n"]): entry["count"] for entry in repo.queued_simulation_claimability()}
        assert found == {("claimable", 256): 1, ("smaller_size_open", 1024): 1, ("next_attempt_future", 4096): 1,
                         ("workers_target_zero", 256): 1}, "each seed under the first clause of the claim it fails"
        assert {entry["reason"] for entry in repo.queued_simulation_claimability(one)} == {
            "claimable", "smaller_size_open", "next_attempt_future"}, "one campaign's own, as the report reads it"
        taken = repo.claim_job("executor-0-1", ("simulate",))
        assert taken["job_id"] == "one-256" and repo.claim_job("executor-1-1", ("simulate",)) is None, \
            "what is said claimable is what the claim takes, and nothing else"
        why: dict = {}
        assert W.claim_simulation_for_owner(repo, "executor-2-1", why) is None
        assert why["claim"].startswith("nothing: no offer gave a seed"), why
        row = S.observe(repo, tmp_path, limit=16, in_flight=1, at="t2")
        assert row["contract"] == "gsd-fleet-stalls-3"
        assert row["waiting_by_reason"] == {"next_attempt_future": {"count": 1, "by_n": {"4096": 1}},
                                            "smaller_size_open": {"count": 1, "by_n": {"1024": 1}},
                                            "workers_target_zero": {"count": 1, "by_n": {"256": 1}}}
        assert row["offered"]["mode"] is None and row["offered"]["dex_open_to"] is None
        assert {one_row["campaign"]: one_row["workers_target"] for one_row in row["offered"]["campaigns"]}[idle] == 0
        found = S.summary(S.kept(tmp_path))
        assert [entry["reason"] for entry in found["waiting_by_reason"]] == [
            "next_attempt_future", "smaller_size_open", "workers_target_zero"]
        assert found["moments_without_reasons"] == 0
        assert found["claimable_only_above_the_dex_size"] == {"moments": 0, "open_to": {}}, "no size open, so nothing above one"
