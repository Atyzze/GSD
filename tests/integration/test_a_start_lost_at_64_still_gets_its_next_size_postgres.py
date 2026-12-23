from __future__ import annotations

import json
from pathlib import Path

import pytest

from tests.support.starts import EVERY

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
STORED = {"random": "given"}


class Log:
    def write(self, *_args, **_fields):
        pass


def _started(repo, study: str):
    from graph_scale_dynamics.operations import study_design as SD
    SD.start(repo, SD.design_for(ROOT, study), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    return repo.campaign("0")["spec"]


def test_a_job_of_197_says_how_long_it_may_run_and_waits_for_a_lattice_s_first_move(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.db.decision_store import DecisionStore
    from graph_scale_dynamics.decisions.decider import decide_pass
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.research import frozen_paper
    law = {"dsl_version": 1, "init": "empty", "terms": [{"op": "triangle_count", "params": {}, "coeff": {"c0": -1.0, "scale": "one"}}, {"op": "degree_anchor", "params": {"k": 6}, "coeff": {"c0": 4.0, "scale": "one"}}],
           "dynamics": {"kind": "equilibrium", "beta": 1.0, "locality": 0.3, "sweeps": 30, "zero_temperature": True, "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}}}
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        spec, name = _started(repo, "197"), dsl.fingerprint(law)
        repo.insert_candidate(name, "0", law, "equilibrium", 1, "BASE_BLOCK_RUNNING")
        store = DecisionStore(repo, Log(), {"campaign_id": "0", "spec": spec})
        assert store.policy.every_start_to == 4096 and decide_pass(store, "0", store.policy)[("run_next", "start")] == 1
        jobs = {(job["start"], job["seed"]): job["spec"]["execution"] for job in repo.jobs("0", candidate_id=name)}
        assert {start for start, _seed in jobs} == set(EVERY)
        for (start, _seed), execution in jobs.items():
            can = frozen_paper.untouched(law, start, 64) if start != "given" else None
            assert execution["one_shot"]["max_sweeps_multiplier"] == 1048576
            assert execution["one_shot"].get("unmoved_starts_run_to") == (4096 if can is False else None), start
            assert (execution["sweeps_multiplier"] == 1) is (can is True), f"{start}: a start proved unable to move begins at the shortest length"


def test_the_store_makes_the_next_size_for_every_start_the_rule_names(isolated_postgres_schema):
    from dataclasses import replace
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.db.decision_store import DecisionStore
    from graph_scale_dynamics.decisions.every_chain import decide_every_chain
    from graph_scale_dynamics.dsl import dsl
    from tests.unit.test_a_refused_rung_runs_longer_and_holds_the_ladder import _read, _refused
    law = {"dsl_version": 1, "init": "empty", "terms": [{"op": "degree_cube_sum", "params": {}, "coeff": {"c0": 1.22, "scale": "one"}}],
           "dynamics": {"beta": 0.19, "kind": "equilibrium", "locality": 0.36, "move_mix": {"add": 0.12, "delete": 0.12, "swap": 0.76}, "sweeps": 30}}
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        spec, name = _started(repo, "197"), dsl.fingerprint(law)
        repo.insert_candidate(name, "0", law, "equilibrium", 1, "BASE_BLOCK_RUNNING")
        store = DecisionStore(repo, Log(), {"campaign_id": "0", "spec": spec})
        chains = {start: [_read(64)] for start in ("empty", "random", "triangular", "bcc", "fcc")} | {
            "square": [_refused(64, {"NOT_AT_REST": 1}, reason="budget")], "cubic": [_refused(64, {"NOT_AT_REST": 1}, reason="budget")],
            "tesseract": [_refused(64, {"DEGREE_CAP": 3}, reason="mean_degree_cap")]}
        found = decide_every_chain(name, chains, replace(store.policy, gate_shares=()))
        assert found.next_n == 256 and "tesseract" not in found.facts["starts"] and {"square", "cubic"} <= set(found.facts["starts"])
        parts = {"moves": 1000, "evaluations": 500, "changes": 10, "lists": 300, "entries": 900, "tests": 400}
        for start, ended in (("square", "budget"), ("cubic", "budget"), ("bcc", "completed")):
            for seed in (21, 22, 23):
                repo.conn.execute("INSERT INTO seed_chains(job_id,campaign_id,candidate_id,n,seed,start,replicate,sweeps_multiplier,execution_key,"
                                  "result_artifact,chains_json,created_utc) VALUES(?,?,?,?,?,?,0,1,'k',?,?,'2026-12-22T00:00:00Z')",
                                  (f"job-{start}-{seed}", "0", name, 64, seed if ended == "budget" or seed > 21 else 20, start, f"art-{start}-{seed}",
                                   json.dumps([{"start": start, "run_ended": ended, "certified": ended == "completed", "parts": parts}])))
        store.enqueue_seeds("0", name, int(found.next_n), seeds=3, queue_order=0, starts=found.facts["starts"])
        made = {job["start"] for job in repo.jobs("0", candidate_id=name) if job["n"] == 256}
        assert made == {start for start in EVERY if start != "tesseract"}
        policies = {job["start"]: job["spec"]["execution"]["one_shot"] for job in repo.jobs("0", candidate_id=name) if job["n"] == 256}
        whole = policies["bcc"]["work_budget"]
        assert "still_moving_at" not in policies["bcc"] and "still_moving_at" not in policies["empty"]
        for start in ("square", "cubic"):
            assert policies[start]["still_moving_at"] == 64 and policies[start]["work_budget"] < whole, (
                "a start none of whose seeds rested at 64 has its next size, and not that size's whole budget")
