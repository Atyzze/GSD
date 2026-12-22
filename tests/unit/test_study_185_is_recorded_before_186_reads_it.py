from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "graph_scale_dynamics" / "resources" / "readings" / "study_185_record.json"


def _dex() -> dict:
    starts = {name: {"state": "dark", "did": "a graph"} for name in ("empty", "given")}
    starts.update({name: {"state": "kept", "did": "untouched"}
                   for name in ("square", "triangular", "cubic", "bcc", "fcc", "tesseract")})
    above = {"read": True, "n": 16384, "seeds": 1, "states": {**{k: v["state"] for k, v in starts.items()},
                                                              "fcc": "another"}}
    law = {"conditions": {"n": 4096, "starts": starts, "above": above}, "seen": [{"code": "S1-C1-G1"}]}
    return {"made_utc": "2026-12-03T00:00:00Z", "science": {"sha256": "x"},
            "zones": [{"zone": 1, "key": "k", "laws": {"a" * 64: law, "b" * 64: {"conditions": {}}},
                       "status": "not mapped"}]}


def test_185_s_record_is_dex_185_s_laws_and_classes():
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    assert record["dex"] == "dex_185_2026-12-03T14-46-25Z/dex.json"
    assert record["science"]["estimator_fingerprint"] == "e639334808716378"
    assert record["science"]["calibration_cells_sha256"].startswith("f523d0ba")
    assert record["counts"] == {"zones": 128, "laws": 325, "laws_read": 315, "read_at_two_sizes": 295,
                                "classes_916": 37}
    assert sum(record["classes_916"].values()) == len(record["laws"]) == 315
    assert all(len(law["words"]) == 8 for law in record["laws"].values())
