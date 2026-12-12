from __future__ import annotations

import os
import shutil

import pytest

from tests.integration.test_a_seeded_folder_focuses_on_its_best_seeded_law_postgres import (SCIENCE, _bundle, _law,
                                                                                            _open, _three)

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")


@pytest.fixture
def folder(isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.operations import study_seed
    monkeypatch.setattr(study_seed, "_science_of_this_folder", lambda: SCIENCE)
    repo = _open(isolated_postgres_schema.dsn)
    try:
        yield (repo, tmp_path, *_three(tmp_path))
    finally:
        repo.close()


def _taken(repo) -> dict[str, bool]:
    from graph_scale_dynamics.operations import focus, study_seed
    return {str(r["bundle"]): study_seed.selected(r) for r in study_seed.records(focus.load(repo))}


def test_a_file_still_being_copied_is_read_only_once_it_stands_unchanged_one_pass(folder):
    from graph_scale_dynamics.operations import imports
    repo, _tmp, place, bundle, *_ = folder
    steady: dict = {}
    assert imports.settle(repo, place, steady=steady) == [], "first seen: it may still be growing"
    table = bundle / "tables" / "laws.ndjson.gz"
    with open(bundle / "study.json", "a", encoding="utf-8") as handle:
        handle.write(" ")
    os.utime(bundle / "study.json", ns=(1, 1))
    assert imports.settle(repo, place, steady=steady) == [], "it changed since the last pass: still not read"
    assert table.is_file() and not _taken(repo)
    done = imports.settle(repo, place, steady=steady)
    assert [one["bundle"] for one in done] == [bundle.name] and _taken(repo) == {bundle.name: True}


def test_a_bad_file_beside_a_good_one_is_said_and_holds_nothing_back(folder):
    from graph_scale_dynamics.operations import imports
    repo, _tmp, place, bundle, *_ = folder
    (place / "study_999_broken.tar.zst").write_bytes(b"not a bundle at all")
    done = imports.settle(repo, place, steady=imports.stamps_of(place))
    said = {one["bundle"]: one for one in done}
    assert said[bundle.name].get("refused") is None and _taken(repo) == {bundle.name: True}
    assert "study_999_broken" in said and said["study_999_broken"]["refused"], "the bad one is named, with why"
    assert imports.settle(repo, place, steady=imports.stamps_of(place)) == [], "and not tried again while unchanged"


def test_a_folder_that_cannot_be_read_lets_nothing_go(folder, monkeypatch):
    from graph_scale_dynamics.operations import imports
    repo, _tmp, place, bundle, *_ = folder
    imports.settle(repo, place, steady=imports.stamps_of(place))
    real = type(place).iterdir

    def unreadable(path):
        if path == place:
            raise PermissionError("the folder is not readable now")
        return real(path)
    monkeypatch.setattr(type(place), "iterdir", unreadable)
    done = imports.settle(repo, place, steady={})
    assert done and done[0]["scan"] == "failed" and _taken(repo) == {bundle.name: True}, (
        "a scan that fails is not a file taken out")


def test_a_file_of_the_same_name_with_other_laws_lets_the_old_go_and_reads_the_new(folder):
    from graph_scale_dynamics.operations import focus, imports, study_seed
    repo, tmp, place, bundle, best, next_, low = folder
    imports.settle(repo, place, steady=imports.stamps_of(place))
    shutil.rmtree(bundle)
    fresh, fresh_spec = _law(0.31)
    _bundle(place, bundle.name, [(fresh, fresh_spec, 44, "S174C2G9")], [])
    done = imports.settle(repo, place, steady=imports.stamps_of(place))
    assert any(one.get("replaced") for one in done), done
    record = next(r for r in study_seed.records(focus.load(repo)) if r["bundle"] == bundle.name)
    assert study_seed.selected(record) and fresh in record["laws"], "the new file's laws are what it now brings"


def test_a_record_whose_file_left_before_the_folder_read_itself_is_kept(folder):
    from graph_scale_dynamics.operations import imports, study_seed
    repo, tmp, place, bundle, *_ = folder
    study_seed.seed(repo, bundle, science=SCIENCE)
    shutil.move(str(bundle), str(tmp / "elsewhere"))
    assert imports.settle(repo, place, steady={}) == [], (
        "read in before 1070 and gone from the folder since: never seen here, so not let go on the upgrade")
    assert _taken(repo) == {bundle.name: True}


def test_a_dex_this_folder_wrote_is_not_read_into_it(folder, monkeypatch):
    from graph_scale_dynamics.operations import dex, study_seed
    repo, *_ = folder
    monkeypatch.setattr(dex, "folder_id", lambda _repo: "folder-1")
    own = {"name": "dex_176_2026-12-12T10-00-00Z", "kind": "dex", "folder_id": "folder-1"}
    assert "a dex this folder wrote" in study_seed.own_dex(repo, own)
    assert study_seed.own_dex(repo, dict(own, folder_id="folder-2")) is None
    assert study_seed.own_dex(repo, dict(own, kind="study bundle")) is None
