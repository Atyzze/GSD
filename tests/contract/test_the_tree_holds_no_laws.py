from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
RESOURCES = "graph_scale_dynamics/resources"
AN_EXAMPLE = {f"{RESOURCES}/configs/candidate_sparse_anchor.json"}
CONTROLS = {f"{RESOURCES}/readings/{name}.json" for name in ("controls_criterion_2", "controls_criterion_3", "positive_control_criterion")}
WAIT_FOR_A_PLACE_IN_THE_DEX = {f"{RESOURCES}/hand_fed/known_answers.json", f"{RESOURCES}/hand_fed/lattice_lock_laws.json"}


def _files() -> list[str]:
    found = subprocess.run(["git", "ls-files", RESOURCES], cwd=ROOT, capture_output=True, text=True)
    if found.returncode == 0 and found.stdout:
        return [name for name in found.stdout.split("\n") if name.endswith(".json") and (ROOT / name).is_file()]
    return [path.relative_to(ROOT).as_posix() for path in (ROOT / RESOURCES).rglob("*.json")]


def test_no_file_of_the_tree_lists_laws():
    holding = {name for name in _files() if '"coeff"' in (ROOT / name).read_text(encoding="utf-8")}
    assert holding == AN_EXAMPLE | CONTROLS | WAIT_FOR_A_PLACE_IN_THE_DEX, "a law belongs in the dex, and the tree holds none"


def test_a_study_that_started_from_a_list_says_what_is_missing():
    from graph_scale_dynamics.operations import study_design as SD
    with pytest.raises(ValueError, match="study_194_laws.json, and the project holds no laws"):
        SD.listed_laws(SD.design_for(ROOT, "194"), ROOT)
