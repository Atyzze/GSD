from __future__ import annotations

import copy
import json
import math

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.operations import hand_crafted as H
from graph_scale_dynamics.research import babe_moves, neighbourhood, quiet_moves, run_range
from graph_scale_dynamics.research.hamiltonian_preflight import equilibrium_identity
from graph_scale_dynamics.services.worker import law_at_size

BABE = {"dsl_version": 1, "init": "empty", "terms": [{"op": op, "params": params, "coeff": {"c0": weight, "scale": "one"}} for op, params, weight in (("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0), ("square_edge_overlap", {}, 1.0))],
        "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}}
NAME, FUNCTION = "a283415b10db0ffe8669e64a137ad31828519a342b2750888fdd4fca3b77babe", "afe067daa13be1bd8dcbc52b"
COLDER = {"scale": "plus_log_N", "r": 0.5934}
SHAPES = {"plus_log_N": lambda beta, n: beta + 0.5934 * math.log(n / 256), "power": lambda beta, n: beta * (n / 256) ** 0.14, "log_N": lambda beta, n: beta * math.log(n) / math.log(256),
          "inv_log_N": lambda beta, n: beta * math.log(256) / math.log(n), "inv_N": lambda beta, n: beta * 256 / n, "inv_sqrt_N": lambda beta, n: beta * math.sqrt(256 / n), "one": lambda beta, n: beta}


def _law(follows=None, **dynamics) -> dict:
    spec = copy.deepcopy(BABE)
    spec["dynamics"].update(dynamics, **({} if follows is None else {"beta_scale": follows}))
    return spec


def _problems(spec: dict) -> list[str]:
    return dsl.validate(spec, complexity_budget=20)


def test_a_law_that_says_nothing_of_it_is_the_law_it_was():
    assert dsl.fingerprint(BABE) == NAME and equilibrium_identity(BABE)[0] == FUNCTION
    assert dsl.at_size(BABE, 4096) is BABE and dsl.beta_at(BABE, 4096) == 4.0
    assert "beta_scale" not in dsl.dynamics_record(BABE) and "beta_scale" not in dsl.normalize(BABE)["dynamics"]
    for same in ({"scale": "one"}, {"scale": "power", "p": 0}, {"scale": "plus_log_N", "r": 0.0}):
        assert _problems(_law(same)) == [] and dsl.fingerprint(_law(same)) == NAME, "written another way it is the same at every N"
    assert dsl.fingerprint(_law(COLDER, zero_temperature=True)) == dsl.fingerprint(_law(zero_temperature=True)), "a law with no temperature has none to follow"


@pytest.mark.parametrize("scale", sorted(SHAPES))
def test_beta_is_the_one_it_names_at_256_nodes_and_follows_n_from_there(scale):
    law = _law({"scale": scale, **({"r": 0.5934} if scale == "plus_log_N" else {"p": 0.14} if scale == "power" else {})}, beta=4.06525)
    assert set(SHAPES) == set(dsl.BETA_SCALES) and _problems(law) == []
    for n in (64, 100, 256, 1024, 4096, 65536, 1048576):
        assert dsl.beta_at(law, n) == pytest.approx(SHAPES[scale](4.06525, n), rel=1e-11)
        there = dsl.at_size(law, n)
        assert there["dynamics"]["beta"] == dsl.beta_at(law, n) and "beta_scale" not in there["dynamics"] and there["terms"] == law["terms"] and _problems(there) == []
    assert dsl.beta_at(law, 256) == 4.06525


def test_every_way_to_follow_n_is_a_law_and_a_function_of_its_own():
    laws = [dsl.normalize(_law(follows)) for follows in (None, COLDER, {"scale": "plus_log_N", "r": 0.6}, {"scale": "power", "p": 0.14}, {"scale": "log_N"})]
    assert len({dsl.fingerprint(law) for law in laws}) == len({equilibrium_identity(law)[0] for law in laws}) == len(laws)
    assert dsl.dynamics_record(laws[1])["beta_scale"] == COLDER
    assert all(dsl.normalize(json.loads(json.dumps(law))) == law for law in laws)
    assert neighbourhood.signature(laws[0]) != neighbourhood.signature(laws[1]), "and it lies in no zone of the law it came from"


@pytest.mark.parametrize("follows, said", [
    ("log_N", "must give a scale"), ({"scale": "square"}, "must give a scale"), ({"scale": "plus_log_N"}, "its scale and r"), ({"scale": "power", "p": 0.1, "r": 1}, "its scale and p"), ({"scale": "log_N", "p": 1}, "nothing else"),
    ({"scale": "power", "p": 2.5}, "beta_scale.p must lie in [-2,2]"), ({"scale": "plus_log_N", "r": float("nan")}, "beta_scale.r must lie in [-100,100]"), ({"scale": "plus_log_N", "r": True}, "beta_scale.r"),
    ({"scale": "plus_log_N", "r": 3.0}, "at N=64: it must stay above 0"), ({"scale": "plus_log_N", "r": -0.5}, "at N=1,048,576: it must stay above 0")])
def test_what_gives_no_temperature_at_some_size_is_no_law(follows, said):
    assert any(said in problem for problem in _problems(_law(follows))), _problems(_law(follows))
    with pytest.raises(ValueError, match="beta_scale"):
        H.spec_of(_law(follows))


def test_a_cooled_law_begins_hotter_than_it_ends_at_every_size():
    assert _problems(_law(COLDER, cooling={"from_beta": 3.0, "over_sweeps": 100})) == []
    assert any("at every N it follows" in problem for problem in _problems(_law(COLDER, cooling={"from_beta": 3.5, "over_sweeps": 100}))), "3.5 is hotter than 4 at 256 nodes and colder than 3.18 at 64"


def _chain(envelope: dict) -> tuple:
    [chain] = envelope["sampling_checkpoint"]["chains"]
    return chain["edge_list"], chain["energy"], chain["accepted"]


def _doors() -> dict:
    from graph_scale_dynamics.services.worker import camera, drawn_at_every_size, engine_registry, engine_rs, quiet_phase
    base = next(name for name in ("rust", "python") if engine_registry.available_engines()[name]["available"])

    def filmed(spec, n, seed, **given):
        camera.CAMERA.roll(spec, n)
        try:
            made = camera.simulate_of(base)(spec, n, seed, **given)
            assert camera.CAMERA.on and camera.CAMERA.whole(made), camera.CAMERA.fault
            return made
        finally:
            camera.CAMERA.cut()
    return {"the reference": engine_rs.reference_simulation, "the fleet's engine": engine_registry.simulate_of(base), "with the quiet engines": quiet_phase.over(base, quiet_phase.DRAWN), "at every size": drawn_at_every_size.over(base), "a film's": law_at_size.simulation, "filmed as it runs": filmed}


@pytest.mark.parametrize("door", ["the reference", "the fleet's engine", "with the quiet engines", "at every size", "a film's", "filmed as it runs"])
def test_a_run_is_made_at_the_temperature_of_its_size_and_keeps_the_law_s_name(door):
    run, n = _doors()[door], 64
    law = _law(COLDER, beta=2.0)
    name, there = dsl.fingerprint(law), dsl.beta_at(law, n)
    made = run(law, n, 11, target_sweeps=300, only="empty")
    assert made["sampling_checkpoint"]["candidate_fingerprint"] == name
    plain = E.run_simulation if door == "a film's" else run
    assert _chain(made) == _chain(plain(_law(beta=there), n, 11, target_sweeps=300, only="empty", identity_fingerprint=name)), "the same run as a law with that one beta"
    assert _chain(made) != _chain(plain(_law(beta=2.0), n, 11, target_sweeps=300, only="empty", identity_fingerprint=name)), "and not the run at the beta of 256 nodes"
    assert law == _law(COLDER, beta=2.0)


@pytest.mark.parametrize("n", [64, 1024])
def test_the_worker_tells_the_law_its_size_and_its_record_keeps_the_law_s_name(tmp_path, monkeypatch, n):
    from graph_scale_dynamics.domain.version import ROOT as PKG_ROOT, environment_fingerprint, source_fingerprint
    from graph_scale_dynamics.services.worker import child, quiet_phase
    law, seen, kept = dsl.normalize(_law(COLDER, beta=4.06525)), [], {}
    name = dsl.fingerprint(law)

    def one_shot_run(spec, size, seed, *, simulate, **_more):
        seen.append(spec)
        made = simulate(spec, size, seed, target_sweeps=4, only="empty")
        return dict(made, rung_terminal={}, n=size)
    monkeypatch.setattr(child, "run_one_shot", one_shot_run)
    monkeypatch.setattr(quiet_phase, "to_its_end", lambda run, spec, **_more: seen.append(spec) or run(None))
    monkeypatch.setattr(child, "publish_envelope_artifacts", lambda _store, envelope, **_more: kept.update(envelope) or {})
    monkeypatch.setattr(child, "RUN_ENGINE", {})
    job = {"job_id": "d" * 64, "candidate_spec": law, "candidate_id": name, "n": n, "seed": 3, "start": "empty", "record_points": 20, "engine_version": E.ENGINE_VERSION, "publish_blob_root": str(tmp_path / "blobs"),
           "execution_provenance": {"source_fingerprint": source_fingerprint(PKG_ROOT), "environment_fingerprint": environment_fingerprint(), "build_number": 1, "lease_generation": 1, "worker_owner": "test"},
           "execution": {"sweeps_multiplier": 1, "one_shot": {"contract": child.ONE_SHOT_CONTRACT, "only": "empty"}, "engine": "python"}}
    (tmp_path / "job.json").write_text(json.dumps(job))
    monkeypatch.setattr(child, "cpu_speed", lambda *_given: None)
    assert child._run([str(tmp_path / "job.json"), str(tmp_path / "out.json")]) == 0
    assert len(seen) == 2 and all(spec["dynamics"]["beta"] == dsl.beta_at(law, n) and "beta_scale" not in spec["dynamics"] for spec in seen)
    assert kept["candidate_fingerprint"] == kept["candidate_id"] == kept["sampling_checkpoint"]["candidate_fingerprint"] == name


def test_the_engines_that_skip_refused_moves_ask_for_the_size_first():
    law = _law(COLDER, beta=4.06525)
    assert not quiet_moves.covers(law) and not babe_moves.covers(law, 64) and quiet_moves.covers(dsl.at_size(law, 64))
    with pytest.raises(ValueError):
        quiet_moves.run(law, 64, [], 1, moves_to=10.0)
    from graph_scale_dynamics.research import heat_bath
    with pytest.raises(ValueError, match="told its size first"):
        heat_bath._graph(law, 64, [])


def test_what_one_run_says_of_other_laws_is_said_at_its_own_temperature():
    law = _law(COLDER, beta=4.06525)
    assert run_range.couplings(law, 1024).tolist() == run_range.couplings(dsl.at_size(law, 1024), 1024).tolist() != run_range.couplings(law, 256).tolist()


def test_it_is_written_from_the_command_line_and_said_in_words():
    law = H.spec_of(H.edited(BABE, beta=4.06525, weights=["beta_scale=plus_log_N:0.5934"]))
    assert law["dynamics"]["beta_scale"] == COLDER and H.changed(dsl.normalize(BABE), law) == ["beta 4 to beta 4.06525 +0.5934 x ln(N/256)"]
    assert H.spec_of(H.edited(law, beta=4.0, weights=["beta_scale=one"])) == dsl.normalize(BABE)
    assert H.changed(law, H.spec_of(H.edited(law, beta=5.0))) == ["beta 4.06525 to 5"]
    assert law_at_size.words(BABE, 1024) == "beta 4" and law_at_size.words(law, 1024) == "beta 4.888 at N=1,024, from 4.06525 +0.5934 x ln(N/256)"
    for scale in dsl.BETA_SCALES:
        assert law_at_size.words(_law({"scale": scale, **{name: 0.1 for name in [dsl.BETA_NUMBERS.get(scale)] if name}}))
    with pytest.raises(ValueError, match="its scale and r"):
        H.spec_of(H.edited(BABE, weights=["beta_scale=plus_log_N"]))


def test_a_film_says_the_temperature_its_run_had():
    from graph_scale_dynamics.research import film
    assert ("temperature", "beta 4") in film.dynamics_rows(BABE, 1024)
    assert ("temperature", "beta 4.888 at N=1,024, from 4.06525 +0.5934 x ln(N/256)") in film.dynamics_rows(_law(COLDER, beta=4.06525), 1024)
