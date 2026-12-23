from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
RING = {"dsl_version": 1, "init": "empty",
        "dynamics": {"beta": 0.5, "kind": "equilibrium", "locality": 0.45, "zero_temperature": True,
                     "move_mix": {"add": 0.12, "delete": 0.12, "swap": 0.76}, "sweeps": 30},
        "terms": [{"coeff": {"c0": 1.25942, "scale": "one"}, "op": "degree_anchor_abs", "params": {"k": 31}},
                  {"coeff": {"c0": 0.0244747, "scale": "one"}, "op": "degree_fourth_sum", "params": {}}]}
SEEDS = (12, 13, 14)
NEED = {"name": "healing of the law's own space", "sizes": [64, 256], "seeds": 2, "version": "test-1",
        "reads": "graph_scale_dynamics/research/own_space_screen.py::of_envelope",
        "said": "graph_scale_dynamics/research/own_space_screen.py::summary_of"}


@pytest.fixture
def folder(isolated_postgres_schema, monkeypatch, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.observability import central_held as CH
    from graph_scale_dynamics.operations import dex, focus, study_map
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    SD.start(repo, SD.design_for(ROOT, "178"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    blind = sorted((str(c["campaign_id"]) for c in repo.all_campaigns()
                    if c["spec"]["study_design"]["kind"] == "blind"), key=int)[0]
    law = study_map._insert(repo, blind, RING)
    focus.step(repo, force=True)
    repo.set_flag(dex.FLAG, json.dumps({"class_table": {"classes": [{"number": 1, "name": "C1", "centre": law}]}}))
    monkeypatch.setattr(CH, "required", lambda register=None: [dict(NEED)])
    yield repo, blind, law, tmp_path / "var" / "blobs"
    repo.close()


def _ran(repo, blind: str, law: str, n: int) -> None:
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.operations import kept_runs
    spec = kept_runs.wanted_spec(repo.campaign(blind)["spec"], law, repo.candidate(law, blind)["spec"], n)
    for seed in SEEDS:
        job = f"blind-{n}-{seed}"
        repo.insert_job(job_id=job, campaign_id=blind, candidate_id=law, kind="simulate", stage="base", n=n,
                        seed=seed, spec=dict(spec, engine_version=ENGINE_VERSION), priority=n)
        artifact = f"art-{job}"[:64].ljust(64, "0")
        repo.conn.execute("INSERT INTO artifacts(artifact_hash,size_bytes,media_type,producer_job,meta_json,created_utc) "
                          "VALUES(?,?,?,?,?,?)", (artifact, 1, "application/json", job, "{}", "2026-12-11T05:00:00Z"))
        repo.conn.execute("UPDATE jobs SET status='done', result_artifact=? WHERE job_id=?", (artifact, job))


def _central_jobs(repo, camp: str) -> list[dict]:
    return [dict(r, spec=json.loads(r["spec_json"])) for r in repo.conn.execute(
        "SELECT job_id, candidate_id, n, seed, stage, status, priority, requested_by, spec_json FROM jobs "
        "WHERE campaign_id=? ORDER BY n, seed", (camp,)).fetchall()]


def test_the_folder_puts_what_its_central_laws_owe_on_the_fleet_a_few_at_a_time_and_once(folder):
    from graph_scale_dynamics.operations import central_work as W
    from graph_scale_dynamics.operations import dex, focus
    from graph_scale_dynamics.operations.lifecycle_recovery import decided_by_no_engine
    repo, blind, law, blobs = folder
    _ran(repo, blind, law, 64)
    found = W.tick(repo, blobs, force=True)
    camp = str(focus.load(repo)["campaigns"][W.PART])
    assert W.is_central(repo.campaign(camp)["spec"]) and decided_by_no_engine(repo.campaign(camp)["spec"])
    jobs = _central_jobs(repo, camp)
    assert [(j["n"], j["seed"]) for j in jobs] == [(64, 12), (64, 13)], "the first two seeds the law ran at 64"
    source = repo.conn.execute("SELECT spec_json FROM jobs WHERE job_id='blind-64-12'").fetchone()["spec_json"]
    asked = jobs[0]["spec"]["execution"]
    assert asked[W.KEY] == {"requirement": NEED["name"], "version": "test-1", "from": "blind-64-12"}
    assert {k: v for k, v in asked.items() if k != W.KEY} == json.loads(source)["execution"], (
        "the run is the law's own run again, so it gives the same end state to the bit")
    assert jobs[0]["stage"].startswith("central_healing_of_the_law_s_own_space_test_1_n64"), (
        "1070: a central job is keyed by its requirement and version, so two on one seed are two jobs")
    assert jobs[0]["requested_by"] == W.BY and jobs[0]["priority"] == 64
    assert found["owed"] == 2 and found["waits"] == 1 and found["waiting"][0]["n"] == 256, "256 waits on its runs"
    assert W.said(repo)["campaign"] == camp and len(found["queued_now"]) == 2
    again = W.tick(repo, blobs, force=True)
    assert len(_central_jobs(repo, camp)) == 2 and again["under_way"] == 2 and not again["queued_now"], "asked once"
    assert camp not in dex.study_campaigns(repo, str(focus.load(repo)["study"])), (
        "its runs are replays: the dex reads them in its central section, never as runs")


def test_a_reading_held_owes_nothing_and_a_new_version_owes_it_again(folder, monkeypatch):
    from graph_scale_dynamics.artifact_store import central_store as CS
    from graph_scale_dynamics.observability import central_held as CH
    from graph_scale_dynamics.operations import central_work as W
    from graph_scale_dynamics.operations import focus
    repo, blind, law, blobs = folder
    _ran(repo, blind, law, 64)
    store = CS.CentralStore(CS.root_of(blobs))
    for seed in (12, 13):
        store.put(NEED["name"], NEED["version"], law, 64, seed, "empty", [])
    found = W.tick(repo, blobs, force=True)
    assert found["owed"] == 0 and not found["queued_now"] and found["campaign"] is None, (
        "nothing owed at 64, 256 waits on its runs: no campaign is made")
    monkeypatch.setattr(CH, "required", lambda register=None: [dict(NEED, version="test-2")])
    again = W.tick(repo, blobs, force=True)
    camp = str(focus.load(repo)["campaigns"][W.PART])
    assert [(one["n"], one["seed"], one["outdated"]) for one in again["queued_now"]] == [(64, 12, True), (64, 13, True)]
    assert all(j["spec"]["execution"][W.KEY]["version"] == "test-2" for j in _central_jobs(repo, camp))


def test_the_study_bundle_leaves_the_central_readings_out_and_says_why(folder, monkeypatch, tmp_path):
    from graph_scale_dynamics.operations import central_work as W
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.reporting import study_bundle
    from tools import read_bundle
    repo, blind, law, blobs = folder
    _ran(repo, blind, law, 64)
    W.tick(repo, blobs, force=True)
    camp = str(focus.load(repo)["campaigns"][W.PART])
    monkeypatch.setattr(study_bundle, "_tables", lambda *a, **k: {})
    var = tmp_path / "var"
    entry = study_bundle.build(var, repo)
    said = json.loads((read_bundle.unpacked(study_bundle.bundles_dir(var / "reports") / entry["filename"], tmp_path / "x") / "study.json").read_text())
    held = [row["campaign_id"] for row in said["campaigns"]]
    assert blind in held and camp not in held
    assert [(row["campaign_id"], row["why"][:26]) for row in said["left_out"]] == [(camp, "the central laws' readings")]
