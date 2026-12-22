from __future__ import annotations

import gzip
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
RECORD = READINGS / "study_187_record.json"
CENSUS = READINGS / "study_187_certified_census.json"


def _decision(law: str, when: str, rungs: list[tuple[int, list[str]]]) -> dict:
    return {"candidate_id": law, "created_utc": when, "decision_id": when,
            "inputs_json": json.dumps({"rungs": [{"n": n, "seeds": [{"termination": end} for end in ends]}
                                                 for n, ends in rungs]})}


def _gz(rows: list[dict]) -> bytes:
    return gzip.compress("".join(json.dumps(row) + "\n" for row in rows).encode("utf-8"))


def test_187_s_record_is_dex_187_s_laws_and_classes():
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    assert record["dex"] == "dex_187_2026-12-06T21-41-32Z" and record["dex_made_utc"] == "2026-12-06T21:41:31Z"
    assert record["dex_sha256"].startswith("1f314c7887efb1e3")
    assert record["science"]["estimator_fingerprint"] == "e639334808716378"
    assert record["counts"] == {"zones": 170, "laws": 376, "laws_read": 352, "read_at_two_sizes": 328,
                                "classes_916": 39}
    assert sum(record["classes_916"].values()) == len(record["laws"]) == 352


def test_187_s_census_is_how_much_of_it_the_rule_of_989_would_have_let_through():
    census = json.loads(CENSUS.read_text(encoding="utf-8"))
    assert census["bundle"] == "study_187_2026-12-06T21-35-43Z" and census["certified_under"] == "gsd-certified-1"
    assert census["laws"] == 4070 and census["sizes"] == 14017
    rows = {(row["regime"], row["n"]): row for row in census["by_regime_and_n"]}
    assert [rows[("zero_temperature", n)]["certified"] for n in (64, 4096, 65536)] == [0.8726, 0.7373, 0.55]
    assert [rows[("equilibrium", n)]["certified"] for n in (64, 4096, 16384)] == [0.4439, 0.3248, 0.1277]
    assert [rows[("equilibrium", n)]["completed_only"] for n in (64, 256, 1024)] == [0.2427, 0.2392, 0.2676]
    assert all(row["certified"] == row["completed_only"] for (regime, _), row in rows.items()
               if regime == "zero_temperature"), "nothing freezes at zero temperature: it completes or not"
    assert census["classed"] == {"laws": 352, "both_class_sizes_in_these_records": 23, "both_certified": 6,
                                 "equilibrium_with_both_sizes_here": 5, "equilibrium_with_a_certified_class_size": 0}
