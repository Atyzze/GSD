from __future__ import annotations

from types import SimpleNamespace

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import film as F
from graph_scale_dynamics.services.worker import engine_registry as R
from graph_scale_dynamics.services.worker import quiet_phase as Q
from graph_scale_dynamics.services.worker import random_sources as RS

LAW = dsl.normalize({"dsl_version": 1, "init": "empty", "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 5.0, "scale": "one"}},
                                                                  {"op": "induced_square_count", "params": {}, "coeff": {"c0": -6.0, "scale": "one"}},
                                                                  {"op": "square_edge_overlap", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}],
                     "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "locality": 0.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}})
N = 32


def _engine(rules):
    name = R.DEFAULT_ENGINE if R.available_engines()[R.DEFAULT_ENGINE]["available"] else R.REFERENCE

    def with_runner(wrapped):
        def run(spec, n, seed, **given):
            by = R.maker_of(name, seed)
            runner, draws = R.runner_of(by)
            inner = Q.in_place_of(runner, rules)
            return E.run_simulation(spec, n, seed, chain_runner=RS.runner_for(seed, wrapped(inner), draws, by), **given)
        return run
    return lambda seed: SimpleNamespace(run_simulation=Q.simulate_of(R.maker_of(name, seed), rules), with_runner=with_runner)


@pytest.mark.parametrize("seed", [3, RS.PHILOX_FROM + 3], ids=["the Mersenne Twister", "Philox"])
@pytest.mark.parametrize("rules", [{}, {Q.KEY: Q.CONTRACT}, {Q.KEY: Q.SOONER}], ids=["every move made", "refused moves left out", "left out sooner"])
def test_a_run_stopped_between_two_sweeps_is_the_same_run_from_wherever_it_was_taken_up(rules, seed):
    engine = _engine(rules)(seed)
    for moves in (N * 700 + 13, N * 6000 + 1):
        straight = F.Chain(LAW, N, seed, "empty", None, engine).until(moves)
        chain = F.Chain(LAW, N, seed, "empty", None, engine)
        for sweeps in (90, 611, moves // N):
            chain.to(sweeps)
        pieced = chain.until(moves)
        assert F.graph_digest(pieced["edges"]) == F.graph_digest(straight["edges"]) and pieced["energy"] == straight["energy"] and pieced["accepted"] == straight["accepted"], moves
        assert pieced["sweeps"] == moves / N and pieced["proposed"] <= moves
        assert chain.at == moves // N, "the chain itself stands where it stood: a video goes on from whole sweeps"


def test_it_stops_at_that_move_and_not_at_the_sweep_s_end():
    chain = F.Chain(LAW, N, 3, "empty", None)
    ends = [F.Chain(LAW, N, 3, "empty", None).until(move) for move in range(N * 2, N * 3)]
    assert len({F.graph_digest(one["edges"]) for one in ends}) > 5, "each move has a graph of its own"
    taken = [one["accepted"] for one in ends]
    assert taken == sorted(taken) and taken[-1] > taken[0]
    whole, last = chain.to(3), F.Chain(LAW, N, 3, "empty", None).until(3 * N - 1)
    assert 0 <= whole["accepted"] - last["accepted"] <= 1, "one move short of the sweep"


def test_its_last_picture_names_the_sweep_its_file_does():
    moves, n = 1_389_363_189, 256
    assert F.swept(moves / n) == f"{moves // n:,}" == "5,427,199"
    assert F.file_name("C0 a~b~c", n, "empty", 0, sweep=moves // n).endswith("_sweep5427199.mp4")


def test_a_graph_s_digest_is_its_links_and_not_their_order():
    assert F.graph_digest([(1, 2), (0, 3)]) == F.graph_digest([(3, 0), (2, 1)]) != F.graph_digest([(1, 2), (0, 2)])
    assert F.graph_digest([]) != F.graph_digest([(0, 1)])


@pytest.mark.parametrize("sweep", [5, 40])
def test_a_run_saved_between_two_of_its_first_sweeps_still_has_its_opening(sweep):
    chain = F.Chain(LAW, 64, 1, "empty", None)
    stages = [chain.to(at) for at in (1, 2, 4)] + ([chain.to(sweep)] if sweep > 5 else [])
    last = chain.until(64 * sweep + 60)
    run = F.with_its_opening(LAW, chain, [*stages, last])
    assert run[-1] is last and [stage["sweeps"] for stage in run] == sorted({stage["sweeps"] for stage in run})
