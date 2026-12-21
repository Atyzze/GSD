from __future__ import annotations

import gzip
import json
from pathlib import Path

import pytest

from graph_scale_dynamics.observability import course as C

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = ROOT / "graph_scale_dynamics" / "resources" / "configs"
N, SEED = 256, 5


def _torus(side: int) -> list[tuple[int, int]]:
    return ([(r * side + c, r * side + (c + 1) % side) for r in range(side) for c in range(side)]
            + [(r * side + c, ((r + 1) % side) * side + c) for r in range(side) for c in range(side)])


def test_a_point_reads_the_cheap_metrics_of_every_start_s_graph(monkeypatch):
    found = C.metrics_of(1024, _torus(32))
    assert found == {"edges": 2048, "max_degree": 4, "components": 1, "giant": 1.0, "cycle_rank": 1025,
                     "diameter_lower": 32, "diameter_upper": found["diameter_upper"], "assortativity": None,
                     "giant_leaves": 0, "giant_max_degree": 4}
    assert found["diameter_upper"] >= 32
    from graph_scale_dynamics.measurements.structure_census import census
    whole = census(1024, _torus(32))
    assert found["cycle_rank"] == whole["largest_component"]["cycle_rank"]
    assert found["diameter_upper"] == whole["largest_component"]["diameter"]["upper_bound"], "the census's own sweep"
    monkeypatch.setattr(C, "DIAMETER_UP_TO", 512)
    assert "diameter_lower" not in C.metrics_of(1024, _torus(32)), "past its size, no diameter"
    monkeypatch.setattr(C, "CENSUS_UP_TO", 512)
    assert C.metrics_of(1024, _torus(32)) == {"edges": 2048}, "past its size, the edges alone, read for nothing"
    monkeypatch.undo()
    assert C.metrics_of(8, []) == {"edges": 0, "max_degree": 0, "components": 8, "giant": 0.125, "cycle_rank": 0,
                                   "diameter_lower": 0, "diameter_upper": 0, "assortativity": None,
                                   "giant_leaves": 0, "giant_max_degree": 0}


def test_a_chunk_s_end_is_a_point_and_a_save_inside_a_chunk_is_none():
    checkpoint = {"cumulative_sweeps": 60, "cumulative_moves": 6000,
                  "chains": [{"start": "empty", "edge_list": [(0, 1), (1, 2)]}, {"start": "square", "edge_list": []},
                             {"start": "given", "edge_list": []}]}
    state = {"checkpoint": checkpoint, "history": [{"work_units": 10}, {"work_units": 30}]}
    found = C.at_the_chunk(state, 4)
    assert (found["sweeps"], found["moves"], found["units"]) == (60, 6000, 30)
    assert found["chains"]["empty"]["edges"] == 2 and sorted(found["chains"]) == ["empty", "given", "square"], (
        "every start's course, from 1107")
    assert C.at_the_chunk(dict(state, in_chunk=True), 4) is None
    assert C.at_the_chunk({"history": []}, 4) is None
    whole = C.course_of([found], dict(found, seconds=0.0))
    assert whole["contract"] == C.CONTRACT and len(whole["points"]) == 1, "the end at a chunk's end is one point"
    assert len(C.course_of([found], dict(found, sweeps=120))["points"]) == 2
    assert C.at_the_end({"rung_terminal": {}}) is None


def test_the_bundle_carries_a_chain_s_course_from_its_size_on():
    point = {"sweeps": 60, "units": 5, "chains": {"empty": {"edges": 3}, "square": {"edges": 8}}}
    compact = {"n": C.IN_THE_BUNDLE_FROM, "course": {"points": [point, dict(point, sweeps=120)]}}
    assert C.of_chain(compact, "empty") == [{"sweeps": 60, "units": 5, "edges": 3},
                                            {"sweeps": 120, "units": 5, "edges": 3}]
    assert C.of_chain(dict(compact, n=1024), "empty") is None
    assert C.of_chain(compact, "fcc") is None and C.of_chain({"n": 8192}, "empty") is None


def _law() -> dict:
    return json.loads((CONFIGS / "candidate_sparse_anchor.json").read_text())


def _policy(law: dict) -> dict:
    from graph_scale_dynamics.dsl.dsl import fingerprint
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    from tests.support import designs
    design = designs.a_design()
    return one_shot_policy(SD.campaign_spec(design, control.shipped_spec(), design["campaigns"][0], 0), N,
                           fingerprint(law), law)


def _job(blobs: Path, start: str = "empty") -> dict:
    from graph_scale_dynamics.domain.version import ROOT as PKG_ROOT, environment_fingerprint, source_fingerprint
    from graph_scale_dynamics.dsl.dsl import fingerprint
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.scheduling.job_creation import of_one_start
    law = _law()
    return {"job_id": "d" * 64, "candidate_spec": law, "candidate_id": fingerprint(law), "n": N, "seed": SEED, "start": start,
            "record_points": 60, "engine_version": ENGINE_VERSION, "publish_blob_root": str(blobs),
            "execution_provenance": {"source_fingerprint": source_fingerprint(PKG_ROOT),
                                     "environment_fingerprint": environment_fingerprint(), "build_number": 1053,
                                     "lease_generation": 1, "worker_owner": "test"},
            "execution": {"sweeps_multiplier": 1, "one_shot": of_one_start(_policy(law), start), "engine": "python"}}


