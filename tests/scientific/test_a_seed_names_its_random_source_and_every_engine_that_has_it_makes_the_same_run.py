from __future__ import annotations

import random

import pytest

from graph_scale_dynamics.engine import boundary
from graph_scale_dynamics.services.worker import engine_registry as R
from graph_scale_dynamics.services.worker import engine_trial as T
from graph_scale_dynamics.services.worker import random_sources as S
from graph_scale_dynamics.services.worker.engine_race import digest_of

pytestmark = [pytest.mark.scientific]
FROM = S.first_seed(S.PHILOX)
GIVEN = {"mean_degree_cap": 32.0}


def _base():
    if not R.available_engines()["base_asm"]["available"]:
        pytest.skip("no C compiler here")
    return R.simulate_of("base_asm")


def test_each_source_gives_its_published_words():
    assert S.philox_block((0, 0, 0, 0), (0, 0)) == S.SOURCES[S.PHILOX].first_words
    ones = 0xFFFFFFFF
    assert S.philox_block((ones,) * 4, (ones,) * 2) == (0x408F276D, 0x41C83B0E, 0xA20BC7C6, 0x6D5451FD)
    assert S.philox_block((0x243F6A88, 0x85A308D3, 0x13198A2E, 0x03707344), (0xA4093822, 0x299F31D0)) == (0xD16CFE09, 0x94FDCCEB, 0x5001E420, 0x24126EA1)
    words, state = [5489], random.Random()
    for at in range(1, 624):
        words.append((1812433253 * (words[-1] ^ (words[-1] >> 30)) + at) & ones)
    state.setstate((3, (*words, 624), None))
    assert tuple(state.getrandbits(32) for _ in range(4)) == S.SOURCES[S.TWISTER].first_words


def test_a_seed_belongs_to_one_source_and_a_new_seed_stays_in_it():
    assert [S.source_of(seed) for seed in (0, 21, FROM - 1, FROM, FROM + 7, None)] == [S.TWISTER, S.TWISTER, S.TWISTER, S.PHILOX, S.PHILOX, S.TWISTER]
    assert S.next_seed(S.TWISTER, [3, 9, FROM + 4]) == 10 and S.next_seed(S.PHILOX, [3, 9, FROM + 4]) == FROM + 5 and S.next_seed(S.PHILOX, [3]) == FROM
    assert S.of_record({"seed": 3}) == S.TWISTER, "a record from before 1145 names none"
    with pytest.raises(ValueError, match="no random source is named"):
        S.first_seed("dice")


def test_the_words_go_on_from_a_saved_state_and_a_chain_never_changes_its_source():
    numbers = S.Philox(12345)
    [numbers.random() for _ in range(700)]
    kept, ahead = numbers.getstate(), [numbers.randrange(10 ** 12) for _ in range(900)]
    again = S.Philox(0)
    again.setstate(kept)
    assert [again.randrange(10 ** 12) for _ in range(900)] == ahead
    with pytest.raises(ValueError, match="goes on from the source it began on"):
        again.setstate(random.Random(3).getstate())


@pytest.mark.parametrize("at", range(len(T.laws())), ids=lambda at: T.laws()[at]["terms"][0]["op"])
def test_the_base_assembly_engine_makes_the_reference_s_run_of_every_term_from_both_sources(at):
    base, reference, spec = _base(), R.simulate_of("python"), T.laws()[at]
    made = {}
    for seed in (5, FROM + 5):
        made[seed] = digest_of(base(spec, 64, seed, target_sweeps=60, **GIVEN))
        assert made[seed] == digest_of(reference(spec, 64, seed, target_sweeps=60, **GIVEN)), f"seed {seed}"
    assert made[5] != made[FROM + 5]


def test_a_run_goes_on_from_its_checkpoint_on_its_own_source_whichever_engine_takes_it_up():
    base, reference, spec = _base(), R.simulate_of("python"), T.laws()[3]
    begun = base(spec, 64, FROM, target_sweeps=20, **GIVEN)["sampling_checkpoint"]
    assert all(S.is_philox(chain["rng_state"][1]) for chain in begun["chains"])
    whole = digest_of(base(spec, 64, FROM, target_sweeps=60, resume_checkpoint=begun, **GIVEN))
    assert whole == digest_of(reference(spec, 64, FROM, target_sweeps=60, resume_checkpoint=begun, **GIVEN))


def test_an_engine_that_lacks_a_source_says_so_and_another_makes_the_run():
    for name, engine in R.ENGINES.items():
        if S.PHILOX in engine.draws or not R.available_engines()[name]["available"]:
            continue
        with pytest.raises(boundary.OutsideCoverage, match=f"the {name} engine draws from mt19937 only"):
            R.simulate_of(name)(T.laws()[0], 64, FROM, target_sweeps=5)
        assert R.maker_of(name, 3) == name and S.PHILOX in R.ENGINES[R.maker_of(name, FROM)].draws


def test_the_base_assembly_engine_asks_nothing_a_processor_from_before_avx_lacks():
    import re
    from pathlib import Path
    source = (Path(R.__file__).resolve().parents[3] / "engines" / "engine_base_asm" / "kernel.S").read_text(encoding="utf-8")
    assert R.ENGINES["base_asm"].needs == () and R.ENGINES["base_asm"].covers is None
    assert not re.findall(r"%[yz]mm|\b(?:v[a-z]+[a-z0-9]*|mulx|pdep|pext|tzcnt|lzcnt|popcnt|sarx|shlx|shrx|andn|pshufb|pmulld|ptest)\s+[$%.(\d-]", source)
