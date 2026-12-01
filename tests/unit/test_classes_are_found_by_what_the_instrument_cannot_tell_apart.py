from __future__ import annotations

import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CRITERION = ROOT / "graph_scale_dynamics/resources/readings/classes_found_criterion.json"


def _table_readings(n: int) -> list[dict]:
    from graph_scale_dynamics.operations import universality as U
    cells = json.loads((ROOT / "calibration" / "seed_table.json").read_text())["cells"]
    families: dict[str, list[dict]] = {}
    for key, cell in cells.items():
        if int(cell["n"]) == n:
            families.setdefault(key.split(":")[0], []).append(cell)
    out = []
    for family, held in sorted(families.items()):
        exponents = {}
        for q in U.EXPONENTS:
            values = [float(cell["channels"][q]["value"]) for cell in held
                      if cell["channels"][q]["valid"] and cell["channels"][q]["value"] is not None]
            exponents[q] = ([statistics.mean(values), statistics.stdev(values) / len(values) ** 0.5]
                            if 2 * len(values) > len(held) else None)
        if any(exponents.values()):
            out.append({"law": family, "start": "square", "state": "kept", "n": n, "exponents": exponents,
                        "settled": True, "sizes": [n // 4, n]})
    return out


def test_on_the_calibration_table_the_rule_finds_one_outcome_a_dimension_and_tells_the_fractal_and_the_tree_apart():
    from graph_scale_dynamics.operations import universality as U
    criterion = json.loads(CRITERION.read_text())
    assert criterion["contract"] == "gsd-classes-found-criterion-1" and criterion["acts_on"].startswith("nothing")
    for size, expected in criterion["expected"].items():
        readings = _table_readings(int(size))
        outcomes, where = U.outcomes_of(readings)
        found: dict[str, list[str]] = {}
        for (family, _start), name in where.items():
            found.setdefault(name, []).append(family)
        assert sorted(sorted(members) for members in found.values()) == sorted(sorted(members) for members in expected), (
            f"at N={int(size):,} the outcomes are the families' known dimensions")
        assert len(outcomes) == len(expected) and sum(entry["readings"] for entry in outcomes) == len(readings)
    four = _table_readings(4096)
    flat = next(r for r in four if r["law"] == "periodic_square_lattice")
    solid = next(r for r in four if r["law"] == "periodic_cubic_lattice")
    assert U.same_outcome(flat, next(r for r in four if r["law"] == "periodic_triangular_lattice"))
    assert not U.same_outcome(flat, solid) and not U.same_outcome(solid, dict(solid, state="another"))
    late = next(r for r in _table_readings(16384) if r["law"] == "periodic_body_centred_cubic_lattice")
    early = next(r for r in four if r["law"] == "periodic_body_centred_cubic_lattice")
    assert late["exponents"]["d_w"] is not None and early["exponents"]["d_w"] is None and not U.same_outcome(early, late), (
        "the limit the criterion names: a probe read on one and not on the other tells two readings apart")


def _conditions(above=None, below=None, **starts) -> dict:
    found = {"contract": "gsd-conditions-1", "n": 4096, "numbers": {},
             "starts": {name: {"state": cell[0], "flags": []} for name, cell in starts.items()}}
    for name, cell in starts.items():
        if len(cell) > 1:
            found["numbers"][name] = {q: [value, 0.01] for q, value in zip(("d_s", "d_V", "d_w"), cell[1:], strict=True)
                                      if value is not None}
    if above is not None:
        found["above"] = {"n": 16384, "read": True, "states": above}
    if below is not None:
        found["below"] = {"n": 1024, "states": below}
    return found


def test_a_start_counts_where_its_word_holds_at_its_two_largest_sizes_and_what_does_not_settle_is_in_no_outcome():
    from graph_scale_dynamics.operations import universality as U
    held = _conditions(empty=("empty",), bcc=("kept", 3.0, 3.0, None), tesseract=("another", 3.4, 3.9, None),
                       above={"empty": "empty", "bcc": "kept", "tesseract": "kept"},
                       below={"empty": "empty", "bcc": "dark", "tesseract": "another"})
    assert U.settling_pair(held)[:2] == (4096, 16384), "the size above, where it was read, is the second size"
    read = {r["start"]: r for r in U.observations(held)}
    assert read["empty"]["settled"] and read["bcc"]["settled"] and not read["tesseract"]["settled"]
    assert read["bcc"]["exponents"] == {"d_s": [3.0, 0.01], "d_V": [3.0, 0.01], "d_w": None} and read["bcc"]["sizes"] == [4096, 16384]
    early = _conditions(empty=("empty",), bcc=("kept", 3.0, 3.0, None), below={"empty": "empty", "bcc": "dark"})
    assert U.settling_pair(early)[:2] == (1024, 4096), "not read above, the size below is the second size"
    assert [r["settled"] for r in U.observations(early)] == [True, False]
    assert U.settling_pair(_conditions(empty=("empty",))) is None
    assert [r["settled"] for r in U.observations(_conditions(empty=("empty",)))] == [False], "one size alone settles nothing"


def test_zones_that_reach_the_same_outcomes_are_one_class_whichever_start_reaches_them():
    from graph_scale_dynamics.operations import universality as U
    same = {"empty": "empty", "bcc": "kept", "fcc": "dark", "cubic": "dark"}
    conditions = {
        "a": _conditions(empty=("empty",), bcc=("kept", 3.0, 3.0, None), fcc=("dark",), below=same),
        "b": _conditions(empty=("empty",), bcc=("dark",), fcc=("kept", 3.02, 2.98, None),
                         below={"empty": "empty", "bcc": "dark", "fcc": "kept"}),
        "c": _conditions(empty=("empty",), bcc=("kept", 2.0, 2.0, 2.0), fcc=("dark",), below=same),
        "d": _conditions(empty=("empty",), bcc=("kept", 3.0, 3.0, None), fcc=("another", 2.4, 3.8, None),
                         below={"empty": "dark", "bcc": "another", "fcc": "dark"}),
        "e": _conditions(empty=("empty",), bcc=("kept", 3.01, 3.0, None), cubic=("dark",), below=same)}
    zones = [{"number": 1, "laws": ["a", "e"], "terms": ["t1"]}, {"number": 2, "laws": ["b"], "terms": ["t2"]},
             {"number": 3, "laws": ["c"], "terms": ["t1"]}, {"number": 4, "laws": ["d"], "terms": ["t3"]},
             {"number": 5, "laws": ["missing"], "terms": ["t4"]}]
    found = U.found(zones, conditions)
    assert found["contract"] == "gsd-classes-found-1" and found["rule"]["acts_on"].startswith("nothing")
    said = {entry["said"]: entry for entry in found["outcomes"]}
    assert set(said) == {"nothing left", "a graph no probe reads", "a lattice kept at (3.00, 3.00, -)",
                         "a lattice kept at (2.00, 2.00, 2.00)"}, "what the instrument tells apart, and no more"
    assert said["a lattice kept at (3.00, 3.00, -)"]["readings"] == 3 and said["a lattice kept at (3.00, 3.00, -)"]["starts"] == {
        "bcc": 2, "fcc": 1}, "a bcc lattice kept and an fcc lattice kept are one outcome: both three dimensional"
    assert found["zone_class"]["1"] == found["zone_class"]["2"], (
        "zone 2 keeps fcc where zone 1 keeps bcc: the same outcomes reached, one class over two term sets")
    assert found["zone_class"]["3"] != found["zone_class"]["1"], "a two dimensional lattice kept is another class"
    assert found["unsettled"] == {"zones": [4], "readings": 3} and "4" not in found["zone_class"], (
        "a zone none of whose starts holds its word is unsettled: forced into no class")
    first = next(entry for entry in found["classes"] if entry["zones"] == [1, 2])
    assert first["laws"] == 3 and first["term_sets"] == 2 and first["name"] == "K1" and first["said"] == (
        "nothing left; a lattice kept at (3.00, 3.00, -); a graph no probe reads")
    assert found["counts"] == {"zones": 5, "classed": 3, "readings": 15, "settled": 12, "outcomes": 4, "classes": 2,
                               "by_start": 3, "large_outcomes": 4, "large_share": 1.0}, (
        "by_start: three classes if which start reaches which also counted, two where only what is reached does")
    assert "nothing acts on it" in found["said"]
    assert U.found([], {})["counts"]["outcomes"] == 0
