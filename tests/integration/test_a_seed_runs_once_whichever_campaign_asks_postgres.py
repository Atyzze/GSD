from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.dsl import dsl

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

SPEC = dsl.normalize({"dsl_version": 1, "init": "empty",
                      "dynamics": {"kind": "equilibrium", "beta": 1.5, "sweeps": 30,
                                   "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}},
                      "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 1.0, "scale": "one"}}]})
LAW = dsl.fingerprint(SPEC)
CHAINS = [{"start": "empty", "init": "empty", "skipped": False, "ended": False, "termination": None,
           "accepted_moves": 120, "seconds": 0.5,
           "final": {"edge_count": 70, "peak_edge_count": 75, "max_degree": 5, "mean_degree": 2.1875},
           "parts": {"moves": 6400, "evaluations": 12}}]


class _Log:
    def __init__(self) -> None:
        self.lines: list[tuple[str, dict]] = []

    def write(self, event: str, **fields) -> None:
        self.lines.append((event, fields))


def _campaign(repo, tmp_path, name: str, multiplier: int = 1) -> dict:
    from tests.integration.slice_driver import every_chain_spec
    spec = json.loads(every_chain_spec(tmp_path / f"{name}.json").read_text())
    spec["name"] = name
    if multiplier != 1:
        spec["policy"] = dict(spec.get("policy") or {}, initial_sweeps_multiplier=multiplier)
    campaign_id = str(repo.create_campaign(spec, search_seed=1)["campaign_id"])
    repo.insert_candidate(LAW, campaign_id, SPEC, SPEC["dynamics"]["kind"], dsl.complexity(SPEC), "BASE_BLOCK_RUNNING")
    return repo.campaign(campaign_id)


def _asked(repo, campaign: dict, seeds: list[int], log: _Log, start: str = "empty") -> int:
    from graph_scale_dynamics.scheduling.job_creation import enqueue_simulation_rung
    return enqueue_simulation_rung(repo, log, campaign, repo.candidate(LAW, campaign["campaign_id"]), 64, seeds,
                                   "decider", starts=[start])


def _job(repo, campaign_id: str, seed: int, start: str = "empty") -> dict:
    return dict(repo.conn.execute("SELECT * FROM jobs WHERE campaign_id=? AND candidate_id=? AND seed=? AND start=?",
                                  (campaign_id, LAW, seed, start)).fetchone())


def _ran(repo, campaign_id: str, seed: int, *, measured: bool = True) -> str:
    job = _job(repo, campaign_id, seed)
    digest = f"{job['job_id'][:40]:0<64}"
    repo.conn.execute("UPDATE jobs SET status='leased',lease_owner='w',lease_generation=1 WHERE job_id=?",
                      (job["job_id"],))
    repo.record_attempt(f"attempt-{job['job_id'][:20]}", job["job_id"], 1, "w")
    assert repo.commit_job_result(job_id=job["job_id"], owner="w", lease_generation=1, digest=digest, size=10,
                                  media_type="application/json", meta={"sweeps_multiplier": 1},
                                  analysis_version=_version(), chains={"chains": CHAINS, "execution_key": "x"},
                                  attempt={"attempt_id": f"attempt-{job['job_id'][:20]}", "exit_code": 0,
                                           "wall_seconds": 2.0})
    if measured:
        _measure(repo, campaign_id, job["job_id"], digest, seed)
    return digest


def _measure(repo, campaign_id: str, job_id: str, digest: str, seed: int) -> None:
    repo.conn.execute("UPDATE analysis_queue SET status='leased',lease_owner='a',claim_token='t' WHERE campaign_id=? "
                      "AND input_artifact=?", (campaign_id, digest))
    assert repo.commit_analysis_result(campaign_id=campaign_id, input_artifact=digest, analysis_version=_version(),
                                       owner="a", claim_token="t", curves_digest="c" * 64, curves_size=4,
                                       producer_job=job_id, analysis_id=f"analysis-{digest[:20]}",
                                       candidate_id=LAW, n=64, seed=seed, metrics={"d_s": {"value": 1.9}})


def _version() -> str:
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    return ANALYSIS_VERSION


def test_a_run_with_other_chains_or_a_twin_taken_by_a_worker_is_not_kept(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import kept_runs
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        blind, longer = _campaign(repo, tmp_path, "blind"), _campaign(repo, tmp_path, "longer", multiplier=2)
        edges = _campaign(repo, tmp_path, "edges")
        log = _Log()
        _asked(repo, blind, [0], log)
        _ran(repo, blind["campaign_id"], 0)
        assert _asked(repo, longer, [0], log) == 1
        assert _job(repo, longer["campaign_id"], 0)["status"] == "queued", "other chains are another run"
        repo.conn.execute("UPDATE jobs SET status='leased',lease_owner='w2',lease_generation=1 WHERE campaign_id=?",
                          (longer["campaign_id"],))
        repo.conn.execute("DELETE FROM seed_chains")
        assert _asked(repo, edges, [0], log) == 1 and _job(repo, edges["campaign_id"], 0)["status"] == "queued", (
            "a run whose twin left no chains is run")
        job = _job(repo, edges["campaign_id"], 0)
        repo.conn.execute("UPDATE jobs SET status='leased',lease_owner='w3',lease_generation=1 WHERE job_id=?",
                          (job["job_id"],))
        assert not repo.keep_job(job_id=job["job_id"], campaign_id=edges["campaign_id"], candidate_id=LAW,
                                 stage=job["stage"], n=64, seed=0, replicate=0, spec=json.loads(job["spec_json"]),
                                 priority=1, requested_by="decider", twin_job=_job(repo, blind["campaign_id"], 0)["job_id"],
                                 analysis_version=_version()), "a run a worker has taken runs on"
        assert _job(repo, edges["campaign_id"], 0)["status"] == "leased"
        assert kept_runs.twins(repo, edges["campaign_id"], LAW, 64, 0, 0, json.loads(job["spec_json"])) == []


def test_of_two_twins_queued_the_one_the_fleet_serves_later_waits_and_a_run_waits_while_its_twin_runs(
        isolated_postgres_schema, tmp_path):
    import time

    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import kept_runs, modes
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        blind, edges = _campaign(repo, tmp_path, "blind"), _campaign(repo, tmp_path, "edges")
        log = _Log()
        _asked(repo, blind, [0, 1], log)
        _asked(repo, edges, [0, 1], log)
        asked = {seed: _job(repo, edges["campaign_id"], seed) for seed in (0, 1)}
        assert all(job["next_attempt_utc"] for job in asked.values()), (
            "two twins queued in campaigns the fleet serves alike: the one asked second waits")
        assert not any(_job(repo, blind["campaign_id"], seed)["next_attempt_utc"] for seed in (0, 1))
        soon = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 120))
        repo.conn.execute("UPDATE jobs SET status='leased',lease_owner='w',lease_generation=1 WHERE campaign_id=? "
                          "AND seed=0", (blind["campaign_id"],))
        repo.conn.execute("UPDATE jobs SET created_utc='2000-01-01T00:00:00Z',next_attempt_utc=? WHERE campaign_id=?",
                          (soon, edges["campaign_id"]))
        repo.conn.execute("UPDATE jobs SET created_utc='1999-01-01T00:00:00Z' WHERE campaign_id=?",
                          (blind["campaign_id"],))
        found = kept_runs.sweep(repo, force=True)
        assert found["waiting"] == 1, "the run whose twin is running keeps waiting; the one long queued does not"
        assert _job(repo, edges["campaign_id"], 0)["next_attempt_utc"] > soon
        assert _job(repo, edges["campaign_id"], 1)["next_attempt_utc"] == soon, (
            "a run whose twin has only been queued for two hours is let go when its wait ends")
        led = _campaign(repo, tmp_path, "zone")
        repo.set_flag(modes.FLAG, json.dumps({"mode": modes.ZONE, "campaigns": [led["campaign_id"],
                                                                                blind["campaign_id"]]}))
        _asked(repo, led, [1], log)
        assert _job(repo, led["campaign_id"], 1)["next_attempt_utc"] is None, "the campaign the fleet serves first runs"
        assert _job(repo, blind["campaign_id"], 1)["next_attempt_utc"], "and its queued twin waits for it"
