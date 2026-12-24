from __future__ import annotations

import numpy as np
import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.research import film as F

LAW = dsl.normalize({"dsl_version": 1, "init": "empty", "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 1.0, "scale": "one"}}],
                     "dynamics": {"kind": "equilibrium", "beta": 4.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}, "sweeps": 50}})
N, SEED, SWEEPS, STAGES = 32, 7, 3000, 12


class Halt(Exception):
    pass


def _chain():
    return F.Chain(LAW, N, SEED, F.EMPTY, None)


def _same(one, other):
    return len(one) == len(other) and all(np.array_equal(a["edges"], b["edges"]) and {k: v for k, v in a.items() if k != "edges"} == {k: v for k, v in b.items() if k != "edges"}
                                          for a, b in zip(one, other, strict=True))


def test_a_run_cut_into_pieces_stopped_twice_and_taken_up_is_the_run_made_in_one_go(tmp_path, monkeypatch):
    whole = F.replay(_chain(), SWEEPS, STAGES)
    monkeypatch.setattr(F, "PIECE_SECONDS", 0.002)
    kept, told = tmp_path / "half.npz", []

    def until(sweep):
        def progress(phase, done, of):
            told.append(done)
            assert (phase, of) == ("replay", SWEEPS)
            if done >= sweep:
                raise Halt
        return progress
    for sweep in (400, 1900):
        with pytest.raises(Halt):
            F.replay(_chain(), SWEEPS, STAGES, progress=until(sweep), kept=kept, key="a")
    assert told[0] == 0 and any(done not in {0, *F.marks(SWEEPS, STAGES)} for done in told), "it is heard between two stages too"
    again = []
    run = F.replay(_chain(), SWEEPS, STAGES, progress=lambda _phase, done, _of: again.append(done), kept=kept, key="a")
    assert again[0] >= 1900 and _same(run, whole), "it went on from where it stopped, to the same graph at every stage"


def test_what_was_kept_of_another_run_or_was_cut_in_half_is_not_taken_up(tmp_path):
    kept, chain = tmp_path / "half.npz", _chain()
    run = F.replay(chain, SWEEPS, STAGES)
    F.keep(kept, chain, run, "a")
    assert len(F.taken_up(kept, _chain(), F.marks(SWEEPS, STAGES), "a")) == len(run)
    assert F.taken_up(kept, _chain(), F.marks(SWEEPS, STAGES), "b") == [] and F.taken_up(kept, _chain(), F.marks(SWEEPS + 1, STAGES), "a") == []
    kept.write_bytes(kept.read_bytes()[:200])
    fresh = _chain()
    assert F.taken_up(kept, fresh, F.marks(SWEEPS, STAGES), "a") == [] and fresh.at == 0 and fresh.checkpoint is None
    assert F.taken_up(tmp_path / "none.npz", fresh, F.marks(SWEEPS, STAGES), "a") == []


def test_a_run_made_again_in_a_thousand_pieces_holds_no_more_than_in_one(tmp_path):
    from graph_scale_dynamics.engine import engine as E
    whole = E.run_simulation(LAW, N, SEED, target_sweeps=1000, only=F.EMPTY)["sampling_checkpoint"]["chains"][0]
    chain, sizes = _chain(), []
    for sweeps in range(1, 1001):
        stage = chain.to(sweeps)
        if sweeps in (10, 1000):
            F.keep(tmp_path / f"{sweeps}.npz", chain, [stage], "a")
            sizes.append((tmp_path / f"{sweeps}.npz").stat().st_size)
    assert sorted(map(tuple, stage["edges"].tolist())) == sorted(map(tuple, whole["edge_list"])) and stage["energy"] == whole["energy"] and stage["accepted"] == sum(whole["accepted"].values())
    assert len(chain.checkpoint["chains"][0]["trajectory"]) == 1 and sizes[1] < 1.2 * sizes[0], f"what is kept of it grew from {sizes[0]} to {sizes[1]} bytes"
