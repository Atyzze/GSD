from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.classes import known_answers as K
from graph_scale_dynamics.classes import reader as R

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
ORDER = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")


def _law(words: dict, above: dict | None = None, square_d: float | None = None) -> dict:
    starts = {name: {"state": words.get(name, "dark"), "did": "untouched" if words.get(name) == "kept" else "a graph"}
              for name in ORDER}
    numbers = {name: {} for name in ORDER}
    if square_d is not None:
        numbers["square"] = {"d_s": [square_d, 0.01], "d_V": [square_d, 0.01], "d_w": [2.0, 0.01]}
    states = {name: cell["state"] for name, cell in starts.items()} | (above or {})
    return {"n": 4096, "starts": starts, "numbers": numbers,
            "above": {"read": True, "n": 16384, "seeds": 1, "states": states}}


def _refs_table() -> dict:
    cells = {}
    for dimension, family in ((1, "periodic_ring"), (2, "periodic_square_lattice"), (3, "periodic_cubic_lattice"),
                              (4, "periodic_hypercubic_lattice_4d")):
        cells[f"{family}:4096"] = {"family": family, "n": 4096, "channels": {
            probe: {"valid": True, "value": float(dimension)} for probe in ("d_s", "d_V", "d_w")}}
    return {"cells": cells}


def test_two_laws_whose_settled_words_agree_are_one_class_and_916_is_its_projection():
    keeps = _law({"square": "kept"}, square_d=2.0)
    also = _law({"square": "kept"}, square_d=2.01)
    moves = _law({"square": "kept"}, above={"square": "dark"}, square_d=2.0)
    zones = [{"number": 1, "laws": ["a", "b"]}, {"number": 2, "laws": ["c"]}]
    found = R.read(zones, {"a": keeps, "b": also, "c": moves}, _refs_table())
    classes = {entry["name"]: entry for entry in found["classes"]}
    assert found["law_class"]["a"] == found["law_class"]["b"] != found["law_class"]["c"]
    assert "unsettled: square" in found["law_class"]["c"], "a word the size above does not hold is unsettled"
    assert all(len(entry["projection_916"]) == 1 for entry in classes.values())
    assert {o["name"] for o in found["outcomes"]} >= {"kept d2", "dark"}
    assert found["counts"]["laws"] == 3 and found["counts"]["classes"] == 2


def test_the_anchors_read_the_instrument_s_known_graphs_as_judged():
    criterion = json.loads((READINGS / K.CRITERION).read_text(encoding="utf-8"))
    judged = json.loads((READINGS / "class_anchors_1_judged.json").read_text(encoding="utf-8"))
    table = json.loads((ROOT / "calibration" / "seed_table.json").read_text(encoding="utf-8"))
    assert K.judged(table, criterion) == judged
    assert judged["holds"] == {"A1": False, "A2": True, "A3": True}
    assert {cell["family"] for cell in judged["broken"]["A1"]} <= {"periodic_d4_lattice", "periodic_a4_lattice",
                                                                   "periodic_honeycomb_lattice"}
    assert all(cell["anchor"] is None for cell in judged["broken"]["A1"]), "no lattice anchors at another dimension"


def test_one_name_for_one_outcome_in_a_pass():
    from graph_scale_dynamics.operations import names as N
    registry: dict = {}
    first = {"state": "kept", "n": 4096, "exponents": {"d_s": [2.0, 0.01]}, "start": "square", "law": "a"}
    same = lambda a, b: a["state"] == b["state"]  # noqa: E731
    one = N.outcome_name(registry, first, same)
    assert N.outcome_name(registry, dict(first, law="b"), same) == one
    other = N.outcome_name(registry, dict(first, law="c"), same, {one})
    assert other != one, "a name already taken in this pass is never given to a second outcome"


def test_the_reader_does_not_hang_on_the_order_the_laws_come_in():
    import random
    laws = {f"law{i}": _law({"square": "kept", "cubic": "kept" if i % 3 else "dark"}, square_d=1.6 + 0.07 * i)
            for i in range(12)}
    names = sorted(laws)
    table = _refs_table()
    first = R.read([{"number": 1, "laws": names}], laws, table)
    shuffled = names[:]
    random.Random(7).shuffle(shuffled)
    again = R.read([{"number": 1, "laws": shuffled}], {name: laws[name] for name in reversed(shuffled)}, table)
    assert again == first
    assert first["counts"]["classes"] == 2 and first["counts"]["anchored"] >= 1


def test_a_dex_is_classed_from_the_zones_it_holds_when_it_is_written():
    from graph_scale_dynamics.operations import dex as D
    held = {"zones": [{"zone": 3, "terms": ["a"], "laws": {"a": {"conditions": _law({"square": "kept"}, square_d=2.0)},
                                                          "b": {"conditions": _law({"cubic": "kept"})},
                                                          "c": {"note": "no conditions read"}}}]}
    found = D.classes_now(held, {})
    assert set(found) == {"found", "read", "numbers"}
    assert set(found["read"]["law_class"]) == {"a", "b"}
    assert set(found["numbers"]) == {"a", "b"} and found["numbers"]["a"] != found["numbers"]["b"], (
        "each law's class number, the C of its name, numbered as the dex is written")
    assert found["read"]["classes"][0]["zones"] == [3]


def test_the_reader_is_checked_on_a_dex_as_949_s_acceptance_asks():
    from graph_scale_dynamics.classes import checked
    laws = {f"law{i}": {"conditions": _law({"square": "kept", "fcc": "kept" if i % 2 else "dark"},
                                           square_d=1.8 + 0.05 * i)} for i in range(8)}
    dex = {"zones": [{"zone": 1, "class": {"name": "keeps square"}, "laws": dict(list(laws.items())[:4])},
                     {"zone": 2, "laws": dict(list(laws.items())[4:])}]}
    found = checked.measured(dex, _refs_table(), orders=4, draws=3)
    assert found["laws_keeping_their_916_class"] == [8, 8]
    assert found["classes_holding_two_916_classes"] == 0
    assert found["laws_moved_by_order"] == [0, 0]
    assert 0.0 <= found["law_pairs_moved_by_noise"] <= 1.0
    assert found["laws_whose_916_class_is_their_zone_s"][1] == 4


def test_the_committed_check_on_dex_185_meets_949_s_acceptance():
    found = json.loads((READINGS / "class_reader_185.json").read_text(encoding="utf-8"))
    assert found["laws_keeping_their_916_class"] == [315, 315]
    assert found["classes_holding_two_916_classes"] == 0
    assert found["laws_moved_by_order"] == [0, 0] and found["orders"] == 30
    assert found["law_pairs_moved_by_noise"] <= 0.005
