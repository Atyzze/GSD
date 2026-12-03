from __future__ import annotations

import json
import random
from pathlib import Path

from graph_scale_dynamics.research import class_audit as A
from graph_scale_dynamics.research import class_prediction as P

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def _load(name: str) -> dict:
    return json.loads((READINGS / name).read_text(encoding="utf-8"))


def _tool():
    import importlib.util
    spec = importlib.util.spec_from_file_location("class_reading_tool", ROOT / "tools" / "class_reading.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _cell(state: str, did: str) -> dict:
    return {"state": state, "did": did, "reads": "nothing", "flags": []}


def _law(square_d: float, se: float = 0.01, above: str | None = None) -> dict:
    starts = {name: _cell("dark", "a graph") for name in ("empty", "given")}
    starts.update({name: _cell("dark", "rewired") for name in ("triangular", "cubic", "bcc", "fcc", "tesseract")})
    starts["square"] = _cell("kept", "untouched")
    numbers = {name: {"mean_degree": [4.0, 0.0], "giant_fraction": [1.0, 0.0]} for name in starts}
    numbers["square"].update({"d_s": [square_d, se], "d_V": [square_d, se], "d_w": [2.0, se]})
    states = {name: cell["state"] for name, cell in starts.items()}
    if above:
        states["square"] = above
    return {"n": 4096, "starts": starts, "numbers": numbers,
            "above": {"read": True, "n": 16384, "seeds": 1, "states": states}}


def _refs() -> dict:
    return {d: {p: {4096: float(d)} for p in ("d_s", "d_V", "d_w")} for d in (1, 2, 3, 4)}


def test_an_outcome_is_anchored_at_the_lattice_it_reads_like_and_the_grouping_ignores_order():
    laws = {"a": _law(2.0), "b": _law(2.02), "c": _law(2.6)}
    readings = A.readings_of(laws)
    labels = A.anchored(readings, _refs())
    assert labels[("a", "square")] == labels[("b", "square")] == "kept d2"
    assert labels[("c", "square")].startswith("kept unanchored")
    shuffled = list(readings)
    random.Random(1).shuffle(shuffled)
    assert A.anchored(shuffled, _refs()) == labels


def test_a_word_that_changes_at_the_second_size_is_unsettled_in_the_class():
    words = A.settled_words(_law(2.0, above="dark"))
    assert words[2] == "unsettled" and words[0] == "dark"
    assert A.settled_words(_law(2.0))[2] == "kept"


def test_a_finer_class_lies_inside_a_coarser_one_only_when_no_class_spans_two():
    coarse = {"a": ("x",), "b": ("x",), "c": ("y",)}
    assert A.projects({"a": (1,), "b": (2,), "c": (3,)}, coarse)
    assert not A.projects({"a": (1,), "b": (1,), "c": (1,)}, coarse)
    assert A.covering({"a": (1,), "b": (1,), "c": (2,), "d": (3,)}, 0.5) == 1
    assert A.pairs_moved({"a": 1, "b": 1, "c": 2}, {"a": 1, "b": 2, "c": 2}) == 2 / 3


def test_the_nearest_laws_and_a_table_predict_what_they_were_shown():
    import numpy as np
    matrix = np.array([[0.0], [0.1], [0.2], [5.0], [5.1], [5.2]] * 3)
    labels = ["low", "low", "low", "high", "high", "high"] * 3
    folds = P.folds_of(len(labels), folds=3)
    assert P.nearest_cv(matrix, labels, folds, neighbours=3) == 1.0
    cells = [("a",), ("a",), ("a",), ("b",), ("b",), ("b",)] * 3
    assert P.lookup_cv(cells, labels, folds) == 1.0
    assert P.most_common(["x", "x", "y"]) == 2 / 3


def test_reading_b_chose_by_its_own_numbers_as_its_criterion_says():
    criterion = _load("class_reading_criterion_1.json")
    judged = _load("class_reading_1_judged.json")
    tool = _tool()
    found = judged["found"]
    assert judged["criterion"] == criterion["contract"] == "gsd-class-reading-criterion-1"
    assert tool.chosen_grouping(found["groupings"], criterion) == judged["grouping"] == found["grouping_chosen"]
    assert tool.chosen_definition(found["definitions"]) == judged["class"]
    again = tool.judged(found, criterion)
    assert {key: again[key] for key in ("holds", "passes", "failing", "starts_worth_running",
                                        "probes_worth_reading", "grouping", "class")} == \
           {key: judged[key] for key in ("holds", "passes", "failing", "starts_worth_running",
                                         "probes_worth_reading", "grouping", "class")}


def test_reading_b_says_what_949_builds_on():
    judged = _load("class_reading_1_judged.json")
    assert judged["grouping"] == A.ANCHORED, "the outcomes are anchored on the calibration table's lattices"
    assert judged["class"] == A.SETTLED, ("the class 949 reads: the eight settled words; the outcomes move eight "
                                          "times the law pairs under noise and are read beside it")
    assert judged["failing"] == ["B5"] and judged["starts_worth_running"] == list(judged["found"]["paper_and_starts"]
                                                                                 ["starts"])
    definitions = judged["found"]["definitions"]["definitions"]
    assert definitions[A.SETTLED]["projects_onto_916"] and definitions[A.OUTCOMES]["projects_onto_916"]
    assert not definitions[A.ROLE]["projects_onto_916"]
