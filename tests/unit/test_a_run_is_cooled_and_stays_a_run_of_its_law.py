from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.domain import seeds
from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.engine import engine
from graph_scale_dynamics.operations import films
from graph_scale_dynamics.research import film
from graph_scale_dynamics.services.worker import cooled, engine_registry, quiet_phase, random_sources

LAW = dsl.normalize({"dsl_version": 2, "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 5.0, "scale": "one"}}, {"op": "induced_square_count", "params": {}, "coeff": {"c0": -6.0, "scale": "one"}},
                                                 {"op": "square_edge_overlap", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}],
                     "dynamics": {"beta": 4.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}, "locality": 0.5}})
N, SEED, COOLING = 64, seeds.COOLED_FROM, {"from_beta": 1.0, "over_sweeps": 60}
ENGINES = [name for name, found in engine_registry.available_engines().items() if found["available"] and random_sources.TWISTER in engine_registry.ENGINES[name].draws]


def whole(simulate, sweeps: int, spec=LAW, **given):
    [chain] = simulate(spec, N, SEED, target_sweeps=sweeps, only="empty", **given)["sampling_checkpoint"]["chains"]
    return sorted(map(tuple, chain["edge_list"])), chain["energy"], chain["trajectory"]


def by_the_engine(simulate, sweeps: int):
    return whole(simulate, sweeps, dict(LAW, dynamics=dict(LAW["dynamics"], cooling=COOLING)), identity_fingerprint=dsl.fingerprint(LAW))


@pytest.mark.parametrize("name", ENGINES)
def test_a_cooled_run_is_the_run_the_engine_makes_when_the_cooling_is_told_to_it(name):
    simulate, asked = engine_registry.simulate_of(name), quiet_phase.simulate_of(name, {"cooling": COOLING})
    for sweeps in (30, 60, 400):
        assert whole(asked, sweeps)[:2] == by_the_engine(simulate, sweeps)[:2]
    assert whole(asked, 400)[0] != whole(quiet_phase.simulate_of(name, {}), 400)[0]


def test_a_law_whose_temperature_follows_n_is_cooled_to_its_temperature_at_that_size():
    law = dict(LAW, dynamics=dict(LAW["dynamics"], beta_scale={"scale": "plus_log_N", "r": 0.6}))
    told = dsl.at_size(law, N)
    assert told["dynamics"]["beta"] < 3.2 and cooled.asked({"from_beta": 3.5, "over_sweeps": 9}, law, [256]) and cooled.asked(COOLING, law, [N, 256]) == COOLING
    with pytest.raises(ValueError, match="below 3.16822"):
        cooled.asked({"from_beta": 3.5, "over_sweeps": 9}, law, [N, 256])
    hot = dict(told, dynamics=dict(told["dynamics"], cooling=COOLING))
    for name in ENGINES:
        assert whole(quiet_phase.simulate_of(name, {"cooling": COOLING}), 300, law)[:2] == whole(engine.run_simulation, 300, hot, identity_fingerprint=dsl.fingerprint(law))[:2]
    stages = film.Chain(law, N, SEED, "empty", None, films.made_by("python", {"cooling": COOLING})).to(300)
    assert sorted(map(tuple, stages["edges"].tolist())) == whole(engine.run_simulation, 300, hot, identity_fingerprint=dsl.fingerprint(law))[0]


def test_it_is_the_same_run_however_often_it_is_stopped_on_its_way():
    simulate, checkpoint = quiet_phase.simulate_of("python", {"cooling": COOLING}), None
    for sweeps in (20, 45, 90, 400):
        checkpoint = simulate(LAW, N, SEED, target_sweeps=sweeps, only="empty", resume_checkpoint=checkpoint)["sampling_checkpoint"]
    [chain] = checkpoint["chains"]
    assert (sorted(map(tuple, chain["edge_list"])), chain["energy"]) == by_the_engine(engine.run_simulation, 400)[:2]


