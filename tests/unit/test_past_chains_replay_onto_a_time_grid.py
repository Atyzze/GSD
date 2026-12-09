from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from graph_scale_dynamics.calibration import probe_groups as PG
from graph_scale_dynamics.dsl.dsl import fingerprint
from graph_scale_dynamics.research import replay_grid as R
from graph_scale_dynamics.scaleflow import one_shot as O
from graph_scale_dynamics.scaleflow.engine_door import simulate_of
from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
from tests.support.engines import require_rust_engine

ROOT = Path(__file__).resolve().parents[2]
LAW = json.loads((ROOT / "graph_scale_dynamics/resources/configs/candidate_sparse_anchor.json").read_text())


def _policy(n: int) -> dict:
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study_design as SD
    path = "tests/fixtures/a_design_of_four_starts.json"
    raw = (ROOT / path).read_bytes()
    made = dict(json.loads(raw), path=path, sha256=hashlib.sha256(raw).hexdigest())
    made.pop("starts_reading")
    spec = SD.campaign_spec(made, control.shipped_spec(), made["campaigns"][0], 0)
    return dict(one_shot_policy(spec, n, fingerprint(LAW), LAW), max_sweeps_multiplier=16)


def test_the_grid_stops_at_the_quarters_then_doubles_to_the_run_s_end():
    assert R.grid(30, 480) == [8, 15, 22, 30, 60, 120, 240, 480]
    assert R.grid(30, 30) == [8, 15, 22, 30]
    assert R.grid(4, 12) == [1, 2, 3, 4, 8, 12], "the run's own end is a stop"


@pytest.mark.parametrize(("engine", "n"), [("python", 64), ("rust", 256)])
def test_a_past_run_replayed_onto_the_grid_ends_where_it_ended_to_the_bit(engine, n):
    if engine == "rust":
        require_rust_engine()
    policy = _policy(n)
    stored = O.run_one_shot(LAW, n, 0, one_shot=policy, record_points=40, simulate=simulate_of(engine))
    final = int(stored["cumulative_sweeps"])
    replayed = R.replay(LAW, n, 0, policy, final, simulate_of(engine), record=False)
    assert [stop["sweeps"] for stop in replayed["stops"]] == R.grid(int(LAW["dynamics"]["sweeps"]), final)
    same = R.same_end(replayed["envelope"], stored)
    assert same["to_the_bit"] and same["chains"] == 5, same


def test_each_stop_records_every_registered_probe_group_under_its_hash_with_its_own_price():
    require_rust_engine()
    policy = _policy(64)
    replayed = R.replay(LAW, 64, 0, policy, int(LAW["dynamics"]["sweeps"]), simulate_of("rust"))
    fingerprints = PG.current_fingerprints()
    assert set(fingerprints) == {PG.GEOMETRY, *PG.appended_groups()} and replayed["groups"] == fingerprints
    stop = replayed["stops"][-1]
    for name, chain in stop["chains"].items():
        assert set(chain["groups"]) == set(fingerprints.values()), name
        for recorded in chain["groups"].values():
            assert recorded["cpu_seconds"] >= 0 and recorded["readings"]
            assert recorded["group"] in fingerprints
    geometry = stop["chains"]["empty"]["groups"][fingerprints[PG.GEOMETRY]]["readings"]
    assert set(geometry) == {"d_s", "d_V", "d_B", "d_w"}


def _spec_of_a_recorded_run(n: int) -> dict:
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.operations import zone_bench as B
    law = dsl.normalize(json.loads(json.dumps(LAW)))
    name = dsl.fingerprint(law)
    survey = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
    held = B.execution_of({"execution": {"sweeps_multiplier": 1, "one_shot": one_shot_policy(survey, n, name, law)},
                           "record_points": 240, "engine_version": ENGINE_VERSION})
    key = B.key_of(held)
    stored = O.run_one_shot(law, n, 0, one_shot=held["execution"]["one_shot"], record_points=240,
                            engine_contract_version=ENGINE_VERSION, simulate=simulate_of("python"))
    digests = B.digests_of(stored, n, held["execution"]["one_shot"]["work_unit"]["weights"])
    chains = [dict(digest, law=name, n=n, seed=0, replicate=0, chain=start, ran=True, source="a folder",
                   campaign_id="11", run=key) for start, digest in digests.items()]
    part = {"name": "dex_of_a_folder", "laws": {name: {"spec": law}}, "science": {"sha256": "5c" * 32},
            "zones": [{"zone": 9, "central": {"law": name}, "laws": {name: {}}}], "chains": chains,
            "executions": {key: dict(held, key=key)}}
    return json.loads(json.dumps(B.spec_of(part, zone=9)))


def test_a_dex_s_runs_are_replayed_by_the_tool_and_each_stop_is_filed_by_the_group_s_hash(tmp_path):
    from tools import record_by_replay
    require_rust_engine()
    spec = _spec_of_a_recorded_run(64)
    sweeps = spec["jobs"][0]["recorded"]["empty"]["moves"] // 64
    (tmp_path / "spec.json").write_text(json.dumps(spec))
    assert record_by_replay.main([str(tmp_path / "spec.json"), "--engine", "python", "--no-record",
                                  "--out", str(tmp_path / "alone.json")]) == 0
    alone = json.loads((tmp_path / "alone.json").read_text())
    assert alone["contract"] == R.CONTRACT and alone["groups"] == {}
    held = alone["engines"]["python"]
    assert (held["jobs"], held["replayed"], held["to_the_bit"]) == (1, 1, 1), held["results"][0]["apart"]
    assert held["results"][0]["grid"] == R.grid(30, sweeps) and held["priced"] == {}
    assert record_by_replay.main([str(tmp_path / "spec.json"), "--engine", "rust",
                                  "--out", str(tmp_path / "recorded.json")]) == 0
    found = json.loads((tmp_path / "recorded.json").read_text())
    fingerprints = PG.current_fingerprints()
    assert found["groups"] == fingerprints
    held = found["engines"]["rust"]
    assert (held["replayed"], held["to_the_bit"]) == (1, 1)
    stops = held["results"][0]["stops"]
    assert [stop["sweeps"] for stop in stops] == R.grid(30, sweeps)
    measured = 0
    for stop in stops:
        for chain in stop["chains"].values():
            if chain["ended"] is None:
                assert set(chain["groups"]) == set(fingerprints.values())
                measured += len(chain["groups"])
    assert set(held["priced"]) == set(fingerprints.values())
    assert sum(price["measured"] for price in held["priced"].values()) == measured
    assert {price["group"] for price in held["priced"].values()} == set(fingerprints)


def test_a_record_that_ended_inside_a_chunk_is_counted_apart_and_not_replayed():
    spec = _spec_of_a_recorded_run(64)
    for digest in spec["jobs"][0]["recorded"].values():
        digest["moves"] = int(digest["moves"]) + 1
    found = R.replay_spec(spec, ["python"], record=False)
    held = found["engines"]["python"]
    assert (held["jobs"], held["replayed"], held["cut"]) == (1, 0, 1)
    assert "inside a chunk" in held["results"][0]["cut"]
