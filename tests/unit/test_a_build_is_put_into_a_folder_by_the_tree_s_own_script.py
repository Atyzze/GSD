from __future__ import annotations

import hashlib
import io
import json
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

from graph_scale_dynamics.infrastructure import archives

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools" / "apply_build.py"
RECORD = "tests/fixtures/build_files.json"


def _build(number: int, files: dict[str, str]) -> list[tuple[str, bytes]]:
    top = f"graph_scale_dynamics_build_{number}"
    held = {**{name: text.encode() for name, text in files.items()}, "BUILD_NUMBER": f"{number}\n".encode()}
    held[RECORD] = json.dumps({"build": number, "files": {n: hashlib.sha256(p).hexdigest() for n, p in held.items()}}).encode()
    return [(f"{top}/{name}", payload) for name, payload in sorted(held.items())]


def _run(archive: Path, *words: str, say: str = "", where: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(TOOL), str(archive), *words], input=say, capture_output=True, text=True, cwd=where)


@pytest.fixture
def builds(tmp_path):
    one = archives.write(tmp_path / "GSD7.zip", _build(7, {"main.py": "7", "tools/old.py": "o", "tools/kept.py": "k", "docs/deep/a.md": "a"}))
    two = archives.write(tmp_path / "GSD8.zip", _build(8, {"main.py": "8", "tools/kept.py": "k", "tools/new.py": "n"}))
    return one, two


def test_it_asks_first_and_does_nothing_where_the_answer_is_not_yes(tmp_path, builds):
    folder = tmp_path / "study"
    said = _run(builds[0], str(folder), where=tmp_path)
    assert said.returncode == 1 and f"Apply build 7 to {folder} and commit/tag it? [y/N]" in said.stdout and not folder.exists()


def test_a_newer_build_goes_over_an_older_one_and_leaves_what_no_build_put_there(tmp_path, builds):
    folder = tmp_path / "study"
    assert _run(builds[0], str(folder), say="y\n", where=tmp_path).returncode == 0
    (folder / "instance").mkdir()
    (folder / "instance" / "data").write_text("the database")
    (folder / "import").mkdir()
    (folder / "import" / "dex_1.zip").write_text("theirs")
    (folder / "main.py").write_text("changed here")
    done = _run(builds[1], where=folder, say="y\n")
    assert done.returncode == 0, done.stderr
    assert "1 files new" in done.stdout and "2 no longer in a build and removed" in done.stdout and "changed here since build 7 and overwritten: main.py" in done.stdout
    assert (folder / "main.py").read_text() == "8" and (folder / "BUILD_NUMBER").read_text() == "8\n"
    assert not (folder / "tools" / "old.py").exists() and not (folder / "docs").exists() and (folder / "tools" / "new.py").is_file()
    assert (folder / "instance" / "data").read_text() == "the database" and (folder / "import" / "dex_1.zip").is_file()
    back = _run(builds[0], str(folder), "--yes", where=tmp_path)
    assert back.returncode != 0 and "holds build 8, newer than 7" in back.stderr


def test_a_file_no_longer_in_a_build_stays_where_it_was_changed_here(tmp_path, builds):
    folder = tmp_path / "study"
    _run(builds[0], str(folder), "--yes", where=tmp_path)
    (folder / "tools" / "old.py").write_text("mine now")
    _run(builds[1], str(folder), "--yes", where=tmp_path)
    assert (folder / "tools" / "old.py").read_text() == "mine now"


def test_a_folder_with_files_and_no_build_and_an_archive_that_is_no_build_are_refused(tmp_path, builds):
    other = tmp_path / "other"
    other.mkdir()
    (other / "letters.txt").write_text("x")
    said = _run(builds[0], str(other), "--yes", where=tmp_path)
    assert said.returncode != 0 and "holds files and no build" in said.stderr and [p.name for p in other.iterdir()] == ["letters.txt"]
    for name, members, why in (("a.zip", [("dex_1/dex.json", b"{}")], "is no build"),
                               ("b.zip", [("graph_scale_dynamics_build_9/BUILD_NUMBER", b"8")], "says it is 8"),
                               ("c.zip", [("graph_scale_dynamics_build_9/BUILD_NUMBER", b"9"), ("graph_scale_dynamics_build_9/../up", b"x")], "a path no build holds")):
        said = _run(archives.write(tmp_path / name, members), str(tmp_path / "new"), "--yes", where=tmp_path)
        assert said.returncode != 0 and why in said.stderr and not (tmp_path / "new").exists() and not (tmp_path / "up").exists()


@pytest.mark.skipif(shutil.which("git") is None, reason="this host has no git")
def test_a_folder_that_is_a_repository_is_committed_and_tagged_with_only_the_build_s_files(tmp_path, builds):
    folder = tmp_path / "study"
    _run(builds[0], str(folder), "--yes", where=tmp_path)
    for words in (("init", "-q"), ("config", "user.name", "a"), ("config", "user.email", "a@example.org"), ("config", "commit.gpgsign", "false"),
                  ("add", "-A"), ("commit", "-qm", "seven")):
        subprocess.run(["git", "-C", str(folder), *words], check=True)
    (folder / "mine.txt").write_text("not the build's")
    done = _run(builds[1], str(folder), "--yes", where=tmp_path)
    assert "committed and tagged build-8" in done.stdout, done.stdout + done.stderr
    left = subprocess.run(["git", "-C", str(folder), "status", "--short"], capture_output=True, text=True).stdout
    assert left == "?? mine.txt\n"


@pytest.mark.skipif(shutil.which("zstd") is None, reason="this host has no zstd, which only an older archive needs")
def test_an_older_build_s_archive_goes_in_the_same_way(tmp_path):
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w") as packed:
        for name, payload in _build(7, {"tools/run.sh": "#!/bin/sh\n"}):
            info = tarfile.TarInfo(name)
            info.size, info.mode = len(payload), 0o755 if name.endswith(".sh") else 0o644
            packed.addfile(info, io.BytesIO(payload))
    archive = tmp_path / "GSD7.tar.zst"
    subprocess.run(["zstd", "-q", "-o", str(archive)], input=raw.getvalue(), check=True)
    assert _run(archive, str(tmp_path / "study"), "--yes", where=tmp_path).returncode == 0
    assert (tmp_path / "study" / "tools" / "run.sh").stat().st_mode & 0o111 and (tmp_path / "study" / "BUILD_NUMBER").read_text() == "7\n"
