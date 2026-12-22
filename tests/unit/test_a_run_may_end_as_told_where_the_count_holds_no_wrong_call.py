from __future__ import annotations

import json
from pathlib import Path

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.operations import told_ahead
from graph_scale_dynamics.research import run_forecast as RF
from graph_scale_dynamics.scheduling import run_length_floor, told_ends
from graph_scale_dynamics.services.worker import main as worker
from tests.unit.test_the_course_of_a_run_is_read_at_each_chunk_s_end import _job


def _law(zero: bool = True) -> dict:
    return dsl.normalize({"dsl_version": 1, "init": "empty", "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 1.0, "scale": "one"}}],
                          "dynamics": {"kind": "equilibrium", "beta": 1.0, "zero_temperature": zero, "sweeps": 6, "move_mix": {"add": 0.35, "delete": 0.35, "swap": 0.3}}})


def _look(sweeps, edges=8192, kept=10, cycle_rank=4097, giant=1.0) -> dict:
    return {"sweeps": sweeps, "edges": edges, "kept": kept, "cycle_rank": cycle_rank, "giant": giant}


def test_a_run_may_end_where_it_is_twice_the_told_settling_and_its_own_looks_over_a_fourfold_agree():
    looks = [_look(30, 9000), _look(60), _look(120), _look(240), _look(480)]
    assert RF.end_of(looks, 240.0, 4096) == looks[3], "from 60 to 240 its graph stood still, and 240 is long enough"
    assert RF.end_of(looks, 60.0, 4096) == looks[3], "at 120 the look at 30 still counts, and it differed"
    assert RF.end_of(looks, 960.0, 4096) is None and RF.end_of(looks, None, 4096) is None
    assert not RF.may_end([_look(480), _look(960)], 480.0, 4096), "its first look was not yet a quarter of its length"
    assert RF.end_told({"settled": 120}, _law()) == 240.0 and RF.end_told({"settled": None}, _law()) is None
    assert RF.end_told({"settled": 120}, _law(zero=False)) is None, "at a finite temperature a run's length is its certificate's to say"


def _row(looks, *, n=4096, seed=1, law="a", began="2026-12-22T02:00:00Z", at="2026-12-22T03:00:00Z", **more) -> dict:
    last = looks[-1]
    return dict({"candidate_id": law, "start": "square", "n": n, "seed": seed, "at": at, "began": began, "moves": last["sweeps"] * n, "moves_a_node": float(last["sweeps"]),
                 "accepted_moves": 5, "certified": True, "seconds": 100.0, "edges": last["edges"], "multiplier": 1, "looks": looks, "settled": 60}, **more)


def test_every_run_that_went_on_is_counted_by_whether_it_could_have_ended():
    before = [_row([_look(60), _look(480)], n=1024, at="2026-12-22T01:00:00Z")]
    steady = _row([_look(30), _look(60), _look(120), _look(240), _look(480)])
    late = _row([_look(30), _look(60), _look(120), _look(240), _look(480, edges=7000)], seed=2)
    found = told_ahead.compared([steady, late], {"a": _law()}.get, lambda *_which: before)
    assert found["ends"]["4096"] == {"runs": 2, "short": 2, "wrong": 1, "spared_seconds": 150.0, "seconds": 200.0}, "ended at 120 of 480, each would have spared three quarters"
    assert found["late"][0]["seed"] == 2 and found["late"][0]["end"]["edges"] == 8192 and found["late"][0]["last"]["edges"] == 7000
    assert found["ends_said"].endswith("the graph of 1 of them changed after")
    warm = told_ahead.compared([steady], {"a": _law(zero=False)}.get, lambda *_which: before)
    assert warm["ends"] == {} and warm["ends_said"] == "no run at zero temperature has a settling told yet"


