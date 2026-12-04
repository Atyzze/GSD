from __future__ import annotations

import gzip
import json
from pathlib import Path

from graph_scale_dynamics.research import data_audit as D
from graph_scale_dynamics.research import study_record as R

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


def test_a_record_keeps_each_law_s_words_at_both_sizes_and_its_916_class():
    record = R.record_of(_dex(), study="1", name="dex.json", sha256="0" * 64)
    law = record["laws"]["a" * 64]
    assert law["words"] == "DDKKKKKK" and law["above"] == "DDKKKKAK" and law["code"] == "S1-C1-G1"
    assert R.words_of(law["above"], record["order"])["fcc"] == "another"
    assert record["counts"] == {"zones": 1, "laws": 2, "laws_read": 1, "read_at_two_sizes": 1, "classes_916": 1}
    assert R.differences(record, _dex()) == {"missing": [], "new": [], "words": [], "above": [], "class_916": []}
    changed = _dex()
    changed["zones"][0]["laws"]["a" * 64]["conditions"]["starts"]["square"]["state"] = "dark"
    assert [d["read"] for d in R.differences(record, changed)["words"]] == ["DDDKKKKK"]


def test_185_s_record_is_dex_185_s_laws_and_classes():
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    assert record["dex"] == "dex_185_2026-12-03T14-46-25Z/dex.json"
    assert record["science"]["estimator_fingerprint"] == "e639334808716378"
    assert record["science"]["calibration_cells_sha256"].startswith("f523d0ba")
    assert record["counts"] == {"zones": 128, "laws": 325, "laws_read": 315, "read_at_two_sizes": 295,
                                "classes_916": 37}
    assert sum(record["classes_916"].values()) == len(record["laws"]) == 315
    assert all(len(law["words"]) == 8 for law in record["laws"].values())


def test_the_data_audit_counts_copies_and_seeds_whose_lattice_chains_never_ran(tmp_path):
    bundle = tmp_path / "bundle"
    (bundle / "tables").mkdir(parents=True)
    for part in ("a", "b"):
        (bundle / part).mkdir()
        (bundle / part / "probe_calibration.json").write_text("{}" * 50, encoding="utf-8")
    rows = []
    for seed, capped in ((0, True), (1, False)):
        for chain in ("empty", "given", "square"):
            ran = chain != "square" or not capped
            rows.append({"campaign_id": "1", "candidate_id": "x", "n": 4096, "seed": seed, "chain": chain, "ran": ran,
                         "ended_at_cap": capped and chain == "empty", "sweeps_multiplier": 16 if seed else 4,
                         "final_edges": 10 if ran else 0, "peak_edges": 12 if ran else 0})
    with gzip.open(bundle / "tables" / "chains.ndjson.gz", "wt", encoding="utf-8") as handle:
        handle.write("\n".join(json.dumps(row) for row in rows) + "\n")
    found = D.audit(bundle)["bundle"]
    assert found["files"]["bytes_in_copies"] == 100
    assert found["seeds"]["seeds"] == 2 and found["seeds"]["seeds_a_chain_not_run"] == 1
    assert found["seeds"]["of_them_empty_at_the_cap"] == 1 and found["seeds"]["chains_not_run"] == {"square": 1}
    assert found["seeds"]["edge_share_by_start"] == {"4096": {"empty": 0.417, "given": 0.417, "square": 0.333}}
    assert found["seeds"]["seeds_at_two_multipliers"] == 0 and found["seeds"]["largest_one_chain_share"] == {"4096": 0.5}
