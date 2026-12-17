from __future__ import annotations

import gzip
import json
from pathlib import Path

from graph_scale_dynamics.research import blind_census as B

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def _law(code: str, regime: str, top_n, score: int = 0, chain: str | None = None, d=None, campaign: str = "1") -> dict:
    return {"campaign_id": campaign, "candidate_id": code.ljust(64, "0"), "code": code, "regime": regime, "top_n": top_n,
            "law_score": {"score": score, "chain": chain, "d": d, "to_n": top_n}}


def test_the_census_counts_how_far_each_blind_law_was_read_and_what_scores_on_which_chain():
    laws = [_law("a", "zero_temperature", 1024), _law("b", "zero_temperature", 65536, 38, "empty", 1.02),
            _law("c", "zero_temperature", 262144, 19, "random", 1.21), _law("d", "zero_temperature", 16384, 1, "bcc", 2.9),
            _law("e", "equilibrium", None), _law("f", "equilibrium", 64), _law("g", "equilibrium", 4096, campaign="5")]
    found = B.census(laws, ["1"])
    assert found["laws"] == 6, "a law of another campaign is not of the blind draw"
    zero = found["regimes"]["zero_temperature"]
    assert zero["reach"] == {"1024": 1, "16384": 1, "65536+": 2} and zero["scoring"] == 3
    assert zero["by_chain"] == {"empty": 1, "random": 1, "bcc": 1} and zero["twins_scoring"] == 2
    assert zero["twins_d"] == [1.02, 1.21] and zero["bands"] == {"31+": 1, "19-30": 1, "1-4": 1}
    assert found["regimes"]["equilibrium"]["reach"] == {"64": 1, "not read": 1}
    assert found["scoring"] == 3 and found["twins_scoring"] == 2 and found["twins_most_d"] == 1.21
    table = B.lines(found)
    assert table[1].startswith("regime | laws | to 64 |") and "zero_temperature | 4 | 0 | 0 | 1 | 0 | 1 | 2 | 3 | 2 | 1.02 to 1.21 | 1" == table[3]


def test_193_s_blind_draw_is_counted_from_its_bundle_of_the_15th():
    found = json.loads((READINGS / "study_193_blind_census.json").read_text(encoding="utf-8"))
    assert found["study"] == "193" and found["bundle"] == "study_193_2026-12-15T09-26-03Z"
    assert found["laws"] == 10000 and found["scoring"] == 85 and found["twins_scoring"] == 17
    assert found["twins_most_d"] < 1.25, "no blind law of 10,000 grows more than a line from empty or random"
    assert {regime: row["laws"] for regime, row in found["regimes"].items()} == {"equilibrium": 4905,
                                                                               "zero_temperature": 5095}


def test_193_s_record_is_its_dex_of_the_15th_and_reads_with_187_s_science():
    record = json.loads((READINGS / "study_193_record.json").read_text(encoding="utf-8"))
    base = json.loads((READINGS / "study_187_record.json").read_text(encoding="utf-8"))
    assert record["study"] == "193" and record["dex"] == "dex_193_2026-12-15T09-20-58Z"
    assert record["counts"] == {"zones": 485, "laws": 710, "laws_read": 351, "read_at_two_sizes": 282,
                                "classes_916": 16}
    assert record["science"]["estimator_fingerprint"] == base["science"]["estimator_fingerprint"], (
        "193 reads with the probes 187 was recorded with: the two records compare")
    assert sum(record["classes_916"].values()) == len(record["laws"]) == record["counts"]["laws_read"]


def test_the_reader_takes_a_bundle_folder(tmp_path):
    from tools import blind_census as T
    (tmp_path / "tables").mkdir()
    (tmp_path / "study.json").write_text(json.dumps({"study_id": "9", "built_utc": "t", "campaigns": [
        {"campaign_id": "1", "study_design": {"kind": "blind"}}, {"campaign_id": "2", "study_design": {"kind": "zone"}}]}))
    rows = [_law("a", "zero_temperature", 1024, 5, "empty", 1.0), _law("b", "equilibrium", 64, campaign="2")]
    (tmp_path / "tables" / "laws.ndjson.gz").write_bytes(gzip.compress("".join(json.dumps(r) + "\n" for r in rows).encode()))
    found = T.reading(tmp_path)
    assert found["study"] == "9" and found["laws"] == 1 and found["campaigns"] == ["1"] and found["twins_scoring"] == 1
