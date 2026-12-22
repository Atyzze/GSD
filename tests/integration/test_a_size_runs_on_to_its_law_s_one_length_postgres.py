from __future__ import annotations

import json

import pytest

from tests.integration.test_a_longer_chain_postgres import CANDIDATE, SPEC, Log, _artifact

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")


def test_the_same_seeds_go_on_from_their_saved_states_to_the_length_named_and_end_there(isolated_postgres_schema):
    from graph_scale_dynamics.db.decision_store import DecisionStore
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.decisions.decider import apply
    from graph_scale_dynamics.decisions.engine import RUN_NEXT, Decision, Policy
    from graph_scale_dynamics.decisions.one_length import ONE_LENGTH
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    from graph_scale_dynamics.services.worker.branch import RESUME_FROM
    law = dsl.fingerprint(CANDIDATE)
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        campaign_id = str(repo.create_campaign(SPEC, search_seed=1)["campaign_id"])
        repo.insert_candidate(law, campaign_id, CANDIDATE, "equilibrium", 1, "EXTENDING")
        for seed, ran in enumerate((64, 64, 256)):
            raw, saved = f"raw{seed}", f"saved{seed}"
            _artifact(repo, raw)
            _artifact(repo, saved)
            repo.conn.execute("INSERT INTO artifact_retention(artifact_hash,storage_class,body_state,created_utc,updated_utc) "
                              "VALUES(?,'resume_checkpoint','present','t','t')", (saved,))
            repo.conn.execute("INSERT INTO artifact_retention(artifact_hash,storage_class,body_state,checkpoint_artifact,created_utc,"
                              "updated_utc) VALUES(?,'raw_simulation','present',?,'t','t')", (raw, saved))
            metrics = {"health": {"rung_terminal": {"reason": "completed", "final_multiplier": ran, "passes_in_a_row": 2},
                                  "equilibration": {"sweeps_multiplier": ran}}}
            repo.conn.execute("INSERT INTO measurements(campaign_id,analysis_id,candidate_id,n,seed,start,analysis_version,input_artifact,"
                              "metrics_json,created_utc) VALUES(?,?,?,?,?,'empty',?,?,?,?)",
                              (campaign_id, f"a{seed}", law, 1024, seed, ANALYSIS_VERSION, raw, json.dumps(metrics), "t"))
        store = DecisionStore(repo, Log(), {"campaign_id": campaign_id, "spec": SPEC})
        decision = Decision(law=law, action=RUN_NEXT, rule=ONE_LENGTH, reason="", at_n=1024, next_n=1024, priority=2,
                            facts={"one_length": {"n": 1024, "length": 256, "needed_at": 16384}})
        assert apply(store, campaign_id, decision, Policy.from_spec(SPEC))["jobs_created"] == 2, "the seed that ran the length already stays as it is"
        rows = repo.conn.execute("SELECT stage, seed, spec_json FROM jobs WHERE campaign_id=? ORDER BY seed", (campaign_id,)).fetchall()
        assert [row["stage"] for row in rows] == ["longer_n1024_x256"] * 2 and [int(row["seed"]) for row in rows] == [0, 1]
        execution = json.loads(rows[0]["spec_json"])["execution"]
        one_shot = execution["one_shot"]
        assert execution["sweeps_multiplier"] == 256 and one_shot["min_sweeps_multiplier"] == 256
        assert one_shot["required_consecutive_passes"] == 1, "its shorter run passed twice: one pass at the length ends it there"
        assert one_shot["max_sweeps_multiplier"] == 4 * int(one_shot_policy(SPEC, 1024)["max_sweeps_multiplier"])
        assert [json.loads(row["spec_json"])["execution"][RESUME_FROM] for row in rows] == [
            {"artifact": f"saved{seed}", "input": f"raw{seed}"} for seed in (0, 1)], "each goes on from its own saved state"
        assert store.longer_chains(campaign_id, law) == [1024], "it may run to the longest length there is: no second longer run follows it"


def test_a_size_read_from_another_campaign_is_run_whole_so_its_seeds_stay_together(isolated_postgres_schema):
    from graph_scale_dynamics.db.decision_store import DecisionStore
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    law = dsl.fingerprint(CANDIDATE)
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        before, now = (str(repo.create_campaign(dict(SPEC, name=name), search_seed=1)["campaign_id"]) for name in ("before", "now"))
        for campaign in (before, now):
            repo.insert_candidate(law, campaign, CANDIDATE, "equilibrium", 1, "EXTENDING")
        for seed, (reason, ran) in enumerate((("completed", 64), ("completed", 256), ("frozen", 8))):
            raw = f"raw{seed}"
            _artifact(repo, raw)
            metrics = {"health": {"rung_terminal": {"reason": reason, "final_multiplier": ran}, "equilibration": {"sweeps_multiplier": ran}}}
            repo.conn.execute("INSERT INTO measurements(campaign_id,analysis_id,candidate_id,n,seed,start,analysis_version,input_artifact,"
                              "metrics_json,created_utc) VALUES(?,?,?,?,?,'empty',?,?,?,?)",
                              (before, f"a{seed}", law, 1024, seed, ANALYSIS_VERSION, raw, json.dumps(metrics), "t"))
        store = DecisionStore(repo, Log(), {"campaign_id": now, "spec": SPEC})
        store._borrowed = {law: {1024: before}}
        own = DecisionStore(repo, Log(), {"campaign_id": before, "spec": SPEC})
        runs = {run["seed"]: run for run in own._runs_of_a_start(before, law, 1024, "empty")}
        assert sorted(runs) == [0, 1, 2] and store._short_of(now, law, 1024, 256, [0, 1, 2], runs) == [0, 1, 2], "borrowed"
        assert own._short_of(before, law, 1024, 256, [0, 1, 2], runs) == [0], "a frozen chain has nowhere to go"
