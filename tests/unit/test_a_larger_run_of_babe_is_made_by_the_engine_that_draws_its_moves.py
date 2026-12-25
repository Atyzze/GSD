from __future__ import annotations

import random
from types import SimpleNamespace

import pytest

from graph_scale_dynamics.research import babe_draws as D
from graph_scale_dynamics.research import sheet_moves as S
from graph_scale_dynamics.services.worker import drawn_stretches as W
from graph_scale_dynamics.services.worker import engine_registry as R
from graph_scale_dynamics.services.worker import quiet_phase as P
from tests.unit.test_the_edges_of_a_law_are_walked_out_to_and_halved import _spec

pytestmark = pytest.mark.skipif(bool(S.lacking(needs=D.NEEDS)), reason=f"this processor lacks {', '.join(S.lacking(needs=D.NEEDS))}")


def _run(n, seed, sweeps, checkpoint=None, contract=P.DRAWN, **more):
    name = "rust" if R.available_engines()["rust"]["available"] else R.REFERENCE
    return P.simulate_of(name, {P.KEY: contract})(_spec(), n, seed, target_sweeps=sweeps, resume_checkpoint=checkpoint, mean_degree_cap=32.0, only="empty", **more)


def _chain(envelope):
    [chain] = envelope["sampling_checkpoint"]["chains"]
    return chain


def _told(envelope):
    chain = _chain(envelope)
    return {key: chain[key] for key in ("edge_list", "energy", "rng_state", "attempted", "proposed", "accepted", "peak_edge_count")} | {"now": chain["trajectory"][-1]["energy"]} | {key: chain["accounting"][key] for key in ("parts", "counts", "delta_h_log2", "last_decrease_move")}


def test_from_its_first_look_on_a_run_is_made_by_drawing_and_its_record_adds_up():
    made = _chain(_run(300, 5, 9_000))
    quiet = [point for point in made["trajectory"] if P.SINCE in point]
    assert quiet[0][P.SINCE] == 300 * P.FROM_SWEEPS and made["trajectory"][-1][P.STANDS][W.BY] in (W.BY_DRAWS, W.BY_LISTS)
    assert all(abs(point["term_energy_residual"]) < 1e-9 for point in made["trajectory"]) and len(made["edge_list"]) == made["trajectory"][-1]["edges"]
    accepted = {kind: sum(count for name, count in made["accounting"]["counts"].items() if name.startswith(kind) and name.endswith("accepted")) for kind in ("add", "delete", "swap")}
    assert accepted == made["accepted"] and sum(accepted.values()) > 1000 and made["accepted"]["add"] - made["accepted"]["delete"] == len(made["edge_list"])
    assert sum(made["attempted"].values()) == 300 * 9_000 and sum(made["accounting"]["delta_h_log2"]["accepted"].values()) == sum(accepted.values())
    assert made["peak_edge_count"] >= len(made["edge_list"])


@pytest.mark.parametrize("n, sweeps", [(256, 9_000), (300, 9_000), (1100, 2_500)])
def test_a_run_cut_anywhere_is_the_same_run(n, sweeps):
    whole, draw, checkpoint = _run(n, 7, sweeps), random.Random(3), None
    for cut in sorted({draw.randrange(1, sweeps) for _ in range(9)} | {sweeps}):
        part = _run(n, 7, cut, checkpoint)
        checkpoint = part["sampling_checkpoint"]
    assert _told(part) == _told(whole)


