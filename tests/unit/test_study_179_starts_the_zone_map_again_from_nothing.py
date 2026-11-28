from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import study_design as SD

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_study_179_draws_blind_in_four_batches_on_new_seeds_and_reads_a_dex_first():
    design = SD.design_for(ROOT, "179")
    blind = [c for c in design["campaigns"] if c["kind"] == "blind"]
    assert len(blind) == 4 and design["law_budget"] * len(blind) == 10000, (
        "four campaigns for the blind draw, not ten")
    assert len(set(design["search_seeds"])) == 4
    for other in SD.designed_studies(ROOT):
        if other != "179":
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    assert design["dex"]["verified_first"] and design["focus"] is True
    assert "searched again from nothing it recorded" in design["decided"]["zone"]


def test_study_179_s_criterion_was_written_on_its_design_before_its_first_start():
    criterion = json.loads((READINGS / "study_179_criterion.json").read_text(encoding="utf-8"))
    raw = (READINGS / "study_179_design.json").read_bytes()
    assert criterion["design_sha256"] == hashlib.sha256(raw).hexdigest()
    assert set(criterion["predictions"]) == {"P1", "P2", "P3", "P4", "P5", "P6"}
    assert "pass no law over until a zone mapped here holds it" in criterion["question"]
