from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.operations import compressed_classes as C
from graph_scale_dynamics.operations import paper_keepers as P

KEEPS_TRIANGLES = {"dsl_version": 1, "init": "empty",
                   "dynamics": {"beta": 0.182904, "kind": "equilibrium", "locality": 0.572025,
                                "move_mix": {"add": 0.145285, "delete": 0.145285, "swap": 0.70943}, "sweeps": 30,
                                "zero_temperature": True},
                   "terms": [{"coeff": {"c0": 0.00770480625, "scale": "one"}, "op": "degree_fourth_sum", "params": {}},
                             {"coeff": {"c0": 0.39482990625, "scale": "one"}, "op": "degree_neighbor_gradient",
                              "params": {}},
                             {"coeff": {"c0": 7.2160904375, "scale": "one"}, "op": "induced_square_count",
                              "params": {}}]}
FOUR = {"dsl_version": 1, "init": "empty",
        "dynamics": {"beta": 1.0, "kind": "equilibrium", "locality": 0.3, "zero_temperature": True,
                     "move_mix": {"add": 0.25, "delete": 0.25, "swap": 0.5}, "sweeps": 30},
        "terms": [{"coeff": {"c0": 5.0, "scale": "one"}, "op": "degree_anchor", "params": {"k": 4}},
                  {"coeff": {"c0": -1.0, "scale": "one"}, "op": "square_count", "params": {}}]}


def _law(raw: dict, **dynamics) -> dict:
    spec = json.loads(json.dumps(raw))
    spec["dynamics"].update(dynamics)
    return dsl.normalize(spec)


def test_a_lattice_no_move_lowers_or_holds_is_a_strict_minimum_and_kept_on_paper():
    read = P.read_law(_law(KEEPS_TRIANGLES), 64, ("triangular",))
    held = read["lattices"]["triangular"]
    assert held["verdict"] == P.STRICT and min(held["lowest"].values()) > 0 and read["kept"] == ["triangular"]
    assert held["moves"] == {"delete": 6, "add": 57, "swap": 1920}, "every move from one node of a lattice the same everywhere"


def test_a_move_downhill_or_a_level_move_is_said_and_the_lattice_not_called_kept():
    read = P.read_law(_law(FOUR), 64, ("square", "triangular"))
    assert read["lattices"]["triangular"]["verdict"] == P.DOWNHILL and read["lattices"]["triangular"]["downhill"]["delete"] == 6
    assert read["lattices"]["square"]["verdict"] == P.NEUTRAL and read["lattices"]["square"]["level"]["swap"] > 0
    assert read["kept"] == []
    only = _law(FOUR, move_mix={"add": 0.0, "delete": 0.0, "swap": 1.0})
    assert P.moves_from_a_node(only, "triangular", 64)["moves"]["delete"] == 0, "a move the law never proposes is not read"
    assert P.read_law(_law(FOUR, zero_temperature=False), 64, ("square",))["kept"] is None, (
        "above zero temperature a level or uphill move can be taken: the paper calls nothing kept")


def test_each_rule_is_scored_against_what_the_fleet_recorded():
    strict = {"verdict": P.STRICT, "downhill": {}, "level": {}}
    thinned = {"verdict": P.DOWNHILL, "downhill": {"delete": 3}, "level": {}}
    rewired = {"verdict": P.DOWNHILL, "downhill": {"swap": 2}, "level": {}}
    rows = [{"recorded": {"square": "kept", "bcc": "kept", "fcc": "dark", "cubic": "kept"},
             "paper": {"zero_temperature": True, "lattices": {"square": strict, "bcc": thinned, "fcc": rewired,
                                                              "cubic": rewired}}},
            {"recorded": {"square": "empty"}, "paper": {"zero_temperature": True, "lattices": {"square": strict}}},
            {"recorded": {"square": "kept"}, "paper": {"zero_temperature": False, "lattices": {"square": strict}}}]
    found = P.scored(rows)
    assert {k: found["strict"][k] for k in ("tp", "fp", "fn", "tn")} == {"tp": 1, "fp": 1, "fn": 2, "tn": 1}
    assert found["strict"]["precision"] == 0.5 and found["shape"]["tp"] == 2 and found["shape"]["recall"] == 0.6667
    assert "of 5 law and lattice pairs at zero temperature" in P.words(found)
    with pytest.raises(ValueError, match="no rule"):
        P.predicts(strict, "nearly")


def _conditions(states: dict, above: dict | None = None, numbers: dict | None = None, n: int = 4096) -> dict:
    return {"n": n, "starts": {s: {"state": v, **((numbers or {}).get(s, {}).get("read") or {})} for s, v in states.items()},
            "numbers": {s: v.get("numbers", {}) for s, v in (numbers or {}).items()},
            "above": {"read": above is not None, "states": above or {}}}


