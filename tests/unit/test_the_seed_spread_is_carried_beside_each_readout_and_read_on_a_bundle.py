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


def test_the_dex_carries_only_the_seeds_that_differ_and_its_spread_is_the_rung_s():
    summary = _summary()
    spread = S.of_summary(summary)
    apart = S.seeds_apart(spread, 3)
    assert apart == {"empty": {"mean_degree": 2}}
    row = {"seeds": 3, "per_start": rung_starts.per_start_of(summary), "spread_seeds": apart}
    again = S.of_dex_reading(row)
    assert again.keys() == spread.keys()
    for start, cells in spread.items():
        for key, cell in cells.items():
            assert again[start][key][2] == cell[2]
            assert again[start][key][0] == pytest.approx(cell[0], rel=2e-3)


def test_a_rung_row_carries_the_spread_and_the_dex_keeps_the_seeds_that_differ():
    from graph_scale_dynamics.operations import dex
    from graph_scale_dynamics.reporting import study_tables as T
    row = T.rung_row("7", "law-a", 1024, "analysis-5.3.0", dict(_summary(), seeds=3))
    assert row["spread"] == S.of_summary(_summary())
    kept = dex._rung(row, "law-a", "the folder", "sha", "192")
    assert "spread" not in kept and kept["spread_seeds"] == {"empty": {"mean_degree": 2}}
    assert S.of_dex_reading(kept)["empty"]["d_s"][0] == pytest.approx(row["spread"]["empty"]["d_s"][0], rel=2e-3)


def test_the_trend_reads_the_slope_of_the_last_sizes_on_log_axes():
    falling = S.trend([(n, 3.0 / math.sqrt(n)) for n in (64, 256, 1024, 4096, 16384)])
    assert falling["slope"] == pytest.approx(-0.5) and falling["says"] == "falls"
    assert falling["sizes"] == [256, 1024, 4096, 16384], "the last four sizes"
    assert S.trend([(64, 1.0), (256, 1.0), (1024, 1.0)])["says"] == "flat or rises"
    assert S.trend([(64, 1.0), (256, 0.95), (1024, 0.9)])["says"] == "falls slowly"
    assert S.trend([(64, 1.0), (256, 0.5)]) is None and S.trend([(64, 0.0), (256, 0.0), (1024, 1.0)]) is None
    assert S.trend([(64, 9e-16), (256, 0.01), (1024, 0.01)]) is None, (
        "a spread at rounding's size is no spread: seeds that read a ring alike at 64 do not make a rise")
    assert S.read_on("d_s") == "s" and S.read_on("final_edges") == "r"


def _gz(path: Path, rows: list[dict]) -> None:
    with gzip.open(path, "wt", encoding="utf-8") as out:
        for row in rows:
            out.write(json.dumps(row) + "\n")


def test_the_reader_reads_a_bundle_s_spreads_and_their_trend(tmp_path, capsys):
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import seed_spread as tool
    tables = tmp_path / "study_1" / "tables"
    tables.mkdir(parents=True)
    readings, chains = [], []
    for n in (64, 256, 1024, 4096):
        for seed, sign in ((1, -1), (2, 0), (3, 1)):
            value = 2.0 + sign * 2.0 / math.sqrt(n)
            readings.append({"campaign_id": "1", "candidate_id": "law", "n": n, "seed": seed, "start": "empty",
                             "d_s": value, "d_s_se": 1.0 / math.sqrt(n), "half_volume_radius": None})
            chains.append({"campaign_id": "1", "candidate_id": "law", "n": n, "seed": seed, "chain": "empty",
                           "ran": True, "certified": seed != 3, "final_edges": n * (1 + sign * 0.1),
                           "final_mean_degree": 2.0})
    _gz(tables / "readings.ndjson.gz", readings)
    _gz(tables / "chains.ndjson.gz", chains)
    out = tmp_path / "spread.json"
    assert tool.main([str(tmp_path / "study_1"), "--json", str(out), "--rows", str(tmp_path / "rows.ndjson.gz")]) == 0
    said = json.loads(out.read_text())
    assert said["readouts"]["d_s"]["median_slope"] == pytest.approx(-0.5) and said["readouts"]["d_s"]["on"] == "s"
    assert said["readouts"]["final_edges"]["median_slope"] == pytest.approx(0.0, abs=1e-9), (
        "the relative spread of an extensive count, here a fixed share of N")
    assert said["probe_spread_in_its_errors"]["d_s"]["1024"]["median"] == pytest.approx(2.0)
    assert "final_mean_degree" not in said["readouts"], "a spread of zero is no trend"
    assert tool.main([str(tmp_path / "study_1"), "--certified", "--json", str(out)]) == 0
    assert json.loads(out.read_text())["readouts"]["d_s"]["series"] == 1
    assert tool.main([str(tmp_path)]) == 0 and tool.main([str(tmp_path / "nothing")]) == 2
    assert "refused" in capsys.readouterr().err
