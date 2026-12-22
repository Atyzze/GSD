from __future__ import annotations

from graph_scale_dynamics.operations import dex_check as K

A, B = "a" * 64, "b" * 64


def _row(law: str, n: int, seed: int, sweeps: int, chain: str = "cubic") -> dict:
    return {"law": law, "n": n, "seed": seed, "chain": chain, "ran": True, "sweeps_multiplier": sweeps}


def test_a_size_the_record_ran_longer_is_owed_its_longer_chain_on_the_record_s_seeds():
    recorded = ([_row(A, 1024, seed, 16) for seed in (0, 1, 2)] + [_row(A, 4096, seed, 16) for seed in (0, 1, 2)]
                + [_row(A, 4096, seed, 128) for seed in (0, 2, 5)] + [_row(B, 4096, 0, 16)])
    own = ([_row(A, 1024, seed, 16) for seed in (0, 1, 2)] + [_row(A, 4096, seed, 16) for seed in (0, 1, 2)]
           + [_row(B, 4096, 0, 16)])
    assert K.longer_owed(recorded, own, [A, B], 4096) == {A: {4096: {"cubic": {"sweeps": 128, "seeds": [0, 2], "here": 16}}}}, (
        "on the seeds the read-in ran, not on a seed the record ran elsewhere")
    other = [_row(A, 4096, seed, 256, "bcc") for seed in (0, 1)]
    assert set(K.longer_owed(recorded + other, own, [A], 4096)[A][4096]) == {"cubic"}, "a start that never ran here owes no longer run"
    assert K.longer_owed(recorded, own, [A], 1024) == {}, "a size above the read-in's level is not read here"
    assert K.longer_owed(recorded, own, [A], 4096, {A: {"4096": {"jobs": 2}}}) == {}, "a longer chain is bought once"
    ran = own + [_row(A, 4096, seed, 128) for seed in (0, 2)]
    assert K.longer_owed([_row(A, 4096, 5, 128)], own, [A], 4096) == {}, "no seed of its run here"
    assert K.longer_owed(recorded, ran, [A], 4096) == {}, "run here at the record's length, nothing more is owed"
    assert K.longer_owed(recorded, [_row(A, 1024, 0, 16)], [A], 4096) == {}, (
        "a size the read-in did not reach is not bought from the record")


def test_the_reading_says_how_many_laws_wait_on_their_longer_chain():
    state = {"dex_first": True, "seeded": [{"bundle": "dex_185", "laws": {A: {}, B: {}}}],
             K.STATE: {"laws": {B: {"verdict": "confirmed"}}, "counts": {"confirmed": 1, "held": 2},
                       K.LONGER: {A: {"4096": {"starts": {"cubic": {"sweeps": 128, "seeds": [0, 1, 2]}}, "jobs": 3}},
                                  B: {"1024": {"starts": {"cubic": {"sweeps": 32, "seeds": [0]}}, "jobs": None}}}}}
    said = K.words(state)
    assert said.startswith("verifying the dex first: 1 of 2 laws read again (1 confirmed")
    assert "; 1 run once more on the longer chain their record ran; no law is taken into focus" in said
