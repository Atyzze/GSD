from __future__ import annotations

import json
from pathlib import Path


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
