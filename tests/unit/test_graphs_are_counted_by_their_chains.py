from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.observability.rung_distribution import starts_per_law
from graph_scale_dynamics.operations import study_design as SD
from tests.support import designs

ROOT = Path(__file__).resolve().parents[2]


def test_a_law_runs_from_empty_and_every_start_its_campaign_gives():
    assert starts_per_law({"sampling_contract": {"given_starts": [{"name": "a"}, {"name": "b"}]}}) == 3
    assert starts_per_law({}) == 2 and starts_per_law(None) == 2, "from empty and from random where no start is named"


def test_a_study_on_eight_starts_grows_eight_graphs_a_seed_number():
    design = designs.a_design()
    base = json.loads((ROOT / "graph_scale_dynamics" / "resources" / "configs" / "campaign_engine_survey.json")
                      .read_text(encoding="utf-8"))
    for index, entry in enumerate(design["campaigns"]):
        assert starts_per_law(SD.campaign_spec(design, base, entry, index)) == 8
