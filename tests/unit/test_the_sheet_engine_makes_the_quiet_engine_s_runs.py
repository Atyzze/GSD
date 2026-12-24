from __future__ import annotations

import copy
import itertools
import math
import random

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.research import sheet_moves as S

NEEDS_IT = pytest.mark.skipif(bool(S.lacking()), reason=f"this processor lacks {', '.join(S.lacking())}")
OTHERS = ["triangle_count", "triangle_edge_overlap", "square_count", "square_edge_overlap", "induced_square_count"]


def _law(terms, *, beta=4.0, cold=False, locality=0.0, mix=(0.425, 0.425, 0.15)):
    return {"dsl_version": 1, "init": "empty", "terms": [{"op": op, "params": params, "coeff": {"c0": weight, "scale": "one"}} for op, params, weight in terms],
            "dynamics": {"kind": "equilibrium", "beta": beta, "zero_temperature": cold, "locality": locality, "sweeps": 250, "move_mix": dict(zip(("add", "delete", "swap"), mix, strict=True))}}


SQUARES = _law([("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0), ("square_edge_overlap", {}, 1.0)])
TRIANGLES = _law([("degree_anchor", {"k": 5}, 1.0), ("induced_square_count", {}, 1.0), ("square_count", {}, -1.0), ("triangle_count", {}, -9.0), ("triangle_edge_overlap", {}, 3.0)])


def _near(draw):
    law, kind = copy.deepcopy(draw.choice([SQUARES, TRIANGLES])), draw.choice(["same", "whole", "half", "decimal", "random"])
    for term in law["terms"]:
        held = term["coeff"]
        told = {"same": held["c0"], "whole": held["c0"] + draw.choice([-1, 0, 1]), "half": held["c0"] + draw.choice([-0.5, 0.25, 0.5]), "decimal": round(held["c0"] * draw.uniform(0.6, 1.4), 2), "random": round(draw.uniform(-1, 1), 3)}[kind]
        held["c0"] = float(told or 1.0)
    if kind != "same" and draw.random() < 0.5:
        op = draw.choice([op for op in OTHERS if op not in {term["op"] for term in law["terms"]}])
        law["terms"].append({"op": op, "params": {}, "coeff": {"c0": round(draw.uniform(0.1, 1), draw.choice([1, 2])), "scale": "one"}})
    law["dynamics"].update(beta=draw.choice([4.0, 2.5, 1.0, 0.1]), zero_temperature=draw.random() < 0.15, locality=draw.choice([0.0, 0.0, 0.3]))
    if draw.random() < 0.3:
        law["dynamics"]["move_mix"] = dict(zip(("add", "delete", "swap"), draw.choice([(0.5, 0.5, 0.0), (0.3, 0.3, 0.4), (0.0, 0.5, 0.5), (0.5, 0.0, 0.5)]), strict=True))
    return law


def _graph(draw, n, links_a_node):
    return [pair for pair in itertools.combinations(range(n), 2) if draw.random() < links_a_node / n]


def _pair(pair):
    return tuple(sorted(pair))


def _named(moves):
    found = {}
    for move in moves:
        name = _pair(move["toggle"]) if "toggle" in move else (frozenset(map(_pair, move["off"])), frozenset(map(_pair, move["on"])))
        assert name not in found, "a move is held once"
        found[name] = (move["change"], move["chance"])
    return found


def _same(one, other):
    assert {key: value for key, value in one.items() if key not in ("contract", "weighed", "edges")} == {key: value for key, value in other.items() if key not in ("contract", "weighed", "edges")}
    assert sorted(map(_pair, one["edges"])) == sorted(map(_pair, other["edges"]))


@NEEDS_IT
@pytest.mark.parametrize("law", [SQUARES, TRIANGLES], ids=["squares", "triangles"])
def test_it_holds_the_same_moves_each_with_the_same_change_and_chance(law):
    draw = random.Random(3)
    S.let_go()
    for n, links in itertools.product((5, 12, 33, 64, 90), (1, 3, 4, 5)):
        edges = _graph(draw, n, links)
        assert _named(S.moves(law, n, edges)) == _named(Q.moves(law, n, edges)), (n, links)
    for seed in range(2):
        grown = Q.run(law, 64, [], seed, moves_to=1e18, most=700)["edges"]
        assert _named(S.moves(law, 64, grown)) == _named(Q.moves(law, 64, grown)) != {}
    assert S.told(64) == {"weighed": S.told(64)["weighed"], "handed_back": 0} and S.told(64)["weighed"] > 2, "weighed by its own rows, and none by the quiet engine in its place"


@NEEDS_IT
@pytest.mark.parametrize("mix", [(0.0, 0.5, 0.5), (0.5, 0.0, 0.5), (0.0, 0.0, 1.0), (0.5, 0.5, 0.0)])
def test_so_it_does_where_a_kind_of_move_is_never_asked_for(mix):
    draw = random.Random(21)
    for law, locality, cold, n in itertools.product((SQUARES, TRIANGLES), (0.0, 0.4), (False, True), (14, 64)):
        law = copy.deepcopy(law)
        law["dynamics"].update(locality=locality, zero_temperature=cold, move_mix=dict(zip(("add", "delete", "swap"), mix, strict=True)))
        edges = _graph(draw, n, 5)
        assert _named(S.moves(law, n, edges)) == _named(Q.moves(law, n, edges)), (locality, cold, n)
        _same(Q.run(law, n, edges, 3, moves_to=1e12, most=20, log=True), S.run(law, n, edges, 3, moves_to=1e12, most=20, log=True))


@NEEDS_IT
@pytest.mark.parametrize("trial", range(6))
def test_what_an_exchange_changes_is_what_a_whole_count_says(trial):
    draw = random.Random(50 + trial)
    law, n = _law([(op, {}, float(draw.choice([-3, -2, -1, 1, 2, 3]))) for op in draw.sample(OTHERS, 3)], beta=0.02), 11
    edges = _graph(draw, n, [3, 5][trial % 2])
    here, held = E.configuration_energy(law, n, edges), _named(S.moves(law, n, edges))
    assert dsl.validate(law, complexity_budget=99) == [] and len(held) > 60
    for name, (change, _chance) in held.items():
        if isinstance(name[0], frozenset):
            then = [pair for pair in edges if pair not in name[0]] + sorted(name[1])
        else:
            then = [pair for pair in edges if pair != name] if name in edges else [*edges, name]
        assert change == pytest.approx(E.configuration_energy(law, n, then) - here, abs=1e-9)


@NEEDS_IT
@pytest.mark.parametrize("law", [SQUARES, TRIANGLES], ids=["squares", "triangles"])
def test_its_runs_are_the_quiet_engine_s_to_the_last_bit(law):
    edges, last = [], 0.0
    for part in range(2):
        given = {"moves_to": 1e18, "last": last, "most": 500, "log": True, "marks": [last + 10.0 ** power for power in range(3, 9)]}
        old, new = Q.run(law, 64, edges, 7, **given), S.run(law, 64, edges, 7, **given)
        _same(old, new)
        assert new["events"] == 500 and new["contract"] == S.CONTRACT and part <= 1
        edges, last = new["edges"], new["last"]
    assert new["weighed"] < 500, "a graph come back to is not weighed again"


@NEEDS_IT
@pytest.mark.parametrize("trial", range(24))
def test_so_are_those_of_laws_near_them(trial):
    draw = random.Random(700 + trial)
    law, n = _near(draw), draw.choice([2, 7, 16, 30, 64])
    given = {"moves_to": draw.choice([1e18, 2e4 * n]), "last": draw.choice([0.0, 99.0]), "most": 60, "log": True, **draw.choice([{}, {"cap": 4.5}, {"most_edges": 2 * n}])}
    edges = _graph(draw, n, draw.choice([0, 3, 5]))
    S.let_go()
    _same(Q.run(law, n, edges, trial, **given), S.run(law, n, edges, trial, **given))


@NEEDS_IT
@pytest.mark.parametrize("n", [100, 256])
def test_and_those_of_larger_graphs(n):
    draw = random.Random(n)
    for law in (SQUARES, TRIANGLES, _law([("degree_anchor", {"k": 4}, 2.6), ("square_count", {}, -2.3), ("square_edge_overlap", {}, 0.35)], beta=2.0)):
        edges = Q.run(law, n, _graph(draw, n, 3), 1, moves_to=1e18, most=60)["edges"]
        S.let_go()
        _same(Q.run(law, n, edges, 5, moves_to=1e18, most=25, log=True), S.run(law, n, edges, 5, moves_to=1e18, most=25, log=True))
        assert S.told(n)["handed_back"] == 0


@NEEDS_IT
@pytest.mark.parametrize("law", [SQUARES, TRIANGLES], ids=["squares", "triangles"])
def test_after_every_change_its_moves_are_the_quiet_engine_s_bucket_by_bucket(law):
    edges = S.run(law, 64, [], 4, moves_to=1e18, most=400)["edges"]
    checked = S.run(law, 64, edges, 4, moves_to=1e18, most=60, check=True)
    assert checked["events"] == 60 and checked["ended"] == "events"


@NEEDS_IT
def test_a_run_cut_anywhere_is_the_same_run():
    draw = random.Random(9)
    whole = S.run(SQUARES, 40, [], 3, moves_to=1e18, most=400, log=True)
    edges, last, told = [], 0.0, []
    while len(told) < 400:
        if draw.random() < 0.5:
            S.let_go()
        part = S.run(SQUARES, 40, draw.sample([tuple(draw.sample(pair, 2)) for pair in edges], len(edges)), 3, moves_to=1e18, last=last, most=min(draw.randrange(1, 90), 400 - len(told)), log=True)
        edges, last, told = part["edges"], part["last"], told + part["log"]
    assert told == whole["log"] and last == whole["last"] and sorted(edges) == sorted(whole["edges"])


@NEEDS_IT
def test_a_graph_too_dense_for_its_rows_is_weighed_by_the_quiet_engine_and_the_run_is_the_same():
    law, draw = _law([("square_edge_overlap", {}, 1.0), ("edge_count", {}, 3.0), ("triangle_count", {}, -1.0)], beta=0.5), random.Random(2)
    edges = _graph(draw, 20, 9)
    S.let_go()
    _same(Q.run(law, 20, edges, 6, moves_to=1e18, most=80, log=True), S.run(law, 20, edges, 6, moves_to=1e18, most=80, log=True))
    told = S.told(20)
    assert 0 < told["handed_back"] < told["weighed"], "it starts too dense, thins out, and goes on by its own rows"


@NEEDS_IT
def test_a_thin_graph_with_a_dense_clump_is_followed_change_by_change():
    law, draw = _law([("square_edge_overlap", {}, -0.015625), ("degree_anchor", {"k": 3}, 0.25)], beta=0.6, mix=(0.05, 0.05, 0.9)), random.Random(5)
    edges = [pair for pair in itertools.combinations(range(60), 2) if pair[1] < 11 or draw.random() < 0.05]
    S.let_go()
    old, new = (engine.run(law, 60, edges, 8, moves_to=1e18, most=30, log=True) for engine in (Q, S))
    _same(old, new)
    assert S.told(60)["handed_back"] == S.told(60)["weighed"] == 31 and sum(move[0] == 2 and min(move[1:]) > 10 for _at, _change, move in new["log"]) > 3


@NEEDS_IT
def test_the_plainer_instructions_make_the_same_run(monkeypatch):
    whole = [S.run(law, 64, [], 2, moves_to=1e18, most=250, log=True) for law in (SQUARES, TRIANGLES)]
    monkeypatch.setenv(S.PLAIN, "1")
    assert S._held_by(64) is S._library(64, False)
    assert [S.run(law, 64, [], 2, moves_to=1e18, most=250, log=True) for law in (SQUARES, TRIANGLES)] == whole


@NEEDS_IT
def test_the_chance_of_the_next_move_is_the_quiet_engine_s():
    draw = random.Random(12)
    for law, n in itertools.product((SQUARES, TRIANGLES, _near(draw)), (20, 64)):
        edges = _graph(draw, n, 4)
        chance = S.chance(law, n, edges)
        assert chance == Q.chance(law, n, edges) == S.chance(law, n, draw.sample(edges, len(edges)))
        assert chance == pytest.approx(math.fsum(move["chance"] for move in S.moves(law, n, edges)), rel=1e-9)


@NEEDS_IT
def test_a_stop_is_heard(tmp_path):
    stop = tmp_path / "stop"
    stop.touch()
    found = S.run(TRIANGLES, 64, [], 1, moves_to=1e300, stop_file=stop)
    assert found["ended"] == "stopped" and found["events"] > 0


@NEEDS_IT
def test_letting_go_builds_nothing(monkeypatch):
    S.moves(SQUARES, 12, [])
    monkeypatch.setattr(S, "_library", lambda *_a: pytest.fail("a size nobody used is not compiled to be let go"))
    S.let_go()


def test_it_is_offered_only_where_the_processor_and_the_law_allow_it(tmp_path, monkeypatch):
    gradient = _law([("degree_neighbor_gradient", {}, 1.0)])
    said = tmp_path / "cpuinfo"
    said.write_text("processor\t: 0\nflags\t\t: fpu sse2 avx512f popcnt bmi1\n", encoding="utf-8")
    assert S.lacking(str(said)) == ("avx512bw", "avx512dq", "avx512vl") and S.lacking(str(tmp_path / "none")) == S.NEEDS
    said.write_text(f"flags\t\t: {' '.join(S.NEEDS)}\n", encoding="utf-8")
    S.lacking.cache_clear()
    assert S.lacking(str(said)) == () and S.lacking(str(said), S.QUICKER) == S.QUICKER
    S.lacking.cache_clear()
    monkeypatch.setattr(S, "lacking", lambda *_a, **_k: ())
    assert S.covers(SQUARES, 64) and S.covers(TRIANGLES, 256) and not S.covers(SQUARES, 257) and not S.covers(gradient, 64)
    monkeypatch.setattr(S, "lacking", lambda *_a, **_k: ("avx512bw",))
    assert not S.covers(SQUARES, 64)
    with pytest.raises(ValueError, match="does not make this law's runs"):
        S.run(SQUARES, 64, [], 1, moves_to=10)
