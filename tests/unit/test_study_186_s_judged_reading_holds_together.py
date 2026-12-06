from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.research import study_compare as SC

ROOT = Path(__file__).resolve().parents[2]
READING = ROOT / "graph_scale_dynamics" / "resources" / "readings" / "study_186_judged.json"


def _reading() -> dict:
    return json.loads(READING.read_text(encoding="utf-8"))


def test_the_judged_reading_says_its_verdict_first_and_on_the_criterion_as_written():
    found = _reading()
    assert (ROOT / found["criterion"]).is_file()
    assert found["verdict"].startswith("The overhaul moved no science")
    assert found["as_written"] == {"P1": "holds", "P2": "fails", "P3": "fails", "P4": "holds", "P5": "fails",
                                   "passes": False}, "a criterion is read as it was committed, its failures named"
    assert found["with_the_criterion_s_dex"] == found["as_written"], (
        "the dex 186 read in and the dex the criterion names give one verdict")
    assert found["P1"]["apart_count"] == 0 and found["P1"]["same"] == found["P1"]["compared"] > 0


def test_every_start_law_and_zone_apart_is_named_by_the_reading_behind_it():
    found = _reading()
    by = found["P2"]["by_reading"]
    assert set(by) <= set(SC.READINGS)
    assert sum(held["starts"] for held in by.values()) == found["P2"]["starts_apart"], "nothing excused, none left"
    named = {row["law"] for held in by.values() for row in held["laws"]}
    assert all(row["reading"] in SC.READINGS for row in found["P3"]["apart"])
    assert {row["law"] for row in found["P3"]["apart"]} <= named
    fewer = by.get(SC.ON_FEWER_SEEDS, {}).get("laws") or []
    assert fewer and all(row["old_number_is_of_seeds"] for row in fewer), "the seeds an old number is of are named"
    assert found["P4"]["apart"] == 0
    assert [zone["tried_here"]["stage"] for zone in found["P5"]["second_zones"]] == ["unconfirmed"]
    assert found["P5"]["edges_further"] == 0


def test_the_record_s_longer_chains_186_never_ran_are_run_again():
    found = _reading()
    runs = found["rehearsal_of_the_record_s_longer_chains"]
    not_run = {row["law"] for row in found["P2"]["by_reading"][SC.NOT_RUN_HERE]["laws"]}
    assert {held["law"] for held in runs.values()} == not_run
    whole = [held for held in runs.values() if held["runs_to_the_bit"] == held["runs"]]
    assert whole and all(line["numbers_the_dex_s"] and line["words"]["the_record_s"]
                         for held in whole for line in held["at_4096"])
    past = found["whole_past_its_budget"]
    assert sorted(run["seed"] for run in past) == [0, 1, 2]
    assert all(run["to_the_bit"] and run["budget_here"] > run["budget_recorded"] for run in past), (
        "the one record cut at its budget here is the record's to the bit once its budget is raised past its overrun")
