from __future__ import annotations

import numpy as np

from graph_scale_dynamics.research import film as F


def _stage(sweeps, edges, energy):
    pairs = np.array([[i, i + 1] for i in range(edges)], dtype=np.int64).reshape(-1, 2)
    return {"sweeps": sweeps, "edges": pairs, "energy": float(energy), "proposed": 100 * sweeps, "accepted": 10 * sweeps, "work": sweeps * F.CARRIED_WORK // 10_000_000}


def _run(energy_at, sweeps=7680, edges=400):
    return [_stage(at, edges, energy_at(at)) for at in F.marks(sweeps)]


def test_an_energy_that_falls_is_told_from_one_that_only_shakes():
    shake = np.random.RandomState(3)
    assert not F.energy_falling(_run(lambda at: 24.0)), "a constant energy does not fall"
    assert not F.energy_falling(_run(lambda at: 24.0 + 0.3 * shake.normal())), "a shake about a level is not a fall"
    assert F.energy_falling(_run(lambda at: 2000.0 - 100.0 * np.log2(at))), "a steady fall"
    assert F.energy_falling(_run(lambda at: 900.0 if at < 5400 else 862.0)), "one step down inside the last doubling"
    assert not F.energy_falling(_run(lambda at: 900.0 if at < 200 else 862.0)), "a step before the last five doublings is over"
    assert not F.energy_falling(_run(lambda at: 100.0 * np.log2(at))), "an energy that rises is not asked about"


def test_a_chain_whose_edge_count_holds_while_its_energy_falls_is_carried_on():
    class Falling:
        def to(self, sweeps):
            return _stage(sweeps, 400, max(300.0, 2000.0 - 100.0 * np.log2(sweeps)))

    run = _run(lambda at: 2000.0 - 100.0 * np.log2(at))
    assert not F.edges_changing(run) and F.still_changing(run)
    assert F.carried_on(Falling(), run)["ended"] == "settled" and run[-1]["energy"] == 300.0 and run[-1]["sweeps"] > F.CARRIED_TIMES * 7680, (
        "it runs past eight times its record, to the level it stops falling at")


def test_neighbouring_degrees_never_share_a_colour_and_the_key_counts_every_node():
    assert [F.colour_of(degree) for degree in range(5)] == list(F.COLOURS)
    assert all(len({F.colour_of(degree + step) for step in range(4)}) == 4 for degree in range(64))
    key = F.key_of(np.array([0] * 3 + [5] * 559 + [6] * 280))
    assert [text for text, _ in key] == ["nodes of degree", "0: 3", "5: 559", "6: 280"] and key[2][1] != key[3][1]
    many = F.key_of(np.arange(40))
    assert len(many) == F.KEY_MOST + 2 and many[-1][0] == f"and {40 - F.KEY_MOST} more"


def test_every_large_piece_is_laid_out_and_none_lies_on_another():
    def ring(first, count):
        return [[first + at, first + (at + 1) % count] for at in range(count)]

    edges = np.array(ring(0, 40) + ring(40, 30) + ring(70, 20) + [[90, 91]], dtype=np.int64)
    laid = F.layouts([{"sweeps": 1, "edges": np.sort(edges, axis=1), "energy": 0.0, "proposed": 1, "accepted": 0}], 96)[0]["place"]
    parts = [laid[0:40], laid[40:70], laid[70:90]]
    middles = [part.mean(0) for part in parts]
    reaches = [np.linalg.norm(part - middle, axis=1).max() for part, middle in zip(parts, middles, strict=True)]
    for one in range(3):
        for other in range(one + 1, 3):
            assert np.linalg.norm(middles[one] - middles[other]) > reaches[one] + reaches[other]
    lengths = np.linalg.norm(laid[edges[:90, 0]] - laid[edges[:90, 1]], axis=1)
    assert lengths.max() < 1.5 * lengths.min(), "a link is as long in a small piece as in the largest"
    assert np.abs(laid[:90]).max() <= 0.80 + 1e-9 and np.linalg.norm(laid[92]) > 0.9
