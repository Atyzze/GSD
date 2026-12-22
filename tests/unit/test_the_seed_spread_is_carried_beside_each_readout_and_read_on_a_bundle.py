from __future__ import annotations

import gzip
import json
import math
from pathlib import Path

import pytest

from graph_scale_dynamics.observability import rung_starts
from graph_scale_dynamics.observability import seed_spread as S

ROOT = Path(__file__).resolve().parents[2]


def _summary(seeds: int = 3) -> dict:
    return {"starts_contract": rung_starts.CONTRACT,
            "empty": {"d_s": {"mean": 2.0, "se": 0.1, "seeds": seeds}, "mean_degree": {"mean": 4.0, "se": 0.2,
                                                                                       "seeds": 2},
                      "reach": {"mean": 0.0, "se": 0.0, "seeds": seeds}},
            "given": {"d_s": {"mean": 1.9, "se": None, "seeds": 1}},
            "more_given": {"square": {"giant_fraction": {"mean": 1.0, "se": 0.0, "seeds": seeds}}}}


def test_the_spread_is_the_standard_deviation_over_seeds_and_relative_to_the_mean():
    found = S.spread([1.0, 2.0, 3.0, None, float("nan")])
    assert found["k"] == 3 and found["mean"] == 2.0 and found["s"] == 1.0 and found["r"] == 0.5
    assert S.spread([4.0]) is None and S.spread([]) is None
    assert S.spread([0.0, 0.0])["r"] is None, "no relative spread about a mean of zero"
    assert S.in_errors(2.0, [1.0, 1.0, None, 0.0]) == 2.0 and S.in_errors(2.0, [None]) is None
    assert S.in_errors(None, [1.0]) is None


def test_a_rung_s_spread_is_read_from_its_summary_as_se_times_root_k():
    found = S.of_summary(_summary())
    assert found["empty"]["d_s"] == [pytest.approx(0.1 * math.sqrt(3), rel=1e-3), pytest.approx(0.1 * math.sqrt(3) / 2,
                                                                                               rel=1e-3), 3]
    assert found["empty"]["mean_degree"][2] == 2 and found["empty"]["reach"] == [0.0, None, 3]
    assert "given" not in found, "a readout read on one seed has no spread"
    assert found["square"]["giant_fraction"] == [0.0, 0.0, 3]
    assert S.of_summary({"starts_contract": "another"}) is None and S.of_summary(None) is None


def _gz(path: Path, rows: list[dict]) -> None:
    with gzip.open(path, "wt", encoding="utf-8") as out:
        for row in rows:
            out.write(json.dumps(row) + "\n")