def test_the_engine_that_skips_what_is_refused_takes_over_once_the_cooling_is_over():
    rules = {quiet_phase.KEY: quiet_phase.SETTLED, "cooling": COOLING}
    assert whole(quiet_phase.simulate_of("python", rules), 60)[:2] == by_the_engine(engine.run_simulation, 60)[:2]
    ended = quiet_phase.simulate_of("python", rules)(LAW, N, SEED, target_sweeps=20000, only="empty")
    assert ended["termination"]["reason"] == "completed" and quiet_phase.said_of(ended)[quiet_phase.FROM_SWEEP] >= COOLING["over_sweeps"]


@pytest.mark.parametrize("over", [12, 60])
def test_its_film_opens_with_the_cooled_moves_and_shows_no_sweep_twice(over):
    rules = {"cooling": {"from_beta": 0.05, "over_sweeps": over}}
    chain = film.Chain(LAW, N, SEED, "empty", None, films.made_by("python", rules))
    stages = film.with_its_opening(LAW, chain, [chain.to(8), chain.to(16), chain.to(400)])
    sweeps = [stage["sweeps"] for stage in stages]
    assert sweeps == sorted(set(sweeps)) and sweeps[0] == 0 and sweeps[-1] == 400
    plain, hot = ([sorted(map(tuple, stage["edges"].tolist())) for stage in film.film_pace.opening(LAW, N, SEED, chain.given, 16, asked)] for asked in (None, rules))
    assert plain != hot and hot[-1] == whole(quiet_phase.simulate_of("python", rules), 16)[0]


def test_its_film_is_made_of_the_same_run():
    made = films.made_by("python", {"cooling": COOLING})
    chain = film.Chain(LAW, N, SEED, "empty", None, made)
    stages = [chain.to(30), chain.to(200), chain.to(400)]
    assert sorted(map(tuple, stages[-1]["edges"].tolist())) == by_the_engine(engine.run_simulation, 400)[0]
    stopped = film.Chain(LAW, N, SEED, "empty", None, made)
    assert sorted(map(tuple, stopped.until(400 * N)["edges"].tolist())) == by_the_engine(engine.run_simulation, 400)[0]


def test_its_film_says_that_it_was_cooled():
    rows = film.dynamics_rows(LAW)
    assert film.told_of_its_cooling(rows, {"cooling": COOLING})[0] == ("temperature", "beta 4, cooled from beta 1 over 60 sweeps") and film.told_of_its_cooling(rows, {}) == film.told_of_its_cooling(rows, None) == rows


def _job(blobs, cooling: dict) -> dict:
    from graph_scale_dynamics.domain.version import ROOT, environment_fingerprint, source_fingerprint
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.operations import campaign_control, study_design
    from graph_scale_dynamics.scheduling.job_creation import of_one_start, one_shot_policy
    from tests.support import designs
    design, law = designs.a_design(), dsl.fingerprint(LAW)
    policy = one_shot_policy(study_design.campaign_spec(design, campaign_control.shipped_spec(), design["campaigns"][0], 0), N, law, LAW)
    return {"job_id": "c" * 64, "candidate_spec": LAW, "candidate_id": law, "n": N, "seed": SEED, "start": "empty", "record_points": 60, "engine_version": ENGINE_VERSION, "publish_blob_root": str(blobs),
            "execution_provenance": {"source_fingerprint": source_fingerprint(ROOT), "environment_fingerprint": environment_fingerprint(), "build_number": 1163, "lease_generation": 1, "worker_owner": "test"},
            "execution": {"sweeps_multiplier": cooled.first_look(cooling, LAW), "one_shot": cooled.with_cooling(of_one_start(policy, "empty"), cooling, LAW), "engine": "python"}}


