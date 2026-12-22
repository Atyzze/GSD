from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def _design() -> dict:
    return json.loads((READINGS / "study_191_design.json").read_text(encoding="utf-8"))


def test_191_is_190_s_blind_draw_on_new_laws_with_its_dexes_read_again_to_both_class_sizes():
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.operations import study_design as SD
    design, before = _design(), json.loads((READINGS / "study_190_design.json").read_text(encoding="utf-8"))
    assert [c["kind"] for c in design["campaigns"]] == ["blind"] * 4 and design["law_budget"] == 2500
    assert not focus.draws_none(ROOT, "191"), "the merge study draws blind and builds its own dex"
    for same in ("axes", "starts", "engine", "limits", "starts_reading", "terms_left_out", "groups", "focus_plan",
                 "campaigns"):
        assert design[same] == before[same], same
    assert design["ladder"]["budgets"] == before["ladder"]["budgets"] and design["ladder"]["first_seed"] == 9
    earlier = {seed for path in READINGS.glob("study_*_design.json") if path.name != "study_191_design.json"
               for seed in json.loads(path.read_text(encoding="utf-8")).get("search_seeds") or []}
    assert len(set(design["search_seeds"])) == 4 and not set(design["search_seeds"]) & earlier, "new laws, drawn"
    entry = SD.dex_entry(design)
    assert entry["verified_first"] and entry["kind"] == "seed"
    assert SD.verify_level(design) == 16384, "a dex is read again to both sizes a class is read at"


def test_its_criterion_was_committed_on_its_design_and_keeps_the_heal_s_predictions():
    from graph_scale_dynamics.operations import heal
    criterion = json.loads((READINGS / "study_191_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((READINGS / "study_191_design.json").read_bytes()).hexdigest()
    assert set(criterion["predictions"]) == {"M1", "M2", "M3", "M4", "M5", "M6"}
    assert "differs is 0" in criterion["predictions"]["M3"] and "zero-temperature" in criterion["predictions"]["M4"]
    assert "tools/study_191_reading.py" in criterion["read_on"]
    assert heal.VERDICTS == ("verified", "healed", "differs", "refused", "unread")