def test_a_run_with_a_limit_of_work_as_a_study_s_runs_have_is_drawn_too_and_ends_and_goes_on_at_it():
    weights, drew = [241, 1889, 0, 10, 19, 39], []
    for n, sweeps in ((256, 6_000), (300, 6_000), (1100, 2_500)):
        whole, checkpoint, stops = _run(n, 7, sweeps), None, 0
        P.SPENT.begin()
        assert _told(_run(n, 7, sweeps, work_budget=2 ** 60, work_weights=weights)) == _told(whole)
        drew.append(P.SPENT.said()["quiet"].get(P.made_with(D.CONTRACT), {}).get("changes", 0) > 100)
        while True:
            made = _run(n, 7, sweeps, checkpoint, work_budget=241 * n * sweeps * (stops + 1) // 9 + 1, work_weights=weights)
            checkpoint = made["sampling_checkpoint"]
            if not made.get("stopped"):
                break
            stops += 1
            assert made["termination"]["reason"] == "work_budget"
        assert stops >= 4 and _told(made) == _told(whole)
    assert drew == [True] * 3


def test_a_run_stopped_by_its_file_goes_on_as_if_it_had_not_been(tmp_path):
    whole, stop = _run(300, 9, 6_000), tmp_path / "stop"
    begun = _run(300, 9, 3_000)
    stop.touch()
    held = _run(300, 9, 6_000, begun["sampling_checkpoint"], stop_file=str(stop))
    assert held["stopped"] and held["termination"]["reason"] == "stop_requested"
    assert _told(_run(300, 9, 6_000, held["sampling_checkpoint"])) == _told(whole)


def test_smaller_graphs_and_the_older_contracts_are_made_as_they_were():
    for n in (64, 200):
        assert _told(_run(n, 3, 4_000)) == _told(_run(n, 3, 4_000, contract=P.SOONER))
    assert not W.covers(_spec(), W.LEAST - 1) and W.covers(_spec(), W.LEAST) and not W.covers(_spec(beta=3.0), 1024) and W.covers(_spec(), 4096) and not W.covers(_spec(), W.LARGEST + 1)
    ctx = SimpleNamespace(n=4096, proposal_locality=0.0, candidate_spec=_spec())
    assert [P.covers(ctx, contract) for contract in P.CONTRACTS] == [False, False, True, True, True]


def test_which_engine_goes_on_is_told_from_the_graph_and_a_node_with_too_many_links_goes_to_the_lists():
    side = 20
    sheet = sorted({tuple(sorted((x + side * y, (x + 1) % side + side * y))) for x in range(side) for y in range(side)} | {tuple(sorted((x + side * y, x + side * ((y + 1) % side)))) for x in range(side) for y in range(side)})
    busy = D.run(_spec(), 400, [], 1, moves_to=400 * 2000.0)["edges"]
    assert W.goes_on_by(_spec(), 400, busy) == W.BY_DRAWS and W.goes_on_by(_spec(), 400, sheet) == W.BY_LISTS
    assert W.goes_on_by(_spec(), 400, [(0, other) for other in range(1, 11)]) == W.BY_LISTS


def test_a_stretch_that_meets_a_crowded_node_is_ended_by_the_other_engine(monkeypatch):
    whole, met = D.run, []

    def crowded(spec, n, edges, key, **given):
        made = whole(spec, n, edges, key, **given)
        if given.get("log") == "arrays" and given["moves_to"] > n * 1_500 and not met:
            met.append(1)
            return dict(made, ended="room")
        return made
    monkeypatch.setattr(D, "run", crowded)
    made = _chain(_run(300, 5, 3_000))
    assert met and sum(made["attempted"].values()) == 300 * 3_000 and abs(made["trajectory"][-1]["term_energy_residual"]) < 1e-9
    accepted = sum(count for name, count in made["accounting"]["counts"].items() if name.endswith("accepted"))
    assert accepted == sum(made["accepted"].values())


def test_a_stretch_by_the_lists_that_changes_much_goes_over_to_drawing_at_once_and_a_run_cut_anywhere_is_the_same(monkeypatch):
    told = []

    def by_the_links(_spec, _n, edges):
        told.append(len(edges))
        return W.BY_DRAWS if len(edges) % 3 == 0 else W.BY_LISTS
    monkeypatch.setattr(W, "goes_on_by", by_the_links)
    monkeypatch.setattr(W, "WEIGHED_AGAIN", 7)
    whole, draw, checkpoint = _run(300, 7, 4_000), random.Random(4), None
    [at_looks, weighed] = [len(P.looks(300, 0, 4_000 * 300)), len(told)]
    points = [point["move"] for point in _chain(whole)["trajectory"]]
    assert weighed > at_looks + 5 and points == sorted(set(points)) and abs(_chain(whole)["trajectory"][-1]["term_energy_residual"]) < 1e-9
    for cut in sorted({draw.randrange(1, 4_000) for _ in range(9)} | {4_000}):
        part = _run(300, 7, cut, checkpoint)
        checkpoint = part["sampling_checkpoint"]
    assert _told(part) == _told(whole)


def test_the_share_of_swaps_that_can_be_made_is_the_same_counted_sparsely():
    for n, links in ((40, 60), (90, 400), (30, 1), (30, 0)):
        draw = random.Random(n)
        listed = sorted({tuple(sorted(draw.sample(range(n), 2))) for _ in range(links)})
        ctx = SimpleNamespace(n=n, p_add=0.425, p_del=0.425, p_swap=0.15, locality=0.0)
        dense = P.shares_of(ctx, P.Edges(n, listed))["made"]
        assert 0.15 * P.made_of_swaps(n, listed) == pytest.approx(dense, rel=1e-14)
