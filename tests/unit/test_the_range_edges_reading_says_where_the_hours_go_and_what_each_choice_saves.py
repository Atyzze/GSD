from __future__ import annotations

import gzip
import json

from graph_scale_dynamics.research import range_edges as E


def campaign(cid: str, kind: str, part: str | None = None) -> dict:
    design = {"kind": kind, **({"focus": {"part": part}} if part else {})}
    return {"campaign_id": cid, "study_design": design}


STUDY = {"study_id": "193", "campaigns": [campaign("1", "blind"), campaign("4", "seed"), campaign("5", "focus", "P"),
                                          campaign("6", "focus", "E"), campaign("7", "focus", "V")]}


def chain(cid: str, law: str, n: int, seconds: float) -> dict:
    return {"campaign_id": cid, "candidate_id": law, "n": n, "seconds": seconds}


def test_each_campaign_is_named_by_the_part_of_the_focus_it_serves():
    assert E.parts_of(STUDY) == {"1": "blind draw", "4": "dex read again", "5": "push", "6": "edges",
                                 "7": "dex ranges read again"}
    assert E.part_of({"campaign_id": "9", "study_design": {"kind": "focus", "focus": {"part": "Q"}}}) == "other"


def test_the_hours_are_split_by_part_and_size_and_each_choice_is_priced_against_all_of_them():
    chains = ([chain("1", "b", 4096, 100.0)] + [chain("6", f"e{i}", 4096, 50.0) for i in range(4)]
              + [chain("6", "e0", 16384, 200.0), chain("6", "e1", 16384, 200.0)] + [chain("5", "p", 65536, 300.0)])
    parts = E.parts_of(STUDY)
    split = E.split(chains, parts)
    assert list(split["parts"])[0] == "edges" and abs(split["parts"]["edges"]["all"] - 600 / 1000) < 1e-9
    assert abs(split["parts"]["edges"]["by_n"]["16384"] - 0.4) < 1e-9
    costs = E.edge_costs(chains, parts)
    assert (costs["laws"], costs["read_again"]) == (4, 2)
    options = costs["options"]
    assert abs(options["no edge map"]["saves"] - 0.6) < 1e-9 and options["no edge map"]["worth_it"] is True
    assert abs(options["the edges not read again at the confirming size"]["saves"] - 0.4) < 1e-9
    every = options["every step read at the confirming size too"]
    assert abs(every["saves"] - (600 - 4 * (50 + 200)) / 1000) < 1e-9 and every["worth_it"] is False


def test_edges_held_and_moved_are_counted_from_the_mapped_ranges():
    focus = {"regions": [{"zones": [{"edges": {"a": {"held": True}, "b": {"held": False}, "c": {}}}]},
                         {"zones": [{"edges": {"d": {"held": False}}}]}]}
    assert E.edges_held(focus) == {"held": 1, "moved": 2, "reading": 1}


def test_a_probe_that_moves_past_three_errors_along_steps_judged_alike_is_counted():
    focus = {"done": [{"law": "c", "label": "S1-C1-G1", "search": {"lines": {
        "term 2 c0 +": {"steps": {"0.2": {"verdict": "alike", "law": "s1"}, "0.4": {"verdict": "alike", "law": "s2"},
                                  "0.6": {"verdict": "other", "law": "s3"}}},
        "term 3 c0 +": {"steps": {"0.2": {"verdict": "alike", "law": "s4"}}},
        "term 4 c0 +": {"inessential": True, "steps": {}},
        "term 5 c0 +": {"steps": {"0.2": {"verdict": "alike", "law": "nobody"}}}}}}]}
    reading = lambda law, d: {"candidate_id": law, "start": "triangular", "n": 4096, "d_v": d, "d_v_se": 0.01}
    rung = [reading("c", 2.0), reading("s1", 2.01), reading("s2", 2.2), reading("s3", 3.0), reading("s4", 2.02),
            dict(reading("s2", 9.9), n=1024)]
    found = E.responses(focus, E.judged_readings(rung))
    assert found["lines"] == {"moved": 1, "within": 1, "unread": 1}
    assert found["by_probe"] == {"d_v": 1} and found["shown"][0]["at"] == 0.4 and found["shown"][0]["read"] == 2.2
    assert E.moved_past({"d_s": 1.0, "d_s_se": 0.0}, {"d_s": 2.0, "d_s_se": 0.0}, "d_s") is None


def test_the_reading_of_a_bundle_folder_says_it_in_one_line(tmp_path):
    (tmp_path / "tables").mkdir()
    (tmp_path / "study.json").write_text(json.dumps(STUDY), encoding="utf-8")
    (tmp_path / "focus.json").write_text(json.dumps({"regions": [{"zones": [{"edges": {"a": {"held": True}}}]}]}),
                                         encoding="utf-8")
    with gzip.open(tmp_path / "tables" / "chains.ndjson.gz", "wt", encoding="utf-8") as handle:
        for row in [chain("6", "e0", 4096, 3600.0), chain("6", "e0", 16384, 3600.0), chain("1", "b", 1024, 3600.0)]:
            handle.write(json.dumps(row) + "\n")
    found = E.reading(tmp_path)
    assert found["contract"] == E.CONTRACT and found["split"]["hours"] == 3.0
    assert found["said"].startswith("3.0 engine hours; the edge search 67% of them; of the edges read again at "
                                    "N=16,384, 1 held and 0 moved; no edge map: saves 67%")
