from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from graph_scale_dynamics.operations import dex as D
from graph_scale_dynamics.operations import dex_press, imports, names
from tests.unit.test_a_healed_record_is_merged_with_another_dex import _classed, _record_and_folder

pytestmark = pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")


def _folder(tmp_path: Path) -> tuple[Path, Path, Path, dict]:
    made, _laws = _classed((2.0, 2.1))
    for row in made["chains"]:
        row["certified_under"] = "gsd-certified-3"
    root = tmp_path / "191"
    own = D.write(made, root / D.FOLDER, "191")
    record, _here = _record_and_folder()
    whole = D.merge([record], science={}, made_by={"study": "187", "folder": "a folder"})
    for row in whole["chains"]:
        row.pop("via", None)
    other = D.write(whole, root / imports.FOLDER, "187")
    return root, own, other, made


def test_a_merge_keeps_the_class_numbers_and_the_records_apart(tmp_path):
    root, own, other, made = _folder(tmp_path)
    found = dex_press.press([own, other], out=root / D.FOLDER, label="187_191_merged")
    said, path = found["said"], Path(found["path"])
    assert path.parent == root / D.FOLDER and path.name.startswith("dex_187_191_merged_")
    assert said["parts"] == [D.name_of(own), D.name_of(other)]
    assert said["laws"] == 6 and said["classes"] == 1 and said["radius"] == 0.1
    assert said["held_back"]["laws"] == 4 and "4 laws read in as unverified prior" in said["prior"][0], (
        "the record read in as a folder reads it: its laws kept apart, given no reading and no class")
    assert said["matching"] == [{"part": D.name_of(other), "classes": 0, "matched": 0, "new": 0}]
    assert D.read_part(path)[names.KEY][names.NUMBERED] == made[names.KEY][names.NUMBERED], "the folder's class numbers kept"
    assert D.prune(root / D.FOLDER, "191", keep=own) == [] and path.exists(), "a folder's pruning leaves a merged dex alone"


def test_the_last_dex_written_carries_each_class_with_its_centre_and_bounds_for_the_dex_page():
    made, laws = _classed((2.0, 2.1, 2.2, 3.0))
    for entry in made["laws"]:
        entry["codes"] = [f"S1-Z1-G{sorted(laws.values()).index(entry['law'])}"]
    found = D.class_rows(made)
    assert found["contract"] == D.CLASS_TABLE_CONTRACT and found["rule"] == D.CENTRE_RULE and found["radius"] == 0.1
    (row,) = found["classes"]
    assert row["name"] == "C1" and row["laws"] == 4 and row["centre"] == laws[2.1] and row["signatures"] == 1
    assert row["code"] == f"S1-Z1-G{sorted(laws.values()).index(laws[2.1])}", "the centre carries its code to be linked"
    assert row["groups"][0]["bounds"]["beta"] == [2.0, 3.0] and row["groups"][0]["near"] == 3
    assert "members" not in row, "the page needs the class, not its every law"
    assert found["not_classed"] == 0


def test_a_law_held_back_travels_with_its_spec_through_a_dex_written_read_and_merged(tmp_path):
    root, own, other, _made = _folder(tmp_path)
    made, _laws = _classed((2.0, 2.1))
    gone = {"law": "f" * 64, "code": "S176-C15-G7", "spec": {"terms": [{"op": "ollivier_curvature"}]},
            "from": "dex_187_2026-12-06T21-43-59Z", "why": "cannot run here: operator 'ollivier_curvature' is not "
                                                            "whitelisted for this campaign"}
    made["held_back"] = {"laws": 1, "law_ids": ["f" * 12], "held": [gone]}
    path = D.write(made, tmp_path / "out", "191")
    assert D.read_part(path)["held"] == [gone], "the dex read in again still names the law it held back, whole"
    said = dex_press.press([path, other], out=tmp_path / "merged", label="191_187")
    assert said["said"]["held"] == 1
    merged = json.loads(D.files(said["path"], (D.NAME,))[D.NAME])
    assert merged["held_back"]["held"] == [gone] and merged["held_back"]["law_ids"] == ["f" * 12], (
        "a merge of dexes carries every law a part held back, with its spec and why")
