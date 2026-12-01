from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import focus
from graph_scale_dynamics.operations import study_design as SD
from tools import study_182_reading as R

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_study_182_is_181_s_draw_on_new_seeds_with_the_keepers_parked_and_its_reader_written_first():
    design, before = SD.design_for(ROOT, "182"), SD.design_for(ROOT, "181")
    assert len(set(design["search_seeds"])) == 4
    for other in SD.designed_studies(ROOT):
        if other != "182":
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    for same in ("ladder", "campaigns", "engine", "starts", "groups", "law_budget", "dex", "axes", "limits"):
        assert design[same] == before[same], same
    assert "the keepers parked" in design["name"] and "parked whole" in design["decided"]["dex"]
    assert "judged by the condition of all eight starts" in design["decided"]["zone"]
    assert "no line is stepped on beta, locality or the swap share" in design["decided"]["zone"]
    criterion = json.loads((READINGS / "study_182_criterion.json").read_text(encoding="utf-8"))
    raw = (READINGS / "study_182_design.json").read_bytes()
    assert criterion["design_sha256"] == hashlib.sha256(raw).hexdigest()
    assert tuple(criterion["predictions"]) == R.PREDICTED
    assert "a bundle's own files only" in criterion["read_on"] and "tools/study_182_reading.py" in criterion["read_on"], (
        "every prediction is one a bundle can be read for, by a reader written first")
    assert R.CRITERION == "graph_scale_dynamics/resources/readings/study_182_criterion.json"
    studies = json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]
    mine = next(entry for entry in studies if entry["id"] == "182")
    assert mine["criterion"].endswith("study_182_criterion.json")


def test_the_reader_s_bands_are_the_criterion_s():
    said = json.loads((READINGS / "study_182_criterion.json").read_text(encoding="utf-8"))["predictions"]
    assert f"{R.KEEPERS_FROM:.0%} to {R.KEEPERS_TO:.0%} keep a lattice" in said["P1"]
    assert said["P2"].startswith(f"{R.OFFERED_FROM} to {R.OFFERED_TO} zones are offered")
    assert f"at least {R.HELD_SHARE:.0%} of the edges" in said["P4"] and "judged from ten edges" in said["P4"]
    assert R.EDGES_AT_LEAST == 10 and f"at least {R.BOTH_SHARE:.0%} of the steps" in said["P5"]
    assert "at least one in ten" in said["P5"] and R.BLIND_TO_THE_STARTS == 0.10
    assert f"within {R.ZONES_HOURS:g} hours of the check's end" in said["P6"]
    assert "N=4,096 and still does at 16,384" in said["P7"] and (R.JUDGE_N, R.CONFIRM_N) == (4096, 16384)


def test_the_law_in_focus_runs_on_the_design_s_three_seeds():
    plan = focus.plan(ROOT)
    assert plan["seeds"]["times"] == 1, "the usual three (911): the second three bought nothing a search uses"
