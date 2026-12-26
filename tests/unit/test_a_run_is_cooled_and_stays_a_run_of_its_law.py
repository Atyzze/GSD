from __future__ import annotations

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
N, SEED, COOLING = 48, seeds.COOLED_FROM, {"from_beta": 1.0, "over_sweeps": 60}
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
