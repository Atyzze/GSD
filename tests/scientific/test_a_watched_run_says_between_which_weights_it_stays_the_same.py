from __future__ import annotations

import math

import pytest

from graph_scale_dynamics.dsl.dsl import fingerprint
from graph_scale_dynamics.research import class_limits as CL
from graph_scale_dynamics.research import film, frozen_paper, limit_sweep, run_range, watched_runs
from graph_scale_dynamics.services.worker import engine_registry, engine_rs

N = 64
LAWS = {"degrees alone": [("degree_anchor", 5, 0.7), ("degree_fourth_sum", None, 0.003)], "squares": [("wedge_count", None, 0.0188302), ("induced_square_count", None, 0.241607)],
        "triangles": [("degree_anchor_abs", 7, 1.1), ("triangle_count", None, -0.35), ("triangle_edge_overlap", None, 0.02)],
        "neighbours": [("degree_neighbor_gradient", None, 0.05), ("degree_square_sum", None, 0.11), ("square_edge_overlap", None, -0.01), ("edge_count", None, -1.9)]}


def _law(terms, zero=True) -> dict:
    return {"dsl_version": 1, "init": "empty", "terms": [{"op": op, "params": {} if k is None else {"k": k}, "coeff": {"c0": c, "scale": "one"}} for op, k, c in terms],
            "dynamics": {"kind": "equilibrium", "zero_temperature": zero, "beta": 1.0, "locality": 0.4, "move_mix": {"add": 0.3, "delete": 0.3, "swap": 0.4}, "sweeps": 30}}


def _given(start: str) -> dict:
    from graph_scale_dynamics.measurements import starts
    label = None if start == "empty" else starts.named(start).family
    return {**film.starts_for(start, label, N, 3), **film.work_of(N), "only": start, "mean_degree_cap": 32.0, "target_sweeps": 120}


def _edges(made: dict) -> list:
    return sorted(tuple(sorted(edge)) for edge in made["sampling_checkpoint"]["chains"][0]["edge_list"])


@pytest.fixture(autouse=True, params=["c", "vector"])
def _compiled(request, monkeypatch):
    if not engine_registry.cpu_runs(request.param):
        pytest.skip(f"this CPU lacks {engine_registry.ENGINES[request.param].needs}")
    monkeypatch.setenv(engine_registry.ENGINE_ENV, request.param)
    assert watched_runs.form() == request.param and watched_runs.available(), "the watching form of an engine is built where there is a C compiler"


@pytest.mark.parametrize("name", LAWS)
@pytest.mark.parametrize("start", ["empty", "bcc"])
def test_it_runs_as_the_fleet_s_engine_does_and_its_ranges_are_the_reference_s(name, start):
    spec, given = _law(LAWS[name]), _given(start)
    plain = engine_rs.run_simulation(spec, N, 3, **given)
    with watched_runs.Watched(spec, N) as watched:
        made = watched.simulate(spec, N, 3, **given)
    assert _edges(made) == _edges(plain)
    told = run_range.watched(spec, N, 3, **given)[1].edges(spec, N)
    for (low, high), row in zip(watched.between, told, strict=True):
        assert low == pytest.approx(-math.inf if row["from"] is None else row["from"], rel=1e-6, abs=1e-9) and high == pytest.approx(math.inf if row["to"] is None else row["to"], rel=1e-6, abs=1e-9)


@pytest.mark.parametrize("name", LAWS)
def test_inside_its_range_the_changed_law_runs_the_same_run(name):
    spec, given = _law(LAWS[name]), _given("bcc")
    with watched_runs.Watched(spec, N) as watched:
        made = _edges(watched.simulate(spec, N, 3, **given))
    seen = 0
    for i, (low, high) in enumerate(watched.between):
        own = CL.weights(spec, N)[i]
        for at in (low if math.isfinite(low) else own - abs(own) / 2.0, high if math.isfinite(high) else own + abs(own) / 2.0):
            if low <= at <= high and at != 0.0:
                changed = limit_sweep.with_parameter(spec, i, at, N)
                assert _edges(engine_rs.run_simulation(changed, N, 3, identity_fingerprint=fingerprint(spec), **given)) == made, (name, i, at)
                seen += 1
    assert seen >= len(spec["terms"])


def test_nothing_is_said_of_a_run_it_cannot_speak_for():
    assert watched_runs.can_watch(_law(LAWS["squares"])) and not watched_runs.can_watch(_law(LAWS["squares"], zero=False)), "at a finite temperature the random numbers set the bound"
    assert not watched_runs.can_watch(_law([("ollivier_curvature", None, 1.0), ("degree_anchor", 4, 1.0)]))
    spec = _law(LAWS["squares"])
    with watched_runs.Watched(spec, N) as watched:
        watched.simulate(_law(LAWS["triangles"]), N, 3, **_given("bcc"))
    assert watched.between is None, "the run of another law"


def test_the_watching_form_is_no_engine_of_the_fleet_and_moves_no_fingerprint():
    form = engine_registry.WATCHES[watched_runs.form()]
    assert not {watch.name for watch in engine_registry.WATCHES.values()} & set(engine_registry.ENGINES) and form.appended
    built = engine_registry.library_of(form)
    assert built.is_file() and built.name.startswith(f"{form.library}-") and built != engine_registry.library_path(watched_runs.form())
    assert frozen_paper.zero_temperature(_law(LAWS["squares"]))
