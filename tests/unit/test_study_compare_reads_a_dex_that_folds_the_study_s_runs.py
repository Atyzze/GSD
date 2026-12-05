from __future__ import annotations

import importlib.util
from pathlib import Path

from graph_scale_dynamics.research import study_compare as SC

ROOT = Path(__file__).resolve().parents[2]
LAW = "a" * 64
ORDER = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")
HERE = "study 186's folder"


def _row(**more) -> dict:
    row = {"law": LAW, "n": 4096, "seed": 0, "chain": "cubic", "run": "r1", "ran": True, "study": "185",
           "source": "study 185's folder", "campaign_id": "10", "sweeps_multiplier": 16, "termination": None,
           "final_edges": 900, "peak_edges": 950, "max_degree": 9, "moves": 10, "accepted_moves": 4,
           "work_units": 12}
    return dict(row, **more)


def _again(**more) -> dict:
    return dict({"source": HERE, "campaign_id": "8", "run": "r1", "folder": "f186"}, **more)


def _rung(**more) -> dict:
    row = {"law": LAW, "n": 4096, "study": "185", "source": "study 185's folder", "campaign_id": "10", "seeds": 1,
           "analysis_version": "analysis-5.3.0", "folder": "f185", "d_s": 1.5, "mean_degree": 2.0}
    return dict(row, **more)


def test_a_run_the_dex_folded_into_the_record_s_row_is_read_as_the_study_s_own():
    part = {"chains": [
        _row(again=[_again()]),
        _row(seed=1, run="r0", study="183", source="study 183's folder", again=[_again(run="r2")]),
        _row(seed=2, run="r3", study="186", source=HERE, campaign_id="8"),
        _row(seed=3, run="r4"),
        _row(seed=3, run="r5", study="186", source=HERE, campaign_id="8", final_edges=901)]}
    assert [row["study"] for row in SC.runs_of(part, "186")] == ["186", "186", "186", "186"]
    assert SC.study_of("study_176_2026-11-26T10-21-40Z") == "176" and SC.study_of(HERE) == "186"
    found = SC.chains(part, part, new_study="186", besides="186")
    assert (found["compared"], found["same"], found["folded"]) == (1, 1, 1), "folded runs are the study's own"
    assert found["same_under_another_execution"] == 1 and found["alone"] == 1
    assert found["apart_under_another_execution"] == 1, "a seed run otherwise and apart is said, not dropped"


def test_a_rung_is_compared_on_the_very_same_chains_and_its_folder_is_not_a_reading():
    part = {"chains": [_row(again=[_again()]), _row(run="r9", study="183", source="study 183's folder",
                                                    campaign_id="5", sweeps_multiplier=128, moves=80)],
            "rungs": [_rung(), _rung(study="183", source="study 183's folder", campaign_id="5", d_s=2.0),
                      _rung(study="186", source=HERE, campaign_id="8", folder="f186")]}
    found = SC.rungs(part, part, new_study="186", besides="186")
    assert (found["compared"], found["same"], found["on_other_chains"]) == (1, 1, 0), (
        "the reading of the longer chains is not this rung's; the folder each was read in is not a reading")
    part["rungs"][2]["d_s"] = 1.5000001
    assert SC.rungs(part, part, new_study="186", besides="186")["apart"] == [{"law": LAW, "n": 4096,
                                                                             "what": ["d_s"]}]
    alone = {"chains": [_row(study="186", source=HERE, campaign_id="8", run="r7", final_edges=901)],
             "rungs": [_rung(study="186", source=HERE, campaign_id="8")]}
    assert SC.rungs(alone, part, new_study="186")["on_other_chains"] == 1


def _conditions(states: dict, above: dict | None = None) -> dict:
    return {"n": 4096, "starts": {name: {"state": states.get(name, "dark")} for name in ORDER},
            "numbers": {}, "above": above or {}}


def test_a_word_apart_says_whether_it_was_read_on_shorter_chains_than_the_record():
    from graph_scale_dynamics.observability import schemes as S
    letters = {"kept": "K", "dark": "D", "empty": "E", "full": "F", "a line": "L", "another": "A", "unsettled": "U"}
    found = _conditions({"cubic": "another", "bcc": "kept"},
                        {"read": True, "states": {name: "dark" for name in ORDER}})
    record = {"letters": letters, "laws": {LAW: {"n": 4096, "words": "DDDDDKDD", "above": None,
                                                 "class_916": S.class_name(S.class_of("916", found))}}}
    part = {"laws": {LAW: {"conditions": found}},
            "chains": [_row(again=[_again()]), _row(run="r9", study="183", source="study 183's folder",
                                                    campaign_id="5", sweeps_multiplier=128, moves=80)]}
    read = SC.words(part, record, new_study="186")
    assert read["apart_count"] == 1 and read["apart_on_shorter_chains"] == 1
    assert read["apart"][0]["sweeps_at_4096"] == {"here": 16, "record": 128}
    assert read["apart"][0]["what"] == ["words"], "16,384 and the class are compared only where both read them"
    assert (read["above_here_alone"], read["above_compared"], read["classes_compared"]) == (1, 0, 0)
    assert read["read_here_on_shorter_chains"] == 1


def test_without_185_s_bundle_or_dex_p4_and_p5_are_said_not_read():
    found = SC.judged({"P1": {"compared": 2, "apart_count": 0, "same": 2, "same_under_another_execution": 0,
                              "apart_under_another_execution": 0, "alone": 0, "folded": 2},
                       "P2": {"numbers": SC.not_read("give --was-dex"),
                              "rungs": {"compared": 1, "same": 1, "apart_count": 0, "on_other_chains": 0}},
                       "P3": {"compared": 1, "apart_count": 0, "same": 1, "words_same": 1, "above_same": 0,
                              "above_compared": 0, "classes_916_same": 1, "classes_compared": 1,
                              "apart_on_shorter_chains": 0, "read_here_on_shorter_chains": 0},
                       "P4": SC.not_read("give --was"), "P5": SC.not_read("give --was-dex")})
    assert found["holds"] == {"P1": True, "P2": True, "P3": True, "P4": None, "P5": None}
    assert not found["passes"] and found["failing"] == [] and found["not_read"] == ["P4", "P5"]
    spec = importlib.util.spec_from_file_location("study_compare_tool", ROOT / "tools" / "study_compare.py")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    said = tool.lines(found)
    assert said[0].startswith("P1 holds: 2 of 2") and said[3] == "P4 not read: give --was"
    assert "each start's numbers not read (give --was-dex)" in said[1]