def test_a_zone_is_named_by_its_role_and_the_lattices_it_keeps_from_the_words_that_hold_at_two_sizes():
    keeps = {"empty": "dark", "given": "dark", "bcc": "kept", "tesseract": "kept", "square": "dark"}
    assert C.role_of(keeps) == C.KEEPS and C.signature_of(keeps) == ("bcc", "tesseract")
    assert C.role_of(dict(keeps, square="another")) == C.CHANGES
    assert C.role_of(dict(keeps, given="a line", square="another")) == C.MAKES_A_LINE
    assert C.role_of(dict(keeps, square="a line")) == C.TO_A_LINE and C.role_of({"empty": "empty"}) == C.NOTHING
    flicker = _conditions(keeps, above=dict(keeps, tesseract="another"))
    assert C.of_law(flicker)["keeps"] == ("bcc",), "a start whose word moves between the two sizes is not counted"
    small = {"read": {"giant": 1.0, "degree": 7.0}, "numbers": {"reach": [5.0, 0.01]}}
    pieces = {"read": {"giant": 0.2, "degree": 1.5}, "numbers": {}}
    far = {"read": {"giant": 1.0, "degree": 7.0}, "numbers": {"reach": [30.0, 0.1]}}
    read = C.of_law(_conditions({"empty": "dark", "given": "dark", "square": "dark", "bcc": "kept"},
                                numbers={"empty": small, "given": pieces, "square": far}))
    assert read["dark"] == {"empty": C.SMALL_WORLD, "given": C.IN_PIECES, "square": C.OTHER_DARK}
    assert read["twins"] == {"empty": C.SMALL_WORLD, "given": C.IN_PIECES}
    zones = [{"zone": 1, "central": {"law": "a"}, "laws": {"a": {"conditions": _conditions(keeps)},
                                                         "b": {"conditions": _conditions(keeps)}}},
             {"zone": 2, "centre": "c", "laws": {"c": {"conditions": _conditions(keeps)}}},
             {"zone": 3, "centre": "d", "laws": {"d": {"conditions": _conditions(dict(keeps, square="another"))}}}]
    found = C.compress(zones, {1: "K1", 2: "K7", 3: "K2"})
    assert [(len(g["zones"]), g["role"], g["keeps"], g["classes"]) for g in found["groups"]] == [
        (2, C.KEEPS, ["bcc", "tesseract"], ["K1", "K7"]), (1, C.CHANGES, ["bcc", "tesseract"], ["K2"])]
    assert found["laws"] == 4 and found["roles"] == {C.KEEPS: 2, C.CHANGES: 1}
    assert C.words(found, 3).startswith("3 zones in 2 groups of role and kept lattices, where the register finds 3 classes")


def test_the_criterion_was_committed_with_the_bands_the_rules_are_judged_by():
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    criterion = json.loads((root / P.CRITERION).read_text(encoding="utf-8"))
    said = criterion["predictions"]
    assert tuple(said) == ("Q1", "Q2", "Q3") and "--new-since" in criterion["read_on"]
    assert f"at least {P.STRICT_AT_LEAST:.0%}" in said["Q1"] and f"judged from {P.JUDGED_FROM}" in said["Q1"]
    assert f"at least {P.SHAPE_AT_LEAST:.0%}" in said["Q2"] and f"at least {P.SHAPE_FINDS:.0%}" in said["Q2"]
    assert f"at least {P.SMALL_WORLD_SHARE:.0%}" in said["Q3"] and f"within {C.REACH_WITHIN:g} times" in said["Q3"]
    held = {"strict": {"tp": 60, "fp": 1, "fn": 100, "tn": 900, "precision": 0.9836},
            "shape_level": {"tp": 90, "fp": 3, "fn": 70, "tn": 900, "precision": 0.9677, "recall": 0.5625}}
    assert P.judged(held, {C.SMALL_WORLD: 70, C.IN_PIECES: 30}) == {"Q1": True, "Q2": True, "Q3": True}
    few = {"strict": dict(held["strict"], tp=10, fp=0), "shape_level": dict(held["shape_level"], tp=20, fn=10)}
    assert P.judged(few, {}) == {"Q1": None, "Q2": None, "Q3": None}
    wrong = {"strict": dict(held["strict"], precision=0.9), "shape_level": dict(held["shape_level"], recall=0.3)}
    assert P.judged(wrong, {C.SMALL_WORLD: 5, C.IN_PIECES: 5}) == {"Q1": False, "Q2": False, "Q3": False}
