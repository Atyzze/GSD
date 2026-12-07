from __future__ import annotations

import os
from pathlib import Path

from graph_scale_dynamics.services.api import admin_link

PHRASE = "one-for-every-study"
OWN = "this-folder-s-own"


def _folders(tmp_path: Path) -> tuple[Path, Path]:
    studies = tmp_path / "GSD"
    folder = studies / "187" / "main"
    folder.mkdir(parents=True)
    return studies, folder


def _of(folder: Path, **more) -> admin_link.Passphrase:
    return admin_link.Passphrase(folder / admin_link.PASSPHRASE_FILE, above=admin_link.files_above(folder), **more)


def test_a_file_above_the_study_s_folder_serves_it_and_the_folder_s_own_comes_first(tmp_path: Path):
    studies, folder = _folders(tmp_path)
    held = _of(folder)
    assert held.value() == "" and held.where()["in_force"] is False
    assert "no .admin-passphrase in this folder or above it" in held.where()["said"]
    (studies / admin_link.PASSPHRASE_FILE).write_text(PHRASE + "\n", encoding="utf-8")
    assert held.value() == PHRASE, "one file above the studies, read with no restart"
    where = held.where()
    assert where["in_force"] and where["own_folder"] is False and where["file"] == str(studies / admin_link.PASSPHRASE_FILE)
    assert "a folder above this one" in where["said"] and PHRASE not in str(where)
    other = studies / "188" / "main"
    other.mkdir(parents=True)
    assert _of(other).value() == PHRASE, "and it serves the next study's folder too"
    (folder / admin_link.PASSPHRASE_FILE).write_text(OWN + "\n", encoding="utf-8")
    assert held.value() == OWN and held.where()["own_folder"] is True, "the nearest file decides"
    assert _of(other).value() == PHRASE
    (folder / admin_link.PASSPHRASE_FILE).unlink()
    assert held.value() == PHRASE, "the folder's own taken away, the one above serves again"


def test_the_nearest_file_decides_even_when_it_holds_no_passphrase(tmp_path: Path):
    studies, folder = _folders(tmp_path)
    (studies / admin_link.PASSPHRASE_FILE).write_text(PHRASE + "\n", encoding="utf-8")
    (folder / admin_link.PASSPHRASE_FILE).write_text("\n", encoding="utf-8")
    held = _of(folder)
    assert held.value() == "", "an empty file in a folder turns the passphrase off for that folder alone"
    assert held.where()["in_force"] is False and "so no passphrase is in force" in held.where()["said"]


def test_a_file_above_that_another_user_owns_is_passed_over_and_said(monkeypatch, tmp_path: Path):
    studies, folder = _folders(tmp_path)
    (tmp_path / admin_link.PASSPHRASE_FILE).write_text("farther-up-and-ours\n", encoding="utf-8")
    planted = studies / admin_link.PASSPHRASE_FILE
    planted.write_text("planted-by-another\n", encoding="utf-8")
    mine = os.getuid()
    assert _of(folder).value() == "planted-by-another", "while every file is this user's, the nearest is taken"
    owners = {str(planted): mine + 1}
    real_stat = Path.stat

    class _OwnedByAnother:
        def __init__(self, found, uid):
            self._found, self.st_uid = found, uid

        def __getattr__(self, name):
            return getattr(self._found, name)

    def stat(path, **more):
        found = real_stat(path, **more)
        return _OwnedByAnother(found, owners[str(path)]) if str(path) in owners else found

    monkeypatch.setattr(Path, "stat", stat)
    held = _of(folder)
    assert held.value() == "farther-up-and-ours", "a shared folder above must not hand the fleet to who can write there"
    where = held.where()
    assert where["passed_over"] == [str(planted)] and "another user's file" in where["said"]
    own = folder / admin_link.PASSPHRASE_FILE
    own.write_text("the-folder-s-own\n", encoding="utf-8")
    owners[str(own)] = mine + 1
    assert _of(folder).value() == "the-folder-s-own", "the folder's own file is taken as it always was, whoever wrote it"


def test_the_run_looks_in_its_own_folder_and_above_unless_a_file_is_named(monkeypatch):
    from graph_scale_dynamics import PROJECT_ROOT
    monkeypatch.delenv(admin_link.PASSPHRASE_ENV, raising=False)
    found = admin_link.passphrase_from_environment()
    assert found.path == Path(PROJECT_ROOT) / admin_link.PASSPHRASE_FILE
    assert found.above == admin_link.files_above(PROJECT_ROOT) and len(found.above) >= 1
    assert found.above[0] == Path(PROJECT_ROOT).resolve().parent / admin_link.PASSPHRASE_FILE
    assert all(each.name == admin_link.PASSPHRASE_FILE for each in found.above)
    monkeypatch.setenv(admin_link.PASSPHRASE_ENV, "/elsewhere/phrase")
    named = admin_link.passphrase_from_environment()
    assert named.path == Path("/elsewhere/phrase") and named.above == (), "a named file is the only one read"
