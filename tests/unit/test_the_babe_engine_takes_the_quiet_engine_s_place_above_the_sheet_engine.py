from __future__ import annotations

import pytest

from graph_scale_dynamics.research import babe_moves as B
from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.research import sheet_moves as S
from graph_scale_dynamics.services.worker import engine_registry as R
from graph_scale_dynamics.services.worker import quiet_engines as W

here = pytest.mark.skipif(bool(S.lacking()), reason=f"this processor lacks {', '.join(S.lacking())}")


def _term(op: str, c0: float, **params) -> dict:
    return {"op": op, "params": params, "coeff": {"c0": c0, "scale": "one"}}


def _law(anchor: float = 5.0, k: int = 4, beta: float = 4.0, swaps: float = 0.15, more=(), **dynamics) -> dict:
    return {"dsl_version": 1, "init": "empty", "terms": [_term("degree_anchor", anchor, k=k), _term("induced_square_count", -6.0), _term("square_edge_overlap", 1.0), *more],
            "dynamics": {"kind": "equilibrium", "beta": beta, "sweeps": 250, "locality": 0.0, "move_mix": {"add": (1 - swaps) / 2, "delete": (1 - swaps) / 2, "swap": swaps}, **dynamics}}


def _grown(law: dict, n: int, sweeps: int) -> list:
    made = R.simulate_of("vector" if R.available_engines()["vector"]["available"] else R.REFERENCE)(law, n, 3, target_sweeps=sweeps, only="empty", mean_degree_cap=32.0)
    return [tuple(edge) for edge in made["sampling_checkpoint"]["chains"][0]["edge_list"]]


@here
@pytest.mark.parametrize("law, n, sweeps", [(_law(), 1024, 1000), (_law(), 300, 50), (_law(7.0, beta=5.0, swaps=0.5), 512, 300), (_law(3.0, k=5), 260, 400), (_law(more=[_term("degree_square_sum", 1.0)]), 300, 200),
                                            (_law(zero_temperature=True), 400, 300), (_law(), 64, 2000)])
def test_every_change_is_the_quiet_engine_s_at_the_same_try_for_the_same_price(law, n, sweeps):
    edges = _grown(law, n, sweeps)
    known, made = (engine.run(law, n, edges, 77, moves_to=1e17, most=120, cap=32.0, log=True) for engine in (Q, B))
    assert known["log"] == made["log"] and W.same(made, known) and made["taken"] == known["taken"]
    assert B.chance(law, n, made["edges"]) == Q.chance(law, n, made["edges"])


@here
def test_what_it_holds_after_many_changes_is_what_it_would_count_afresh():
    law = _law()
    made = B.run(law, 300, _grown(law, 300, 500), 5, moves_to=1e17, most=1500, cap=32.0, check=True)
    assert made["events"] == 1500


def test_it_covers_the_law_it_was_made_for_and_those_that_differ_in_what_a_degree_costs(monkeypatch):
    monkeypatch.setattr(S, "lacking", lambda *a, **k: ())
    assert B.covers(_law(), 1024) and B.covers(_law(15.0, k=3), 1024) and B.covers(_law(more=[_term("degree_cube_sum", 1.0)]), 64)
    assert not B.covers(_law(), B.LARGEST + 1) and not B.covers(_law(beta=3.5), 1024) and not B.covers(_law(5.5), 1024) and not B.covers(_law(locality=0.1), 1024) and not B.covers(_law(more=[_term("triangle_count", -1.0)]), 1024)
    monkeypatch.setattr(S, "lacking", lambda *a, **k: ("avx512bw",))
    assert not B.covers(_law(), 1024)


@here
def test_the_numbers_it_marks_places_with_begin_anew_before_they_run_out(monkeypatch):
    law, edges = _law(), _grown(_law(), 300, 200)
    known = Q.run(law, 300, edges, 9, moves_to=1e17, most=200, cap=32.0, log=True)
    monkeypatch.setattr(B, "FLAGS", (*B.FLAGS, "-DMARKS_MOST=30000"))
    B._library.cache_clear()
    try:
        assert W.same(B.run(law, 300, edges, 9, moves_to=1e17, most=200, cap=32.0, log=True), known), "after 262,144 changes in one go they ran over, and a run went astray (1151)"
    finally:
        B.let_go()
        B._library.cache_clear()


def test_where_both_can_the_sheet_engine_makes_the_smaller_graphs_and_the_babe_engine_the_larger(monkeypatch):
    monkeypatch.setattr(S, "lacking", lambda *a, **k: ())
    W.forget()
    assert [W.of(_law(), n) for n in (64, 128, 129, 256, 257, 1024)] == [S, S, B, B, B, B]
    other = _law(more=[_term("triangle_count", -1.0)])
    assert not B.covers(other, 256) and W.of(other, 256) is (S if S.covers(other, 256) else Q)
