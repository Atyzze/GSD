from __future__ import annotations

import pytest

from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.research import sheet_moves as S
from graph_scale_dynamics.services.worker import quiet_engines as W

FOREVER = 1e9
here = pytest.mark.skipif(bool(S.lacking()), reason=f"this processor lacks {', '.join(S.lacking())}")


def _spec(swap: float = 0.15, beta: float = 4.0) -> dict:
    term = lambda op, c0, **params: {"op": op, "params": params, "coeff": {"c0": c0, "scale": "one"}}
    return {"dsl_version": 1, "init": "empty", "terms": [term("degree_anchor", 5.0, k=4), term("induced_square_count", -6.0), term("square_edge_overlap", 1.0)],
            "dynamics": {"kind": "equilibrium", "beta": beta, "sweeps": 250, "locality": 0.0, "move_mix": {"add": (1 - swap) / 2, "delete": (1 - swap) / 2, "swap": swap}}}


@pytest.fixture(autouse=True)
def _fresh():
    W.forget()
    yield
    W.forget()


def _in_parts(engine, parts: int, most: int, **more) -> tuple[list, dict]:
    log, edges, last = [], [], 0.0
    for _ in range(parts):
        made = engine.run(_spec(), 64, edges, 11, moves_to=1e18, last=last, most=most, seconds=FOREVER, log=True, **more)
        log, edges, last = log + made["log"], made["edges"], made["last"]
    return log, made


@here
def test_the_run_that_changes_engines_is_the_quiet_engine_s_run():
    known, end = _in_parts(Q, 4, 150)
    made, other = [], None
    edges, last = [], 0.0
    while len(made) < len(known):
        other = W.run(_spec(), 64, edges, 11, moves_to=1e18, last=last, most=min(150, len(known) - len(made)), seconds=FOREVER, log=True)
        made, edges, last = made + other["log"], other["edges"], other["last"]
    assert made == known and {tuple(sorted(pair)) for pair in edges} == {tuple(sorted(pair)) for pair in end["edges"]} and last == end["last"]
    assert other["contract"] == S.CONTRACT and W.left() is None


@here
def test_each_law_and_size_is_compared_once_and_then_left_to_the_sheet_engine(monkeypatch):
    asked, whole = [], Q.run
    monkeypatch.setattr(Q, "run", lambda *a, **k: asked.append((a[1], k["most"])) or whole(*a, **k))
    for spec, n in ((_spec(), 64), (_spec(), 64), (_spec(0.3), 64), (_spec(), 40)):
        W.run(spec, n, [], 3, moves_to=1e18, most=200, seconds=FOREVER, log=True)
    assert asked == [(64, W.COMPARED), (64, W.COMPARED), (40, W.COMPARED)]


@here
@pytest.mark.parametrize("wrong", [{"events": 23}, {"last": 1.0}, {"chance_left": 0.5}, "log", "edges"])
def test_a_sheet_engine_that_makes_another_run_is_left_and_the_record_says_so(monkeypatch, wrong):
    whole = S.run

    def broken(*a, **k):
        made = whole(*a, **k)
        if wrong == "log":
            when, change, move = made["log"][5]
            return dict(made, log=[*made["log"][:5], (when + 1, change, move), *made["log"][6:]])
        return dict(made, edges=made["edges"][1:]) if wrong == "edges" else dict(made, **wrong)
    monkeypatch.setattr(S, "run", broken)
    monkeypatch.setattr(W, "MAKERS", (S,))
    known = Q.run(_spec(), 64, [], 3, moves_to=1e18, most=W.COMPARED, log=True)
    made = W.run(_spec(), 64, [], 3, moves_to=1e18, most=500, seconds=FOREVER, log=True)
    assert made["contract"] == Q.CONTRACT and made["log"] == known["log"] and "not the quiet engine's" in W.left()
    assert W.of(_spec(), 64) is Q and W.chance(_spec(), 64, [])[1] == Q.CONTRACT
    from graph_scale_dynamics.services.worker import quiet_phase as P
    assert P.Effort().said()["left_out"] == W.left()


def test_where_the_sheet_engine_cannot_be_built_the_quiet_engine_makes_the_run(monkeypatch):
    def cannot(*_a, **_k):
        raise RuntimeError("the sheet engine did not compile")
    monkeypatch.setattr(W, "MAKERS", (S,))
    monkeypatch.setattr(S, "covers", lambda spec, n: n <= S.LARGEST)
    monkeypatch.setattr(S, "run", cannot)
    monkeypatch.setattr(S, "chance", cannot)
    assert W.run(_spec(), 64, [], 3, moves_to=1e18, most=9, seconds=FOREVER, log=True)["contract"] == Q.CONTRACT and "did not compile" in W.left()
    W.forget()
    assert W.chance(_spec(), 64, []) == (Q.chance(_spec(), 64, []), Q.CONTRACT) and "did not compile" in W.left()


def test_a_processor_or_a_size_without_it_goes_on_as_before(monkeypatch):
    monkeypatch.setattr(W, "MAKERS", (S,))
    assert W.of(_spec(), S.LARGEST + 1) is Q
    monkeypatch.setattr(S, "lacking", lambda *a, **k: ("avx512bw",))
    assert W.of(_spec(), 64) is Q and W.left() is None


@here
def test_above_the_sheet_engine_s_sizes_the_babe_engine_makes_the_runs_of_the_laws_it_covers(monkeypatch):
    from graph_scale_dynamics.research import babe_moves as B
    law = _spec()
    assert W.of(law, 64) is S and W.of(law, 300) is B is W.of(law, 1024) and W.of(_spec(beta=2.0), 1024) is Q
    asked, whole = [], Q.run
    monkeypatch.setattr(Q, "run", lambda *a, **k: asked.append((a[1], k["most"])) or whole(*a, **k))
    known = Q.run(law, 300, [], 5, moves_to=1e18, most=400, log=True)
    made = W.run(law, 300, [], 5, moves_to=1e18, most=W.COMPARED, seconds=FOREVER, log=True)
    more = W.run(law, 300, made["edges"], 5, moves_to=1e18, last=made["last"], most=400 - W.COMPARED, seconds=FOREVER, log=True)
    assert asked == [(300, 400), (300, W.COMPARED)] and more["contract"] == B.CONTRACT and made["log"] + more["log"] == known["log"] and W.left() is None


@here
def test_a_babe_engine_that_makes_another_run_is_left_alone_and_the_sheet_engine_is_kept(monkeypatch):
    from graph_scale_dynamics.research import babe_moves as B
    whole = B.run
    monkeypatch.setattr(B, "run", lambda *a, **k: dict(whole(*a, **k), last=1.0))
    assert W.run(_spec(), 300, [], 5, moves_to=1e18, most=100, seconds=FOREVER, log=True)["contract"] == Q.CONTRACT
    assert W.of(_spec(), 300) is Q and W.of(_spec(), 64) is S and "not the quiet engine's" in W.left()
