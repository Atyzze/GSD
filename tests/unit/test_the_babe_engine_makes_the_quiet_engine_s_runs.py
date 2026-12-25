from __future__ import annotations

import copy
import itertools
import random

import pytest

from graph_scale_dynamics.research import babe_moves as B
from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.research import sheet_moves as S

NEEDS_IT = pytest.mark.skipif(bool(S.lacking()), reason=f"this processor lacks {', '.join(S.lacking())}")
BABE = {"dsl_version": 1, "init": "empty", "terms": [{"op": op, "params": params, "coeff": {"c0": weight, "scale": "one"}} for op, params, weight in
                                                    (("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0), ("square_edge_overlap", {}, 1.0))],
        "dynamics": {"kind": "equilibrium", "beta": 4.0, "zero_temperature": False, "locality": 0.0, "sweeps": 250, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}}


def _near(draw):
    law, kind = copy.deepcopy(BABE), draw.choice(["same", "same", "anchor", "more", "colder", "at_rest", "mix"])
    if kind == "anchor":
        law["terms"][0].update(params={"k": draw.choice([3, 5])}, coeff={"c0": float(draw.choice([2, 4, 8])), "scale": "one"})
    if kind == "more":
        law["terms"].append({"op": draw.choice(["degree_square_sum", "edge_count"]), "params": {}, "coeff": {"c0": float(draw.choice([-1, 1, 2])), "scale": "one"}})
    if kind == "colder":
        law["dynamics"]["beta"] = draw.choice([3.75, 6.0])
    law["dynamics"]["zero_temperature"] = kind == "at_rest"
    if kind == "mix":
        law["dynamics"]["move_mix"] = dict(zip(("add", "delete", "swap"), draw.choice([(0.3, 0.3, 0.4), (0.5, 0.5, 0.0), (0.0, 0.5, 0.5)]), strict=True))
    return law


def _start(draw, n):
    if draw.random() < 0.6:
        links = draw.choice([0, 1, 2, 3, 4, 4.5])
        return [pair for pair in itertools.combinations(range(n), 2) if draw.random() < links / n]
    side = int(n ** 0.5)
    whole = {tuple(sorted((i, j))) for i in range(side * side) for j in ((i // side) * side + (i % side + 1) % side, (i + side) % (side * side)) if i != j}
    return sorted(pair for pair in whole if draw.random() < 0.93)


def _told(run):
    links = {tuple(sorted(pair)) for pair in run["edges"]}
    return {"links": links, **{key: run[key] for key in ("last", "energy_change", "events", "chance_left", "taken", "ended", "seen", "log")}}


@NEEDS_IT
@pytest.mark.parametrize("trial", range(24))
def test_a_run_of_the_babe_engine_is_the_quiet_engine_s_run_to_the_bit(trial):
    draw = random.Random(trial)
    law, n = _near(draw), draw.choice([6, 9, 16, 33, 64, 120])
    edges, given = _start(draw, n), {"moves_to": draw.choice([1e18, 2e5 * n]), "last": draw.choice([0.0, 777.0]), "most": 60, "log": True}
    if trial % 3 == 0:
        given["marks"] = sorted(draw.uniform(0, 1e5 * n) for _ in range(5))
    assert B.covers(law, n)
    B.let_go()
    assert _told(B.run(law, n, edges, trial, check=trial % 2 == 0, **given)) == _told(Q.run(law, n, edges, trial, **given))


@NEEDS_IT
def test_a_graph_the_babe_engine_cannot_hold_is_run_on_by_the_quiet_engine():
    star = [(0, other) for other in range(1, 10)] + [(20, 21), (21, 22), (22, 23), (20, 23)]
    made, known = (engine.run(BABE, 40, star, 5, moves_to=1e18, most=80, log=True) for engine in (B, Q))
    assert made["handed_back"] >= B.BY_THE_QUIET_ENGINE and made["handed_back"] < 80
    assert _told(made) == _told(known)


@NEEDS_IT
def test_a_run_of_more_changes_than_its_marks_can_count_is_still_the_same_run():
    given = {"moves_to": 1e18, "most": 270_000}
    made, known = (engine.run(BABE, 16, [], 4, **given) for engine in (B, S))
    assert made["events"] == 270_000 and made["handed_back"] == 0
    for key in ("last", "energy_change", "events", "chance_left", "taken", "ended"):
        assert made[key] == known[key], key
    assert {tuple(sorted(pair)) for pair in made["edges"]} == {tuple(sorted(pair)) for pair in known["edges"]}


@NEEDS_IT
def test_the_chance_of_the_next_move_is_the_quiet_engine_s():
    draw = random.Random(3)
    for n in (12, 40, 90):
        edges = _start(draw, n)
        assert B.chance(BABE, n, edges) == pytest.approx(Q.chance(BABE, n, edges), rel=1e-14)


@NEEDS_IT
def test_only_laws_with_the_babe_law_s_squares_are_covered():
    assert B.covers(BABE, 1024) and B.covers(BABE, B.LARGEST) and not B.covers(BABE, B.LARGEST + 1)
    for change in ({"terms": 1, "c0": -5.0}, {"terms": 2, "c0": 2.0}, {"terms": 0, "c0": 5.5}):
        law = copy.deepcopy(BABE)
        law["terms"][change["terms"]]["coeff"]["c0"] = change["c0"]
        assert not B.covers(law, 64)
    for change in ({"beta": 3.0}, {"locality": 0.3}):
        law = copy.deepcopy(BABE)
        law["dynamics"].update(change)
        assert not B.covers(law, 64)
    with pytest.raises(ValueError, match="does not make this law's runs"):
        B.run(law, 64, [], 1, moves_to=10.0)