def test_the_worker_cools_the_run_and_a_record_of_it_is_made_again_cooled(tmp_path):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.artifact_store.chain_record import read_record
    from graph_scale_dynamics.operations import graph_keep, zone_bench
    from graph_scale_dynamics.services.worker import child
    cooling = {"from_beta": 0.3, "over_sweeps": 300}
    job = _job(tmp_path / "blobs", cooling)
    assert not quiet_phase.asked(job["execution"]["one_shot"]), "a run of a study whose engine makes every move"
    (tmp_path / "job.json").write_text(json.dumps(job))
    assert child._run([str(tmp_path / "job.json"), str(tmp_path / "out.json")]) == 0
    made, store = json.loads((tmp_path / "out.json").read_text()), BlobStore.reader(tmp_path / "blobs")
    sweeps = store.get_json(made["compact_digest"])["cumulative_sweeps"]
    found = {chain["start"]: chain["graph"]["sha256"] for chain in read_record(store, made["record_digest"])["chains"]}
    told = {"target_sweeps": sweeps, "only": "empty", "identity_fingerprint": job["candidate_id"], "mean_degree_cap": job["execution"]["one_shot"]["mean_degree_cap"]}
    hot = engine.run_simulation(dict(LAW, dynamics=dict(LAW["dynamics"], cooling=cooling)), N, SEED, **told)
    assert sweeps >= 2 * cooling["over_sweeps"] and found == graph_keep.digests_of(hot) != graph_keep.digests_of(engine.run_simulation(LAW, N, SEED, **told))
    assert found == graph_keep.digests_of(zone_bench.run_again(LAW, zone_bench.execution_of(job), N, SEED, "python"))


def test_its_first_look_comes_once_it_ran_as_long_again_at_the_law_s_own_temperature():
    asked = cooled.with_cooling({"min_sweeps_multiplier": 3}, {"from_beta": 1.0, "over_sweeps": 1000}, LAW)
    assert asked == {"min_sweeps_multiplier": 8, "cooling": {"from_beta": 1.0, "over_sweeps": 1000}} and cooled.first_look(asked["cooling"], LAW) == 8
    assert cooled.with_cooling({"min_sweeps_multiplier": 30}, COOLING, LAW)["min_sweeps_multiplier"] == 30
    assert cooled.with_cooling({"a": 1}, None, LAW) == {"a": 1} and cooled.first_look(None, LAW) == 1


@pytest.mark.parametrize("given, why", [
    ({"from_beta": 4.0, "over_sweeps": 9}, "hotter than the law"), ({"from_beta": 0, "over_sweeps": 9}, "hotter than the law"), ({"from_beta": None, "over_sweeps": 9}, "hotter than the law"),
    ({"from_beta": 1.0, "over_sweeps": 0}, "1 to 100,000 sweeps"), ({"from_beta": 1.0, "over_sweeps": 2.5}, "1 to 100,000 sweeps"), ({"from_beta": 1.0}, "nothing else")])
def test_a_cooling_that_cannot_be_is_refused_in_words(given, why):
    with pytest.raises(ValueError, match=why):
        cooled.asked(given, LAW)


def test_a_law_at_zero_temperature_is_not_cooled_and_none_is_asked_for_by_default():
    with pytest.raises(ValueError, match="as cold as it gets"):
        cooled.asked(COOLING, dsl.normalize(dict(LAW, dynamics=dict(LAW["dynamics"], zero_temperature=True))))
    assert cooled.asked(None, LAW) is None and cooled.asked(COOLING, LAW) == COOLING


def test_cooled_runs_have_seeds_of_their_own_and_no_other_run_is_given_one():
    for source in random_sources.SOURCES:
        first = random_sources.first_seed(source)
        assert random_sources.source_of(first + seeds.COOLED_FROM) == source and seeds.is_cooled(first + seeds.COOLED_FROM) and not seeds.is_cooled(first)
        assert random_sources.next_seed(source, [first, first + 4, first + seeds.COOLED_FROM + 7]) == first + 5
