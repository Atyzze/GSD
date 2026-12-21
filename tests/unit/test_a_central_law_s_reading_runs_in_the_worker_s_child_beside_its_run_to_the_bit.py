from __future__ import annotations

import json
from pathlib import Path

import pytest

from graph_scale_dynamics.artifact_store import central_store as CS
from graph_scale_dynamics.observability import central_held as CH
from graph_scale_dynamics.operations import central_work as W

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = ROOT / "graph_scale_dynamics" / "resources" / "configs"
N, SEED, START = 64, 3, "empty"
NEED = {"name": "healing of the law's own space", "sizes": [N], "seeds": 1, "version": "test-1",
        "from": "its end state", "reads": "graph_scale_dynamics/research/own_space_screen.py::of_envelope",
        "said": "graph_scale_dynamics/research/own_space_screen.py::summary_of"}


def _law() -> dict:
    return json.loads((CONFIGS / "candidate_sparse_anchor.json").read_text())


def _policy() -> dict:
    from graph_scale_dynamics.scheduling.job_creation import of_one_start, one_shot_policy
    campaign = json.loads((ROOT / "tests/fixtures/campaign_5rung_sparse_survey.json").read_text())
    return dict(of_one_start(one_shot_policy(campaign), START), work_budget=10 ** 15, max_sweeps_multiplier=4, mean_degree_cap=16.0)


def _job(blobs: Path, *, central: bool, expect: dict | None = None) -> dict:
    from graph_scale_dynamics.domain.version import ROOT as PKG_ROOT, environment_fingerprint, source_fingerprint
    from graph_scale_dynamics.dsl.dsl import fingerprint
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    law = _law()
    execution = {"sweeps_multiplier": 1, "one_shot": _policy(), "engine": "python"}
    if central:
        execution[W.KEY] = {"requirement": NEED["name"], "version": NEED["version"], "from": "d" * 64,
                            **({"expect": expect} if expect else {})}
    job = {"job_id": ("e" if central else "f") * 64, "candidate_spec": law, "candidate_id": fingerprint(law), "n": N,
           "seed": SEED, "start": START, "record_points": 60, "engine_version": ENGINE_VERSION, "publish_blob_root": str(blobs),
           "execution_provenance": {"source_fingerprint": source_fingerprint(PKG_ROOT),
                                    "environment_fingerprint": environment_fingerprint(), "build_number": 1059,
                                    "lease_generation": 1, "worker_owner": "test"},
           "execution": execution}
    return dict(job, **W.store_of(blobs, job))


def _run_child(tmp: Path, job: dict) -> dict:
    from graph_scale_dynamics.services.worker import child
    job_file, out_file = tmp / "job.json", tmp / "out.json"
    job_file.write_text(json.dumps(job))
    assert child._run([str(job_file), str(out_file)]) == 0
    return json.loads(out_file.read_text())


def test_the_child_reads_what_the_register_asks_on_its_own_run_and_keeps_it_once(tmp_path, monkeypatch):
    monkeypatch.setattr(CH, "required", lambda register=None: [dict(NEED)])
    blobs = tmp_path / "var" / "blobs"
    job = _job(blobs, central=True, expect={"empty": "0" * 64})
    assert job["central_store"] == {"root": str(CS.root_of(blobs))}
    manifest = _run_child(tmp_path, job)
    said = manifest["central"]
    assert said["new"] and said["requirement"] == NEED["name"] and said["version"] == NEED["version"], said
    assert said["reproduced"] is False and "empty" in said["apart"], "a replay apart from the study's run is said"
    store = CS.CentralStore(CS.root_of(blobs))
    reading = store.get(NEED["name"], NEED["version"], job["candidate_id"], N, SEED, START)
    assert reading["job_id"] == job["job_id"] and reading["source"] == "d" * 64 and reading["engine"] == "python"
    assert [r["start"] for r in reading["records"]] == [START] and said["starts"] == 1
    healed = [r for r in reading["records"] if not r.get("left")]
    assert all(r["probes_at"] == 2500 and set(r["damages"]) == {"scattered_256", "scattered_16", "local_256",
                                                                 "local_16"} for r in healed)
    assert store.held(NEED["name"], job["candidate_id"]) == {CS.slug(NEED["version"]): {N: {START: [SEED]}}}


def test_the_run_beside_the_reading_is_the_run_without_it_to_the_bit(tmp_path, monkeypatch):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.artifact_store.chain_record import read_record
    monkeypatch.setattr(CH, "required", lambda register=None: [dict(NEED)])
    blobs = tmp_path / "var" / "blobs"
    (tmp_path / "one").mkdir()
    (tmp_path / "two").mkdir()
    two = _run_child(tmp_path / "two", _job(blobs, central=False))
    recorded = {chain["start"]: chain["graph"]["sha256"]
                for chain in read_record(BlobStore.reader(blobs), two["record_digest"])["chains"]}
    job = _job(blobs, central=True, expect=recorded)
    one = _run_child(tmp_path / "one", job)
    assert "central" not in two and one["central"]["new"]
    again = {chain["start"]: chain["graph"]["sha256"]
             for chain in read_record(BlobStore.reader(blobs), one["record_digest"])["chains"]}
    assert again == recorded and recorded, "the reading asked of a run changes nothing of the run"
    assert one["central"]["reproduced"] is True and one["central"]["apart"] == []
    kept = CS.CentralStore(CS.root_of(blobs)).get(NEED["name"], NEED["version"], job["candidate_id"], N, SEED, START)
    assert kept["reproduced"] is True and kept["graphs"] == recorded


def test_a_reading_that_fails_never_fails_the_run(tmp_path, monkeypatch):
    monkeypatch.setattr(CH, "required", lambda register=None: [])
    blobs = tmp_path / "var" / "blobs"
    manifest = _run_child(tmp_path, _job(blobs, central=True))
    assert "refused" in manifest["central"], manifest["central"]

    def broken(*_args, **_kwargs):
        raise OSError("the disk is away")
    monkeypatch.setattr(CH, "required", lambda register=None: [dict(NEED)])
    monkeypatch.setattr(CS.CentralStore, "put", broken)
    (tmp_path / "again").mkdir()
    manifest = _run_child(tmp_path / "again", _job(blobs, central=True))
    assert manifest["central"]["error"].startswith("OSError")


def test_a_job_asks_for_the_store_only_when_its_execution_names_a_reading(tmp_path):
    assert W.store_of(tmp_path / "blobs", {"spec": {"execution": {}}}) == {}
    assert W.store_of(tmp_path / "blobs", {"spec": {"execution": {W.KEY: {"requirement": "x"}}}}) == {
        "central_store": {"root": str(tmp_path / CS.FOLDER)}}


@pytest.mark.parametrize("part, central", [("C", True), ("P", False), ("V", False), (None, False)])
def test_the_central_campaign_is_known_by_its_part(part, central):
    spec = {"study_design": {"kind": "focus", "focus": {"part": part}}}
    from graph_scale_dynamics.operations.lifecycle_recovery import decided_by_no_engine
    from graph_scale_dynamics.scheduling import work_groups
    assert W.is_central(spec) is central
    assert decided_by_no_engine(spec) is (part in ("C", "P", "V"))
    tier = work_groups.tier_of({"design_kind": "focus", "focus_part": part})
    assert (tier == work_groups.DEX_TIER) is (part in ("C", "V"))
    assert "IN ('V','C') THEN 2" in work_groups.TIER_SQL
