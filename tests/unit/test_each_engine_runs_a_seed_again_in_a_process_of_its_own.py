from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path

import pytest

from graph_scale_dynamics.services.worker import engine_race as Race
from graph_scale_dynamics.services.worker import engine_registry as R
from graph_scale_dynamics.services.worker import random_sources

ROOT = Path(__file__).resolve().parents[2]
LAW = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 1.0, "kind": "equilibrium", "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}, "sweeps": 30},
       "terms": [{"coeff": {"c0": 0.5, "scale": "one"}, "op": "degree_anchor", "params": {"k": 6}},
                 {"coeff": {"c0": -0.3, "scale": "one"}, "op": "triangle_count", "params": {}}]}


def _seed_of(seed: int = 7, n: int = 64):
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    from graph_scale_dynamics.scheduling.job_creation import of_one_start, one_shot_policy
    spec = dsl.normalize(json.loads(json.dumps(LAW)))
    survey = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
    policy = of_one_start(one_shot_policy(survey, n, dsl.fingerprint(spec), spec), "empty")

    def run(simulate):
        return run_one_shot(spec, n, seed, one_shot=policy, initial_multiplier=1, record_points=60,
                            engine_contract_version=ENGINE_VERSION, simulate=simulate)
    return run


def test_every_engine_makes_the_seed_s_graph_to_the_bit_and_its_time_and_memory_are_its_own():
    from tests.support.engines import require_rust_engine
    require_rust_engine()
    run = _seed_of()
    envelope = run(R.simulate_of("rust"))
    names = [name for name in ("python", "rust", "c", "base_asm", "vector") if R.available_engines()[name]["available"]]
    found = Race.race({"bench": 3, "engines": names}, envelope, run, key="a law|64|empty")
    assert set(found["order"]) == set(names) == set(found["engines"]) and found["bench"] == 3
    for name, one in found["engines"].items():
        assert one["same"] is True and one["cpu_seconds"] > 0 and one["wall_seconds"] > 0, (name, one)
        assert one["peak_rss_bytes"] >= one["resident_before_bytes"] > 0 and "digest" not in one
    assert found["engines"]["python"]["cpu_seconds"] > found["engines"]["rust"]["cpu_seconds"]
    assert found["seconds"] >= sum(one["wall_seconds"] for one in found["engines"].values())


def test_what_the_race_holds_in_memory_is_not_what_the_seed_is_recorded_to_have_held(tmp_path, monkeypatch):
    from graph_scale_dynamics.services.worker import main as W
    held = iter([{"rss_bytes": 40, "pss_bytes": 30, "uss_bytes": 20}, {"rss_bytes": 900, "pss_bytes": 800, "uss_bytes": 700}])
    monkeypatch.setattr(W, "_process_resources", lambda _pid: next(held))
    begun, peaks = Race.begun_file(tmp_path / "job.json"), {}
    assert W._looked_at(1, peaks, begun)["rss_bytes"] == 40
    Race.race({"bench": 1, "engines": ["python"]}, {"chains": []}, lambda _simulate: {"chains": []}, key="k", begun=begun)
    assert begun.exists() and W._looked_at(1, peaks, begun)["rss_bytes"] == 900, "what the host holds now is still seen"
    assert (peaks["rss_bytes"], peaks["pss_bytes"], peaks["uss_bytes"]) == (40, 30, 20)


def test_a_chain_one_move_apart_is_not_the_same_and_its_seconds_do_not_count():
    envelope = {"chains": [{"start": "empty", "seconds": 1.0, "final": {"edge_count": 4}, "accounting": {"moves": 9}}]}
    slower = {"chains": [dict(envelope["chains"][0], seconds=55.0)]}
    apart = {"chains": [dict(envelope["chains"][0], accounting={"moves": 10})]}
    assert Race.digest_of(envelope) == Race.digest_of(slower) != Race.digest_of(apart)
    found = Race.race({"bench": 1, "engines": ["python"]}, envelope, lambda _simulate: apart, key="k")
    assert found["engines"]["python"]["same"] is False


def test_an_engine_that_fails_or_does_not_draw_from_a_seed_s_source_is_said_and_the_others_run_on():
    envelope = {"chains": []}
    calls = []

    def run(_simulate):
        calls.append(os.getpid())
        os.abort() if os.getpid() != here else None
        return envelope
    here = os.getpid()
    found = Race.race({"bench": 1, "engines": ["python", "no such engine"]}, envelope, run, key="k")
    assert found["engines"]["python"] == {"error": "the engine's process ended with no answer"} and calls == []
    assert "no such engine" in found["engines"]["no such engine"]["error"]
    if R.available_engines()["c"]["available"]:
        real = _seed_of(random_sources.first_seed(random_sources.PHILOX))
        assert "is one of philox4x32-10's, and the c engine draws from mt19937 only" in Race.race({"bench": 1, "engines": ["c"]}, envelope, real, key="k")["engines"]["c"]["outside"]


def test_a_stop_asked_ends_the_race_at_once_and_leaves_no_process(tmp_path):
    stop, child = tmp_path / "stop", tmp_path / "pid"

    def run(_simulate):
        child.write_text(str(os.getpid()))
        time.sleep(60)
    threading.Timer(0.5, stop.write_text, args=("now",)).start()
    began = time.monotonic()
    found = Race.race({"bench": 1, "engines": ["python", "c"]}, {"chains": []}, run, key="k", stop_file=str(stop))
    assert time.monotonic() - began < 10
    assert [one.get("stopped") for one in found["engines"].values()] == [True, True]
    with pytest.raises(ProcessLookupError):
        os.kill(int(child.read_text()), 0)


def test_the_order_turns_from_run_to_run():
    names = ["python", "rust", "c", "vector"]
    firsts = {Race.order_of(names, f"law {i}|64|empty")[0] for i in range(64)}
    assert firsts == set(names) and sorted(Race.order_of(names, "x")) == sorted(names)
    assert Race.order_of(names, "x") == Race.order_of(names, "x")


def test_a_floor_read_while_the_seed_ran_is_answered_the_same_again():
    asked = iter([{"floor": 2}, {"floor": 8, "waiting": 1}, {"floor": 8}])
    answers = Race.Answers(lambda: next(asked))
    given = [answers(), answers(), answers()]
    again = answers.again(resumed=False)
    assert [again(), again(), again(), again()] == [*given, None]
    assert answers.again(resumed=True)() == {"floor": 8}


def test_an_appended_engine_moves_no_other_engine_s_resume_hash():
    others = {R.engine_sources_digest(name) for name in (None, "python", "rust", "c")}
    assert len(others) == 1 and not {R.engine_sources_digest(name) for name in ("vector", "base_asm")} & others
    job = {"candidate_spec": LAW, "n": 64, "seed": 1, "execution": {}}
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.services.worker.branch import execution_spec_hash_of
    job["candidate_spec"] = dsl.normalize(json.loads(json.dumps(LAW)))
    plain = execution_spec_hash_of(job)
    raced = dict(job, execution={Race.KEY: {"bench": 1, "engines": ["python"]}})
    assert plain == execution_spec_hash_of(raced) == execution_spec_hash_of(dict(job, execution={"engine": "c"}))
    assert plain != execution_spec_hash_of(dict(job, execution={"engine": "vector"}))
