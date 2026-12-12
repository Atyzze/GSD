from __future__ import annotations

import gzip
import json
import math
from pathlib import Path

from tools import density_reading as R

CUT = "2026-12-11T09:22:44Z"


def _criterion() -> dict:
    return json.loads((R.READINGS / R.CRITERION).read_text(encoding="utf-8"))


def test_the_criterion_is_committed_after_the_bundle_it_was_read_on_and_names_both_predictions():
    found = _criterion()
    assert found["contract"] == R.CONTRACT and found["study"] == "192" and found["cut_utc"] == CUT
    assert found["committed_utc"] > found["cut_utc"], "committed after the bundle whose laws it was measured on"
    assert set(found["predictions"]) == {"D1", "D2"}
    assert (found["finite_at_least"], found["zero_at_most"]) == (0.9, 0.2)
    assert found["least"] == {R.FINITE: 200, R.ZERO: 100}
    assert "808 of 841" in found["numbers_from"] and "56 of 571" in found["numbers_from"]


def test_a_rise_is_the_slope_of_the_mean_degree_on_log_n_over_its_mean_and_needs_three_sizes_in_range():
    points = [(n, 1.0 + 0.2 * math.log(n)) for n in (64, 256, 1024, 4096)]
    mean = sum(d for _, d in points) / len(points)
    assert abs(R.drift(points) - 0.2 / mean) < 1e-9
    assert R.drift([(64, 2.0), (256, 2.0), (1024, 2.0)]) == 0.0
    assert R.drift([(64, 0.0), (256, 2.0), (1024, 2.1), (4096, 32.0)]) is None, (
        "the empty graph and the cap are no density a law holds: two sizes left are too few")


def _write(folder: Path, name: str, rows: list[dict]) -> None:
    with gzip.open(folder / "tables" / f"{name}.ndjson.gz", "wt", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")


def _bundle(folder: Path) -> Path:
    (folder / "tables").mkdir(parents=True)
    (folder / "study.json").write_text(json.dumps({"campaigns": [
        {"campaign_id": "1", "study_design": {"kind": "blind"}},
        {"campaign_id": "7", "study_design": {"kind": "focus"}}]}))
    laws = [("1", "hot-before", R.FINITE, "2026-12-11T08:00:00Z", 0.3),
            ("1", "hot-after", R.FINITE, "2026-12-11T10:00:00Z", 0.3),
            ("1", "cold-after", R.ZERO, "2026-12-11T10:00:00Z", 0.0),
            ("7", "hot-in-focus", R.FINITE, "2026-12-11T10:00:00Z", 0.3)]
    _write(folder, "laws", [{"campaign_id": c, "candidate_id": law, "regime": regime} for c, law, regime, _, _ in laws])
    _write(folder, "runs", [{"campaign_id": c, "candidate_id": law, "created_utc": first}
                            for c, law, _, first, _ in laws])
    _write(folder, "rung_readings", [{"campaign_id": c, "candidate_id": law, "start": start, "n": n,
                                      "mean_degree": 1.5 + slope * math.log(n)}
                                     for c, law, _, _, slope in laws for n in (64, 256, 1024)
                                     for start in ("empty", "square")])
    return folder


def test_the_reader_counts_the_blind_draw_s_chain_from_empty_on_each_side_of_the_cut(tmp_path):
    root = _bundle(tmp_path / "bundle")
    laws = R.laws_of(root)
    assert sorted(law["law"] for law in laws) == ["cold-after", "hot-after", "hot-before"], (
        "a focus campaign's laws are no blind draw")
    criterion = dict(_criterion(), least={R.FINITE: 1, R.ZERO: 1})
    found = R.read(root, criterion)
    assert found["before"][R.FINITE] == {"laws": 1, "rising": 1, "share": 1.0}
    assert found["after"][R.FINITE] == {"laws": 1, "rising": 1, "share": 1.0}
    assert found["after"][R.ZERO] == {"laws": 1, "rising": 0, "share": 0.0}
    assert {k: v["verdict"] for k, v in found["verdicts"].items()} == {"D1": "holds", "D2": "holds"}
    assert {v["verdict"] for v in R.read(root, _criterion())["verdicts"].values()} == {"not yet"}, (
        "judged only once enough laws were first run after the cut")