def test_the_rule_is_trusted_only_after_a_thousand_and_with_no_wrong_call_at_any_size():
    def count(**sizes):
        return {"ends": {n.strip("n"): {"short": short, "wrong": wrong} for n, (short, wrong) in sizes.items()}}
    assert told_ahead.trusted(count(n4096=(900, 0), n16384=(100, 0)), 16384)
    assert not told_ahead.trusted(count(n4096=(900, 0), n16384=(99, 0)), 16384), "a thousand in all"
    assert not told_ahead.trusted(count(n4096=(2000, 0), n16384=(99, 0)), 16384) and told_ahead.trusted(count(n4096=(2000, 0), n16384=(99, 0)), 4096), "and a hundred here"
    assert not told_ahead.trusted(count(n4096=(5000, 1), n16384=(500, 0)), 16384), "one wrong call anywhere ends it"
    assert not told_ahead.trusted(told_ahead.fresh(), 4096)


def test_a_job_is_told_its_end_only_where_its_design_asks_and_one_in_ten_goes_on(monkeypatch):
    kept = dict(told_ahead.fresh(), ends={"4096": {"short": 1000, "wrong": 0}})
    monkeypatch.setattr(told_ahead, "kept", lambda _repo: kept)
    monkeypatch.setattr(told_ahead, "ended_of_laws", lambda _repo, laws: {("a", "square"): [_row([_look(60), _look(480)], n=1024)]} if laws == {"a"} else {})

    def job(number: int, asks=True, n=4096) -> dict:
        return {"job_id": f"job-{number}", "candidate_id": "a", "start": "square", "n": n, "spec": {"candidate_spec": _law(), "execution": {"one_shot": {told_ends.KEY: True} if asks else {}}}}
    told = [told_ends.told_for(None, job(number)) for number in range(400)]
    assert set(told) == {120.0, None} and 20 <= told.count(None) <= 60, "about one in ten goes on, as the check"
    assert all((told_ends.told_for(None, job(number)) is None) == told_ends.checked(f"job-{number}") for number in range(40)), "the same ones each time they are asked"
    free = next(number for number in range(40) if not told_ends.checked(f"job-{number}"))
    assert told_ends.told_for(None, job(free, asks=False)) is None and told_ends.told_for(None, job(free, n=16384)) is None
    assert told_ends.of_policy({"limits": {told_ends.KEY: True}}) == {told_ends.KEY: True} and told_ends.of_policy({}) == {}
    assert told_ends.problems({told_ends.KEY: 1}) == ["limits.runs_end_as_told is true or false"] and told_ends.problems({}) == []


@pytest.mark.parametrize("told", [48.0, None, 1e9])
def test_a_run_in_the_worker_s_child_ends_as_told_and_else_goes_on_to_the_length_of_its_smaller_sizes(tmp_path, monkeypatch, told):
    from graph_scale_dynamics.observability import course
    from graph_scale_dynamics.services.worker import child
    monkeypatch.setattr(course, "SETTLED_SHARE", 0.5)
    job = _job(tmp_path / "blobs", "square")
    job.update(candidate_spec=_law(), candidate_id=dsl.fingerprint(_law()))
    job["execution"]["one_shot"].update({told_ends.KEY: True, run_length_floor.KEY: 64, "max_sweeps_multiplier": 64, "work_budget": 10 ** 15})
    monkeypatch.setattr(run_length_floor, "keep", lambda _repo, _job, file: run_length_floor.write(run_length_floor.file_for(file), {"floor": 64, "waiting": 0}) or {"floor": 64, "waiting": 0})
    monkeypatch.setattr(told_ends, "told_for", lambda _repo, _job: told)
    path = tmp_path / "job.json"
    path.write_text(json.dumps(job))
    assert worker.keep_the_floor(None, job, path) is True
    monkeypatch.setattr(child, "publish_envelope_artifacts", lambda _store, envelope, **_more: {"ended": envelope["rung_terminal"], "course": envelope["course"]})
    assert child._run([str(path), str(tmp_path / "out.json")]) == 0
    out = json.loads(Path(tmp_path / "out.json").read_text())
    sweeps = [point["sweeps"] for point in out["course"]["points"]]
    assert sweeps == sorted(set(sweeps)) and out["ended"]["reason"] == "completed"
    assert sweeps[-1] == (48 if told == 48.0 else 64 * 6), "eight times the shortest, where its last fourfold agreed; else as long as its smaller sizes ran"
