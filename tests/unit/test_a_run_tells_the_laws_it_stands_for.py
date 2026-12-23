from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import run_range as K
from tools import known_runs as T

READINGS = Path(__file__).resolve().parents[2] / "graph_scale_dynamics/resources/readings"
GLOBAL = {"move_mix": {"add": 0.35, "delete": 0.35, "swap": 0.3}}
LOCAL = {"move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}, "locality": 0.5}
N, SEED, SWEEPS, STREAM = 64, 3, 60, "a stream of its own"


def _law(*terms, zero=True, beta=1.0, moves=GLOBAL) -> dict:
    dynamics = {"kind": "equilibrium", "beta": beta, "sweeps": 30, **copy.deepcopy(moves), **({"zero_temperature": True} if zero else {})}
    return {"dsl_version": 1, "init": "empty", "dynamics": dynamics,
            "terms": [{"op": op, "params": {} if k is None else {"k": k}, "coeff": {"c0": value, "scale": "one"}}
                      for op, k, value in terms]}


def _given(start: str = "empty") -> dict:
    return dict(T.start_of(N, SEED, start, STREAM), target_sweeps=SWEEPS, identity_fingerprint=STREAM, mean_degree_cap=32.0,
                record_points=8)


def _end(law: dict, start: str = "empty") -> str:
    return T.end_of(E.run_simulation(law, N, SEED, **_given(start)))


LAWS = {
    "at zero temperature": _law(("degree_anchor_abs", 6, 1.0), ("triangle_count", None, -0.7), ("square_count", None, 0.21)),
    "with the squares each edge is in": _law(("square_edge_overlap", None, -0.0645786), ("degree_fourth_sum", None, 0.049584),
                                             ("triangle_edge_overlap", None, -0.00576364)),
    "with local moves": _law(("degree_anchor", 5, 1.0), ("triangle_count", None, -2.3), moves=LOCAL),
    "at a finite temperature": _law(("degree_anchor", 5, 0.8), ("induced_square_count", None, 0.3), zero=False, beta=1.7),
    "at a finite temperature with local moves": _law(("degree_square_sum", None, 0.5), ("edge_count", None, -4.3),
                                                     ("degree_neighbor_gradient", None, 0.05), zero=False, beta=2.0, moves=LOCAL),
}


@pytest.mark.parametrize("name", LAWS)
@pytest.mark.parametrize("start", ["empty", "square"])
def test_a_law_inside_every_edge_runs_the_same_run_and_one_past_an_edge_does_not(name, start):
    law = LAWS[name]
    envelope, found = K.watched(law, N, SEED, **_given(start))
    assert T.end_of(envelope) == _end(law, start), "watching a run changes nothing in it"
    tried = 0
    for place, edge in enumerate(found.edges(law, N)):
        assert edge["from"] is None or edge["from"] <= edge["coupling"]
        assert edge["to"] is None or edge["to"] >= edge["coupling"]
        for end in ("from", "to"):
            if edge[end] is None:
                continue
            for step, same in ((0.999, True), (1.001, False)):
                other = copy.deepcopy(law)
                other["terms"][place]["coeff"]["c0"] = edge["coupling"] + (edge[end] - edge["coupling"]) * step
                said = found.of(other, N)
                if said == K.UNSURE:
                    continue
                assert (said == K.SAME) is same, (name, start, edge, end, step)
                if same:
                    assert _end(other, start) == _end(law, start), (name, start, edge, end)
                    tried += 1
    assert tried


def test_other_moves_or_another_temperature_are_never_told():
    law = LAWS["at zero temperature"]
    _envelope, found = K.watched(law, N, SEED, **_given())
    assert found.of(law, N) in (K.SAME, K.UNSURE)
    for change in ({"locality": 0.1}, {"zero_temperature": False}, {"move_mix": {"add": 0.3, "delete": 0.3, "swap": 0.4}}):
        assert found.of(dict(law, dynamics=dict(law["dynamics"], **change)), N) == K.OTHER


def test_a_law_with_a_term_the_run_did_not_count_is_never_told_and_one_with_fewer_can_be():
    many = _law(("degree_anchor", 6, 1.0), ("triangle_count", None, -0.05))
    alone = _law(("degree_anchor", 6, 3.0))
    _envelope, of_many = K.watched(many, N, SEED, **_given())
    _envelope, of_alone = K.watched(alone, N, SEED, **_given())
    assert of_alone.of(many, N) == K.UNCOUNTED
    assert (of_many.of(alone, N) == K.SAME) is (_end(alone) == _end(many))


def test_a_blind_draw_is_told_with_no_wrong_call():
    cell = {"name": "a few", "search_seed": 4, "n": N, "seed": SEED, "sweeps": 60, "laws": 12, "zero_temperature": True, "moves": GLOBAL}
    rows = T.of_a_start(cell, "empty", STREAM, 32.0)["rows"]
    assert any(row["told"] for row in rows)
    assert all(row["right"] for row in rows)


def test_a_list_is_condensed_to_the_laws_that_run_differently():
    one, same, other = (_law(("degree_anchor", 6, value)) for value in (1.0, 2.5, -1.0))
    other["terms"][0]["coeff"]["c0"] = 1.0
    other["terms"][0]["params"]["k"] = 3
    found = T.condensed([one, same, other], N, SEED, 60, GLOBAL, 1)
    assert found["zero temperature"] == {"laws": 3, "different": 2, "share_a_run": 2, "largest": [2, 1]}


def test_the_reading_is_judged_by_the_criterion_that_was_committed_before_it():
    criterion = READINGS / "known_runs_criterion_2.json"
    first = json.loads((READINGS / "known_runs_judged_1.json").read_text(encoding="utf-8"))
    assert not first["holds"]["no_wrong_call"] and first["what_went_wrong"], "the first test failed and says why"
    held = READINGS / "known_runs_judged_2.json"
    if not held.is_file():
        return
    found = json.loads(held.read_text(encoding="utf-8"))
    assert found["criterion_sha256"] == hashlib.sha256(criterion.read_bytes()).hexdigest()
    assert found["holds"] == T.judged(json.loads(criterion.read_text(encoding="utf-8")), found["cells"])
