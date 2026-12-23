from __future__ import annotations

import subprocess

import pytest

from graph_scale_dynamics.dsl.dsl import OPERATORS, validate
from graph_scale_dynamics.scheduling import fleet_engine
from graph_scale_dynamics.services.worker import engine_registry as R
from graph_scale_dynamics.services.worker import engine_trial as T


class Folder:
    def __init__(self, *asked):
        self.asked = asked

    def active_campaigns(self):
        return [{"spec": {"limits": {} if name is None else {fleet_engine.KEY: name}}} for name in self.asked]


@pytest.fixture(autouse=True)
def _nothing_asked_on_the_start(monkeypatch):
    monkeypatch.delenv(R.ENGINE_ENV, raising=False)
    monkeypatch.setattr(R, "available_engines", lambda: {name: {"available": True, "fingerprint": name} for name in R.ENGINES})


def _same(name, known):
    return {"same": True, "runs": 56, "seconds": 4.0, "engine": name, "beside": known}


def test_a_study_that_names_none_runs_on_rust_and_nothing_is_tried():
    def never(*_asked):
        raise AssertionError("tried")
    assert fleet_engine.choose(Folder(None), tried=never) == {"engine": "rust", "said": None} and fleet_engine.choose(Folder(), tried=never)["engine"] == "rust"
    assert fleet_engine.choose(Folder("rust"), tried=never)["engine"] == "rust"


def test_the_engine_a_study_names_runs_it_once_it_made_rust_s_runs_here():
    found = fleet_engine.choose(Folder(None, "vector"), tried=_same)
    assert found["engine"] == "vector" and "made 56 runs here the same as rust" in found["said"]


@pytest.mark.parametrize("trial, why", [({"same": False, "runs": 56, "apart": ["square_count at N=256"]}, "1 of 56 runs came out otherwise (square_count at N=256)"),
                                        ({"same": False, "why": "its process ended with -4: "}, "its process ended with -4")])
def test_an_engine_that_did_not_make_them_leaves_the_study_on_rust_and_says_so(trial, why):
    found = fleet_engine.choose(Folder("vector"), tried=lambda *_asked: trial)
    assert found["engine"] == "rust" and why in found["said"] and "Every run is made by rust" in found["said"]


def test_a_processor_that_lacks_the_instructions_runs_the_study_on_rust(monkeypatch):
    monkeypatch.setattr(R, "available_engines", lambda: {name: {"available": name != "vector", "fingerprint": name} for name in R.ENGINES})
    found = fleet_engine.choose(Folder("vector"), tried=_same)
    assert found["engine"] == "rust" and "cannot make" in found["said"]


def test_an_engine_asked_for_on_the_start_goes_before_the_study_s(monkeypatch):
    monkeypatch.setenv(R.ENGINE_ENV, "python")
    assert fleet_engine.choose(Folder("vector"), tried=_same)["engine"] == "python"


def test_a_design_that_names_an_engine_no_build_has_is_refused():
    assert fleet_engine.problems({}) == [] and fleet_engine.problems({fleet_engine.KEY: "vector"}) == []
    assert "names no engine" in fleet_engine.problems({fleet_engine.KEY: "fortran"})[0]


def test_the_trial_has_every_term_both_temperatures_and_both_kinds_of_move():
    laws = T.laws()
    assert {law["terms"][0]["op"] for law in laws} == set(OPERATORS) and all(validate(law) == [] for law in laws)
    assert {(law["dynamics"]["zero_temperature"], law["dynamics"]["locality"] > 0) for law in laws} == {(True, True), (True, False), (False, True), (False, False)}
    assert len(laws) * len(T.SIZES) == 56 and max(n for n, _sweeps in T.SIZES) == 4096


def test_a_trial_that_dies_or_never_ends_is_no_pass(monkeypatch):
    monkeypatch.setattr(subprocess, "run", lambda *_a, **_k: subprocess.CompletedProcess([], -4, "", "illegal instruction"))
    assert T.tried("vector", "rust") == {"contract": T.CONTRACT, "engine": "vector", "beside": "rust", "same": False, "why": "its process ended with -4: illegal instruction"}

    def slow(*_a, **more):
        raise subprocess.TimeoutExpired([], more["timeout"])
    monkeypatch.setattr(subprocess, "run", slow)
    assert "had not ended after 180 s" in T.tried("vector", "rust")["why"]


def test_a_dex_s_seconds_stand_in_scaled_until_the_engine_has_its_own():
    from graph_scale_dynamics.operations import dex_check
    from graph_scale_dynamics.operations.engine_bench import times_before_any
    row = {"ran": True, "n": 4096, "seed": 0, "replicate": 0, "chain": "empty", "init": "empty", "source": "a folder"}
    rows = {"law": [dict(row, seconds=4.0), dict(row, n=64, seconds=1.0), dict(row, n=64, seed=1, seconds=0.5, engine="vector")]}
    assert dex_check.seconds_expected(rows, "rust") == {"law": {"64": 1.0, "4096": 4.0}}
    assert dex_check.seconds_expected(rows, "vector") == {"law": {"64": 0.5, "4096": round(4.0 * times_before_any("vector", 4096), 4)}}
