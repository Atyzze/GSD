from __future__ import annotations

import gzip
import json
from pathlib import Path

import pytest

from tools import study_196_reading as R

TRIAL = Path(__file__).resolve().parents[1] / "fixtures" / "study_196_trial_two_laws.json.gz"


def _bundle(folder: Path, change=None) -> Path:
    held = json.loads(gzip.decompress(TRIAL.read_bytes()))
    if change:
        change(held["tables"])
    root = folder / held["from"]
    (root / "tables").mkdir(parents=True)
    (root / "study.json").write_text(json.dumps(held["study"]), encoding="utf-8")
    for name, rows in held["tables"].items():
        (root / "tables" / f"{name}.ndjson.gz").write_bytes(gzip.compress("".join(json.dumps(row) + "\n" for row in rows).encode()))
    return root


def test_a_young_bundle_is_read_whole_and_what_counts_laws_is_not_judged_yet(tmp_path):
    found = R.reading(_bundle(tmp_path))
    assert found["progress"] == {"drawn": 2, "ended_in_order": 0, "judged_at": 10_000, "whole": False}
    assert [found[bar]["holds"] for bar in ("Q1", "Q2", "Q3", "Q4", "Q5")] == [True] * 5, {bar: found[bar]["read"] for bar in R.BARS}
    assert "48 runs, 0 holding more than one start" in found["Q1"]["read"]
    assert [found[bar]["holds"] for bar in ("Q6", "Q7", "Q8")] == [None] * 3 and not found["Q7"]["judged"]
    assert len(R.lines(found)) > len(R.BARS)


def test_laws_that_ended_are_counted_and_a_gate_that_stopped_a_scoring_law_fails_its_bar(tmp_path):
    def ended(tables):
        for law in tables["laws"]:
            law["decision"] = dict(law.get("decision") or {}, action="stop", rule="empty")
        tables["laws"][0]["law_score"] = {"score": 19}
        tables["decisions"].append({"candidate_id": tables["laws"][0]["candidate_id"], "action": "stop", "rule": "empty", "facts_json": "{}"})

    found = R.reading(_bundle(tmp_path, ended))
    assert found["progress"]["ended_in_order"] == 2 and found["Q7"]["read"].endswith("193's rate gives 0.0")
    assert found["Q6"]["holds"] is False and list(found["Q6"]["wrong"]) == ["empty"]


@pytest.mark.parametrize("bar, spoil", [
    ("Q1", lambda tables: tables["chains"].append(dict(tables["chains"][0], chain="another"))),
    ("Q4", lambda tables: [row.update({"d_s": 9.0}) for row in tables["readings"][:1]]),
])
def test_a_spoilt_row_fails_its_bar(tmp_path, bar, spoil):
    assert R.reading(_bundle(tmp_path, spoil))[bar]["holds"] is False
