from __future__ import annotations

import numpy as np

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.research import compression as K

WORDS = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")


def _spec(c0: float, k: int, locality: float) -> dict:
    return dsl.normalize({"dsl_version": 1, "init": "empty",
                          "dynamics": {"kind": "equilibrium", "beta": 2.0, "sweeps": 30, "locality": locality,
                                       "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}},
                          "terms": [{"op": "degree_anchor", "params": {"k": k}, "coeff": {"c0": c0, "scale": "one"}},
                                    {"op": "triangle_count", "params": {}, "coeff": {"c0": 0.5, "scale": "one"}}]})


def _dex(rows: list[tuple[float, int, float, str]]) -> dict:
    laws, classes = [], {}
    for c0, k, locality, name in rows:
        spec = _spec(c0, k, locality)
        law = dsl.fingerprint(spec)
        laws.append({"law": law, "spec": spec})
        kept = "kept" if name == "C1" else "dark"
        classes.setdefault(name, {"name": name, "number": int(name[1:]), "members": [],
                                  "words": {start: (kept if start == "triangular" else "dark") for start in WORDS}})
        classes[name]["members"].append(law)
    return {"laws": laws, "classes": {"table": {"classes": list(classes.values())}}}


def test_a_tree_splits_where_the_classes_part_and_counts_its_rules():
    matrix = np.array([[0.0], [0.1], [0.2], [1.0], [1.1], [1.2]])
    codes = np.array([0, 0, 0, 1, 1, 1])
    steps = K.grow(matrix, codes, 2, most=8)
    assert len(steps) == 2, "two rules tell both classes; no split gains past them"
    assert [leaf["right"] for leaf in steps[1]] == [3, 3] and steps[1][0]["path"] == [(0, "<=", 0.6)]
    assert K.predict(steps[1], [0.05]) == 0 and K.predict(steps[1], [0.9]) == 1
    tiny = K.grow(np.array([[0.0], [1.0], [2.0]]), np.array([0, 1, 1]), 2, most=8)
    assert len(tiny) == 1, "a leaf of fewer than two laws is never made"


def test_a_dex_s_classes_are_read_by_the_fewest_rules_over_their_laws_own_numbers():
    rows = [(-2.0 - i / 10, 4, 0.2, "C1") for i in range(6)] + [(1.0 + i / 10, 4, 0.2, "C2") for i in range(6)]
    found = K.reading(_dex(rows), most=8)
    assert found["laws"] == 12 and found["classes"] == 2 and found["terms"] == 2
    assert found["needed"]["90%"]["rules"] == 2 and found["needed"]["100%"]["rules"] == 2
    assert found["best_held_out"]["held_out"] == 1.0, "a rule found on four folds tells the fifth"
    (first, second) = sorted(found["branches"], key=lambda branch: branch["class"])
    assert first["class"] == "C1" and first["right"] == 6 and first["conditions"] == 1
    assert "degree_anchor coupling <=" in first["rule"] and first["of_class"] == 1.0
    assert found["starts"]["triangular"]["needed"]["90%"]["rules"] == 2, "each start's word is read alone too"
    assert found["starts"]["empty"]["needed"]["90%"]["rules"] == 1, "a word every law shares is told by one rule"
    assert found["starts_reached_90"] == 8 and "12 classed laws in 2 classes (0 of one), 2 terms at play" in found["said"]


def test_a_searched_zone_s_near_copies_count_once_when_read_one_a_zone(monkeypatch):
    rows = [(-2.0 - i / 100, 4, 0.2, "C1") for i in range(5)] + [(1.0, 4, 0.2, "C2"), (1.5, 4, 0.2, "C2")]
    dex = _dex(rows)
    laws = [entry["law"] for entry in dex["laws"]]
    zones = {law: ("Z1", laws[2]) for law in laws[:5]} | {laws[5]: ("Z2", ""), laws[6]: ("Z3", "")}
    monkeypatch.setattr(K, "zones_of", lambda _dex: zones)
    kept = K.rows_of(dex, one_a_zone=True)
    assert [row["law"] for row in kept] == sorted([laws[2], laws[5], laws[6]]), "the zone's central law stands for it"
    assert len(K.rows_of(dex)) == 7
    short = K.short(K.reading(dex, most=8))
    assert set(short) >= {"said", "points", "needed", "branches", "starts"} and len(short["branches"]) <= 6
    few = K.reading(_dex(rows[:3]), most=8)
    assert "too few" in few["said"]
    assert K.of_dex({"laws": [], "classes": "not a table"})["failed"], "a reading that cannot be made is said, never raised"


def _words(**read) -> dict:
    return {start: read.get(start, "dark") for start in WORDS}


def test_classes_that_agree_on_every_start_both_read_are_one_behaviour():
    rows = ([{"law": f"a{i}", "class": "C1", "words": _words(triangular="kept")} for i in range(3)]
            + [{"law": "b0", "class": "C2", "words": _words(triangular="kept", square="unsettled")}]
            + [{"law": "c0", "class": "C3", "words": _words(fcc="kept", square="refused")}]
            + [{"law": "d0", "class": "C4", "words": {start: "refused" for start in WORDS}}])
    made = K.behaviours(rows)
    names = {one["name"]: one for one in made["behaviours"]}
    assert made["of_class"]["C1"] == made["of_class"]["C2"] == "B1", "an unread start agrees with any word"
    assert made["of_class"]["C3"] != "B1", "a start both read two ways keeps them apart"
    assert names["B1"]["laws"] == 5 and names["B1"]["classes"] == ["C1", "C2", "C4"], (
        "a class read at no start agrees with the largest behaviour, taken first")
    assert names["B1"]["words"]["square"] == "dark" and names["B1"]["words"]["triangular"] == "kept"
    assert names[made["of_class"]["C3"]]["words"]["square"] == K.UNKNOWN, "a start none of its classes read is unknown"
    assert made["two_ways"] == 0 and not K.agree(_words(fcc="kept"), _words(fcc="another"))


def test_folds_by_zone_never_split_a_zone_and_balance_the_laws():
    zones = ["Z1"] * 6 + ["Z2"] * 3 + ["Z3"] * 2 + [f"alone{i}" for i in range(9)]
    folds = K.zone_folds(zones)
    assert sorted(int(i) for fold in folds for i in fold) == list(range(len(zones)))
    for zone in set(zones):
        assert sum(1 for fold in folds if any(zones[int(i)] == zone for i in fold)) == 1, zone
    assert max(len(fold) for fold in folds) - min(len(fold) for fold in folds) <= 3


def test_the_reading_says_the_behaviours_and_what_holds_out_by_zone(monkeypatch):
    rows = [(-2.0 - i / 10, 4, 0.2, "C1") for i in range(6)] + [(1.0 + i / 10, 4, 0.2, "C2") for i in range(6)]
    dex = _dex(rows)
    laws = [entry["law"] for entry in dex["laws"]]
    monkeypatch.setattr(K, "zones_of", lambda _dex: {law: (f"Z{index % 4}", "") for index, law in enumerate(laws)})
    found = K.reading(dex, most=8, starts=False)
    assert found["by_zone"]["zones"] == 4 and found["by_zone"]["largest"] == 3
    assert all("held_out_by_zone" in point for point in found["points"])
    assert found["behaviours"]["count"] == 2 and found["behaviours"]["two_ways"] == 0
    assert "the 2 classes are 2 behaviours where an unread start is unknown" in found["said"]
    assert "held out by zone (4 zones, the largest 3 laws)" in found["said"]
    short = K.short(found)
    assert short["behaviours"]["count"] == 2 and short["by_zone"]["zones"] == 4
    alone = K.reading(dex, most=8, starts=False, one_a_zone=True)
    assert "behaviours" not in alone, "one law a zone has nothing to hold out by zone"
