from __future__ import annotations

import contextlib
import json
import shutil
import time
from pathlib import Path

import pytest

from graph_scale_dynamics.operations import dex as D
from graph_scale_dynamics.operations import dex_press, imports, names
from graph_scale_dynamics.services.api import focus_route
from tests.unit.test_a_healed_record_is_merged_with_another_dex import _classed, _record_and_folder

pytestmark = pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")


class _Repo:
    def __init__(self) -> None:
        self.flags: dict[str, str] = {}

    def get_flag(self, name: str, default: str = "") -> str:
        return self.flags.get(name, default)

    def set_flag(self, name: str, value: str) -> None:
        self.flags[name] = value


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


def test_the_dex_page_presses_this_folder_s_newest_dex_with_a_dex_ticked_in_the_import_folder(tmp_path, monkeypatch):
    root, own, other, made = _folder(tmp_path)
    repo = _Repo()
    repo.set_flag(D.FLAG, json.dumps({"path": str(own)}))
    monkeypatch.setattr(focus_route, "folder_root", lambda: root)
    said = focus_route.act(repo, {"do": "merge", "own": True, "dexes": [other.name]})["pressed"]
    path = Path(said["path"])
    assert path.parent == root / D.FOLDER and path.name.startswith("dex_187_191_merged_"), (
        "written beside the folder's own dex, under a name the folder's own never takes")
    assert said["by"] == "the Dex page" and said["parts"] == [D.name_of(own), D.name_of(other)]
    assert said["laws"] == 6 and said["classes"] == 1 and said["radius"] == 0.1
    assert said["held_back"]["laws"] == 4 and "4 laws read in as unverified prior" in said["prior"][0], (
        "the record read in as a folder reads it: its laws kept apart, given no reading and no class")
    assert said["matching"] == [{"part": D.name_of(other), "classes": 0, "matched": 0, "new": 0}]
    pressed = D.read_part(path)
    assert pressed[names.KEY][names.NUMBERED] == made[names.KEY][names.NUMBERED], "the folder's class numbers kept"
    assert dex_press.pressed(repo) == said and dex_press.pressing(repo) is None
    assert D.prune(root / D.FOLDER, "191", keep=own) == [] and path.exists(), "the folder's pruning leaves it alone"
    assert json.loads(repo.get_flag(D.FLAG))["path"] == str(own), "the folder's newest dex is still its own"


def test_a_merge_needs_two_dexes_named_in_the_import_folder_and_one_at_a_time(tmp_path, monkeypatch):
    root, own, other, _made = _folder(tmp_path)
    repo = _Repo()
    monkeypatch.setattr(focus_route, "folder_root", lambda: root)
    with pytest.raises(ValueError, match="this folder has written no dex yet"):
        focus_route.act(repo, {"do": "merge", "own": True, "dexes": [other.name]})
    repo.set_flag(D.FLAG, json.dumps({"path": str(own)}))
    with pytest.raises(ValueError, match="tick two dexes or more"):
        focus_route.act(repo, {"do": "merge", "own": False, "dexes": [other.name]})
    with pytest.raises(ValueError, match="no dex named 'dex_9.tar.zst' in the import folder"):
        focus_route.act(repo, {"do": "merge", "own": True, "dexes": ["dex_9.tar.zst"]})
    with pytest.raises(ValueError, match="no dex named '../export/"):
        focus_route.act(repo, {"do": "merge", "own": True, "dexes": [f"../export/{own.name}"]})

    @contextlib.contextmanager
    def open_repo():
        yield repo

    dex_press.claim(repo, [own, other])
    held = focus_route.act(repo, {"do": "merge", "own": True, "dexes": [other.name]}, open_repo=open_repo)
    assert held["already"] and held["pressing"]["parts"] == [D.name_of(own), D.name_of(other)], (
        "a second press waits for the first")
    assert not list((root / D.FOLDER).glob("dex_187_191_merged_*"))
    repo.set_flag(dex_press.PRESSING, "")
    from graph_scale_dynamics.operations import dex_writer
    from tests.unit.test_the_dex_is_written_every_hour_a_seed_was_read_and_says_its_steps import _writer_like
    children: list = []
    started: list = []
    like = _writer_like(children)

    def start(db, where, *, blobs, why, merge=None):
        started.append({"root": where, "why": why, "merge": list(merge or [])})
        return like(db, where, blobs=blobs, why=why)

    monkeypatch.setattr(dex_writer, "start", start)
    repo.db_target = "folder"
    try:
        first = focus_route.act(repo, {"do": "merge", "own": True, "dexes": [other.name]}, open_repo=open_repo)
        assert first["pressing"]["parts"] == [D.name_of(own), D.name_of(other)]
        assert started == [{"root": root, "why": "merged on the Dex page", "merge": [own, root / imports.FOLDER / other.name]}]
        assert first["pressing"]["pid"] == children[0].pid == dex_press.pressing(repo)["pid"], (
            "the merge runs in a process of its own, named in its claim")
        assert focus_route.act(repo, {"do": "merge", "own": True, "dexes": [other.name]}, open_repo=open_repo)["already"]
        children[0].kill()
        children[0].wait(15)
        time.sleep(0.2)
        assert dex_press.pressing(repo) is None, "a merge whose process is gone holds the button no longer"
    finally:
        for child in children:
            child.kill()
    repo.set_flag(dex_press.PRESSING, json.dumps({"contract": dex_press.CONTRACT, "started": time.time(),
                                                  "parts": [D.name_of(own)]}))
    assert dex_press.pressing(repo) is None, "a claim of a build before 1042, naming no process, holds nothing"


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
