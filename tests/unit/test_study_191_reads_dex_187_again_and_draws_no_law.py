from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_the_heal_draws_no_law_and_its_criterion_was_committed_on_its_design():
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.operations import study_design as SD
    design = json.loads((READINGS / "study_191_design.json").read_text(encoding="utf-8"))
    criterion = json.loads((READINGS / "study_191_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((READINGS / "study_191_design.json").read_bytes()).hexdigest()
    assert design["law_budget"] == 0 and not design.get("campaigns")
    assert SD.dex_entry(design) is not None and focus.draws_none(ROOT, "191")
    assert set(criterion["predictions"]) == {"H1", "H2"}
    assert "tools/dex.py heal" in criterion["read_on"]


def test_the_words_of_the_heal_reading_are_its_criterion_s():
    from graph_scale_dynamics.operations import heal
    criterion = json.loads((READINGS / "study_191_criterion.json").read_text(encoding="utf-8"))
    assert set(heal.VERDICTS) <= set(criterion["words"])


def test_a_study_is_a_number():
    from graph_scale_dynamics.operations import study as S
    from graph_scale_dynamics.operations import study_design as SD
    register = json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))
    ids = [study["id"] for study in register["studies"]]
    assert all(study.isdigit() for study in ids), "every study in the register is a plain number"
    assert all(name[len("study_"):-len("_design.json")].isdigit() for name in
               (path.name for path in READINGS.glob("study_*_design.json"))), "every design is a numbered study's"
    assert ids[-2:] == ["190", "191"], "the heal of dex 187 is study 191, after 190 (187h from 1002 to 1006)"
    assert SD.design_for(ROOT, "187h") is None and SD.design_for(ROOT, "191")["study"] == "191"
    refused = S.study_choice("187h", root=ROOT, starting=True)
    assert refused and "a study is a number" in refused and "Nothing was created" in refused
    try:
        SD.study_order("187h")
    except ValueError as error:
        assert "a study is a number" in str(error)
    else:
        raise AssertionError("an id with a letter is no study")
