from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "docs" / "paper" / "SKELETON.md"
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_every_reader_the_skeleton_names_is_a_tool_of_the_tree():
    text = PAGE.read_text(encoding="utf-8")
    named = set(re.findall(r"`tools/([a-z0-9_]+\.py)`", text))
    assert {"blind_census.py", "healing_scaling.py", "low_n_reading.py", "study_194_reading.py"} <= named
    assert sorted(name for name in named if not (ROOT / "tools" / name).is_file()) == []


def test_every_reading_a_claim_stands_on_is_committed():
    text = PAGE.read_text(encoding="utf-8")
    named = set(re.findall(r"`([a-z0-9_]+\.json)`", text))
    assert {"study_193_blind_census.json", "study_193_healing_scaling.json", "low_n_criterion_1.json",
            "study_193_low_n_reading.json"} <= named
    assert sorted(name for name in named if not (READINGS / name).is_file()) == []


def test_each_claim_says_what_it_lacks_and_the_page_has_no_long_dash():
    text = PAGE.read_text(encoding="utf-8")
    claims = re.findall(r"^## Claim \d", text, re.M)
    assert len(claims) == 4 and text.count("**Lacks**") == len(claims)
    assert "\u2014" not in text and "\u2013" not in text
