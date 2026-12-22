from __future__ import annotations

import base64
import gzip
import json
import re
import sys
from pathlib import Path

from graph_scale_dynamics.reporting import study_explorer as E
from tests.support.explorer_study import write_study

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import study_explorer as tool


def _record(study: Path, index: int = 0) -> dict:
    return json.loads((study / "study.json").read_text())["campaigns"][index]


def _data(page: str) -> dict:
    blob = re.search(r'<script type="application/octet-stream" id="explorer-data" data-encoding="gzip\+base64">'
                     r'([A-Za-z0-9+/=]+)</script>', page)
    assert blob, "the data rides inside the page"
    return json.loads(gzip.decompress(base64.b64decode(blob.group(1))))


def test_the_tool_writes_one_for_a_bundle_without_one(tmp_path, capsys):
    study = write_study(tmp_path, laws=8)
    out = tmp_path / "explorer.html"
    assert tool.main([str(study), "--out", str(out)]) == 0
    assert "4 campaign(s), 52 laws" in capsys.readouterr().out
    data = _data(out.read_text())
    assert data["study"]["study_id"] == "999" and data["title"] == "Study 999: the explorer, 2026-10-03T00:00:00Z"
    table = tmp_path / "table.json"
    table.write_text(json.dumps({"cells": {}}))
    assert tool.main([str(study), "--out", str(out), "--calibration", str(table)]) == 0
    assert _data(out.read_text())["families"] == {}, "--calibration names the table to draw the families from"


def test_an_empty_study_still_has_a_page():
    data = E.document([], title="Study 1: the explorer", study={"study_id": "1"})
    assert data["rows"] == {"law": [], "n": []} and data["laws"] == {}
    assert _data(E.render(data))["rows"]["law"] == []
    assert "could not be made: why" in E.unavailable("t", "why")


def test_the_family_ranking_rides_in_the_bundle_as_fields_of_the_explorer():
    from graph_scale_dynamics.reporting import study_explorer as E
    rows = [key for key, *_ in E.ROW_FIELDS]
    laws = [key for key, *_ in E.LAW_FIELDS]
    assert "family_distance" in rows
    assert {"nearest", "nearest_distance"} <= set(laws)
    assert not {"verdict", "novelty", "limiting"} & set(laws), "the discovery score's fields are gone"
