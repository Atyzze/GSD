from __future__ import annotations

from pathlib import Path

import pytest

from graph_scale_dynamics.operations import study_design as SD
from graph_scale_dynamics.scheduling.job_creation import first_seed, seeds_of

ROOT = Path(__file__).resolve().parents[2]


def test_a_first_seed_is_a_whole_number_from_0():
    design = SD.design_for(ROOT, "187")
    for wrong in (-1, 1.5, True, "3"):
        with pytest.raises(ValueError, match="first seed"):
            SD.first_seed_of(dict(design, ladder=dict(design["ladder"], first_seed=wrong)), design["campaigns"][0])
        with pytest.raises(ValueError, match="first seed"):
            first_seed({"study_design": {"first_seed": wrong}})
    assert first_seed(None) == 0 and first_seed({}) == 0 and seeds_of({"study_design": {"first_seed": 7}}, 2) == [7, 8]