@pytest.mark.parametrize("start", ["empty", "given", "square"])
def test_the_child_reads_the_course_and_the_run_s_bytes_are_the_run_without_it(tmp_path, start):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.artifact_store.chain_record import read_record
    from graph_scale_dynamics.operations import graph_keep as G
    from graph_scale_dynamics.operations import zone_bench as B
    from graph_scale_dynamics.services.worker import child
    job = _job(tmp_path / "var" / "blobs", start)
    (tmp_path / "job.json").write_text(json.dumps(job))
    assert child._run([str(tmp_path / "job.json"), str(tmp_path / "out.json")]) == 0
    manifest = json.loads((tmp_path / "out.json").read_text())
    store = BlobStore.reader(tmp_path / "var" / "blobs")
    compact = store.get_json(manifest["compact_digest"])
    points = compact["course"]["points"]
    assert len(points) >= 2 and [p["sweeps"] for p in points] == sorted(p["sweeps"] for p in points)
    record = read_record(store, manifest["record_digest"])
    finals = {chain["start"]: chain["graph"]["edges"] for chain in record["chains"]}
    assert sorted(finals) == [start] and all(sorted(p["chains"]) == [start] for p in points), "at every chunk's end"
    assert {start: found["edges"] for start, found in points[-1]["chains"].items()} == finals
    alone = B.run_again(job["candidate_spec"], B.execution_of(job), N, SEED, "python")
    assert {chain["start"]: chain["graph"]["sha256"] for chain in record["chains"]} == G.digests_of(alone), (
        "the course reads the run; it does not change it")
    from graph_scale_dynamics.reporting import study_tables as T
    assert T.course_of_chain(compact, start) is None, "below 4,096 the bundle leaves it in the folder"


def test_a_resumed_run_keeps_the_course_it_had_read(tmp_path, monkeypatch):
    from graph_scale_dynamics.artifact_store import resume_state as R
    from graph_scale_dynamics.scaleflow.one_shot import RESUME_CONTRACT
    from graph_scale_dynamics.services.worker import child
    seen: list[dict] = []
    checkpoint = {"cumulative_sweeps": 30, "chains": [{"start": "empty", "edge_list": [(0, 1)]}]}

    def fake_run_one_shot(*_args, **kwargs):
        seen.append(kwargs)
        if kwargs["resume"] is None:
            kwargs["on_chunk"]({"contract": RESUME_CONTRACT, "checkpoint": checkpoint, "multiplier": 2,
                                "consecutive": 0, "history": [{"work_units": 7}], "seconds_spent": 30.0,
                                "attempts": 1})
            raise child.StopRequested("stopped")
        return {"n": 4, "rung_terminal": {"reason": "completed"}, "sampling_checkpoints": [{"work_units": 20}],
                "sampling_checkpoint": dict(checkpoint, cumulative_sweeps=60)}

    monkeypatch.setattr(child, "run_one_shot", fake_run_one_shot)
    monkeypatch.setattr(child, "RUN_ENGINE", {})
    monkeypatch.setattr(child, "publish_envelope_artifacts", lambda _store, envelope, **_k: {"course": envelope["course"]})
    job = dict(_job(tmp_path / "blobs"), n=4, resume_root=str(tmp_path / "ram"))
    (tmp_path / "job.json").write_text(json.dumps(job))
    assert child._run([str(tmp_path / "job.json"), str(tmp_path / "out.json")]) == child.STOPPED_EXIT_CODE
    with gzip.open(R.resume_path(tmp_path / "ram", job["job_id"]), "rt") as handle:
        saved = json.load(handle)
    assert [p["sweeps"] for p in saved["course"]] == [30]
    assert child._run([str(tmp_path / "job.json"), str(tmp_path / "out.json")]) == 0
    assert [p["sweeps"] for p in seen[-1]["resume"]["course"]] == [30]
    out = json.loads((tmp_path / "out.json").read_text())
    assert [p["sweeps"] for p in out["course"]["points"]] == [30, 60] and out["course"]["points"][0]["units"] == 7


@pytest.mark.parametrize("n", [64, 4096])
def test_the_compact_evidence_carries_the_course(n):
    from graph_scale_dynamics.artifact_store.retention import compact_payload
    course = {"contract": C.CONTRACT, "points": [{"sweeps": 30, "chains": {"empty": {"edges": 1}}}], "seconds": 0.1}
    compact = compact_payload({"n": n, "course": course, "sampling_checkpoints": []}, {})
    assert compact["course"] == course


def test_a_run_resumed_from_a_state_that_carries_its_course_ends_on_the_same_bytes():
    from graph_scale_dynamics.operations.graph_keep import digests_of
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    campaign = json.loads((ROOT / "tests/fixtures/campaign_5rung_sparse_survey.json").read_text())
    policy = dict(one_shot_policy(campaign), work_budget=10 ** 15, max_sweeps_multiplier=8, mean_degree_cap=16.0)
    states: list[dict] = []

    def run(**kwargs):
        return run_one_shot(_law(), 96, 3, one_shot=policy, initial_multiplier=1, record_points=60,
                            simulate=simulate_of("python"), **kwargs)
    whole = run(on_chunk=states.append)
    assert states, "the case needs a chunk to resume from"
    again = run(resume=dict(states[0], course=[C.at_the_chunk(states[0], 96)]))
    assert digests_of(again) == digests_of(whole)
