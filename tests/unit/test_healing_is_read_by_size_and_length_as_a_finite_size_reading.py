from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.research import healing_scaling as HS

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def _reading(requirement: str, law: str, n: int, start: str, words: list[str], removed: int = 3) -> dict:
    return {"requirement": requirement, "law": law, "n": n,
            "said": [{"start": start, "words": {"local_16": words},
                      "kept": {"local_16": [{"removed": removed} for _ in words]}}, {"start": "bcc", "left": "x"}]}


def test_each_cell_is_read_by_size_and_length_matched_across_sizes_and_split_by_its_start_s_word():
    readings = [_reading(HS.FIRST, "a", 1024, "square", ["eases", "restores"]),
                _reading(HS.FIRST, "a", 4096, "square", ["eases", "eases"]),
                _reading(HS.FIRST, "b", 1024, "cubic", ["frozen", "frozen"], removed=0),
                _reading(HS.LONGER, "a", 4096, "square", ["eases", "eases", "restores"])]
    found = HS.reading(readings, {("a", "square"): "dark"}, {"a": "C1"})
    assert found["cells"] == 3 and found["vacuous"] == 1, "a damage that took no edge out is left out and counted"
    rows = {(r["n"], r["length"]): r for r in found["by_size"]}
    assert rows[(1024, 2500)]["restores"] == 1.0 and rows[(4096, 2500)]["eases"] == 1.0
    assert found["by_size_longer"][-1] == dict(found["by_size_longer"][-1], n=4096, length=25000, restores=1.0)
    assert found["matched"] == [{"from": 1024, "to": 4096, "length": 2500, "cells": 1, "kept_restoring": 0,
                                 "restoring_at_from": 1, "pairs": {"restores>eases": 1}}]
    assert found["by_word"] == {"dark": {"1024": {"cells": 1, "restores": 1}, "4096": {"cells": 1, "restores": 0}}}
    assert found["by_class"] == [{"class": "C1", "laws": 1, "restoring_by_size": {"1024": 1.0, "4096": 0.0},
                                  "easing": 1, "read_longer": 1, "restored_longer": 1,
                                  "word": "slower: 1 of 1 easing cells restore given ten times longer"}]


def test_a_class_not_read_longer_is_open_and_one_whose_easing_cells_stay_is_stopped():
    first = [_reading(HS.FIRST, "a", 4096, "square", ["eases", "eases"])]
    assert HS.reading(first, {}, {"a": "C1"})["by_class"][0]["word"] == "open: not read ten times longer"
    longer = first + [_reading(HS.LONGER, "a", 4096, "square", ["eases", "eases", "eases"])]
    assert HS.reading(longer, {}, {"a": "C1"})["by_class"][0]["word"].startswith("stopped: none of 1")


def test_193_s_healing_falls_with_n_and_waits_to_be_read_ten_times_longer():
    found = json.loads((READINGS / "study_193_healing_scaling.json").read_text(encoding="utf-8"))
    share = {(r["n"], r["length"]): r["restores"] for r in found["by_size"]}
    assert share[(1024, 2500)] > share[(4096, 2500)] > share[(16384, 2500)], "fewer damaged starts restore as N grows"
    assert found["by_word"]["kept"]["16384"] == {"cells": 40, "restores": 1}, "a start its law keeps rarely restores"
    assert found["by_size_longer"] == [] and {c["word"] for c in found["by_class"]} == {"open: not read ten times longer"}
