from __future__ import annotations

from pathlib import Path

from graph_scale_dynamics.operations import focus

ROOT = Path(__file__).resolve().parents[2]


def test_the_law_in_focus_runs_on_the_design_s_three_seeds():
    plan = focus.plan(ROOT)
    assert plan["seeds"]["times"] == 1, "the usual three (911): the second three bought nothing a search uses"
