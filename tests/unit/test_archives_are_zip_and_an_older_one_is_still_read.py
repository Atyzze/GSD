from __future__ import annotations

import hashlib
import io
import re
import shutil
import stat
import subprocess
import tarfile
import zipfile
from pathlib import Path

import pytest

from graph_scale_dynamics.infrastructure import archives as A
from graph_scale_dynamics.operations import dex, imports, study_seed

ROOT = Path(__file__).resolve().parents[2]
MEMBERS = [("dex_1/dex.json", b"{}" * 50), ("dex_1/tables/laws.ndjson.gz", bytes(range(256)) * 9)]


def _tar(members) -> bytes:
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w") as archive:
        for name, payload in members:
            info = tarfile.TarInfo(name)
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
    return raw.getvalue()


@pytest.fixture
def old(tmp_path, monkeypatch):
    def make(name: str, members=MEMBERS, *, whole: bool = True) -> Path:
        path = tmp_path / name
        path.write_bytes(A.OLD_FIRST + _tar(members))
        return path

    program = tmp_path / "bin" / "zstd"
    program.parent.mkdir()
    program.write_text('#!/bin/sh\ntail -c +5 "$2"\n')
    program.chmod(0o755)
    monkeypatch.setenv("PATH", f"{program.parent}:/usr/bin:/bin")
    return make


def test_what_is_written_is_a_plain_zip_any_system_opens_and_the_same_bytes_each_time(tmp_path):
    one, two = A.write(tmp_path / "a" / "x.zip", MEMBERS), A.write(tmp_path / "b" / "x.zip", iter(MEMBERS))
    assert one.read_bytes() == two.read_bytes() and not list(tmp_path.rglob("*.partial"))
    with zipfile.ZipFile(one) as archive:
        assert archive.testzip() is None and archive.namelist() == [name for name, _payload in MEMBERS]
        assert {info.compress_type for info in archive.infolist()} == {zipfile.ZIP_DEFLATED}
        assert {stat.S_IMODE(info.external_attr >> 16) for info in archive.infolist()} == {0o644}
    assert A.read(one, ("dex.json",)) == {"dex.json": b"{}" * 50} and len(A.read(one)) == 2


def test_a_write_that_fails_leaves_nothing(tmp_path):
    def broken():
        yield "x/a", b"1"
        raise OSError("the disk filled")

    with pytest.raises(OSError):
        A.write(tmp_path / "x.zip", broken())
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("name", ["dex_1.tar.zst", "dex_1_tar.zst"])
def test_an_older_archive_reads_the_same_as_its_zip(tmp_path, old, name):
    was = old(name)
    assert A.stem(was) == "dex_1" == A.stem("dex_1.zip") == dex.name_of(was) == study_seed.name_of(was) and imports.is_bundle(was)
    made = A.to_zip(was, tmp_path / "zips")
    assert made.name == "dex_1.zip" and A.read(made) == A.read(was) == {A.inner(n): p for n, p in MEMBERS}
    with pytest.raises(ValueError, match="there already"):
        A.to_zip(was, tmp_path / "zips")
    with pytest.raises(ValueError, match="no .tar.zst"):
        A.to_zip(made)


def test_the_first_bytes_say_what_an_archive_is_not_its_name(tmp_path, old):
    renamed = old("dex_1.zip")
    assert A.is_old(renamed) and A.read(renamed, ("dex.json",)) == {"dex.json": b"{}" * 50}


def test_a_host_with_no_zstd_is_told_what_to_do_with_an_older_archive(tmp_path, old, monkeypatch):
    was = old("dex_1.tar.zst")
    monkeypatch.setenv("PATH", str(tmp_path / "nothing"))
    with pytest.raises(ValueError, match="no zstd program to open it: tools/to_zip.py"):
        A.read(was)
    said = imports.read_one(was)
    assert said["readable"] is False and "tools/to_zip.py" in said["why"]


def test_an_older_archive_that_stops_short_is_not_taken_for_whole(tmp_path, old):
    was = old("dex_1.tar.zst")
    (tmp_path / "bin" / "zstd").write_text('#!/bin/sh\ntail -c +5 "$2"\nexit 1\n')
    with pytest.raises(ValueError, match="could not read dex_1.tar.zst to its end"):
        A.to_zip(was, tmp_path / "zips")
    assert not list((tmp_path / "zips").iterdir())


def test_a_damaged_zip_and_a_file_that_is_no_archive_say_so(tmp_path):
    made = A.write(tmp_path / "x.zip", MEMBERS)
    raw = bytearray(made.read_bytes())
    at = raw.index(b"dex_1/dex.json") + len("dex_1/dex.json")
    raw[at:at + 6] = b"\xff" * 6
    made.write_bytes(bytes(raw))
    with pytest.raises(ValueError, match="damaged"):
        A.read(made)
    (tmp_path / "y.zip").write_bytes(b"no archive at all")
    with pytest.raises(ValueError, match="is no archive this reads"):
        A.read(tmp_path / "y.zip")


def test_nothing_lands_outside_the_folder_an_archive_is_unpacked_into(tmp_path, old):
    for path in (A.write(tmp_path / "up.zip", [("../up.txt", b"x")]), old("up.tar.zst", [("../up.txt", b"x")])):
        with pytest.raises(ValueError, match="outside its own folder"):
            A.unpack(path, tmp_path / "into" / "here")
    assert not (tmp_path / "into" / "up.txt").exists()
    link = tmp_path / "link.zip"
    with zipfile.ZipFile(link, "w") as archive:
        info = zipfile.ZipInfo("x/out")
        info.create_system, info.external_attr = 3, (stat.S_IFLNK | 0o777) << 16
        archive.writestr(info, str(tmp_path))
        archive.writestr("x/a.json", b"{}")
    A.unpack(link, tmp_path / "links")
    assert [p.name for p in (tmp_path / "links" / "x").iterdir()] == ["a.json"], "a link in an archive is left out"
    with pytest.raises(ValueError, match="refused"):
        A.unpack(link, tmp_path / "small", at_most=1)


@pytest.mark.skipif(shutil.which("zstd") is None, reason="this host has no zstd, which only an older archive needs")
def test_the_zstd_program_s_own_archive_becomes_a_zip_of_the_same_files(tmp_path):
    was = tmp_path / "study_9.tar.zst"
    subprocess.run(["zstd", "-q", "-o", str(was)], input=_tar(MEMBERS), check=True)
    made = A.to_zip(was)
    assert {n: hashlib.sha256(r()).hexdigest() for n, _s, r in A.entries(made)} == {n: hashlib.sha256(p).hexdigest() for n, p in MEMBERS}


def test_every_archive_is_opened_and_written_in_one_place():
    allowed = {"graph_scale_dynamics/infrastructure/archives.py", "tools/apply_build.py"}
    offenders = [path.relative_to(ROOT).as_posix() for path in sorted((ROOT / "graph_scale_dynamics").rglob("*.py")) + sorted((ROOT / "tools").glob("*.py"))
                 if 'which("zstd")' in (text := path.read_text(encoding="utf-8")) or '"--zstd"' in text or ".extractall(" in text]
    assert set(offenders) - allowed == {"tools/postgres_instance.py", "tools/selftest.py"}


def test_a_tar_is_only_ever_read():
    opens = {str(path.relative_to(ROOT)) for part in ("graph_scale_dynamics", "tools") for path in (ROOT / part).rglob("*.py") if "import tarfile" in path.read_text(encoding="utf-8")}
    assert opens == {"graph_scale_dynamics/infrastructure/archives.py", "tools/apply_build.py", "tools/postgres_instance.py"}, (
        "an older archive, an older build and the database's image are read as tars; what the program writes goes through infrastructure/archives.py")
    assert not [name for name in opens if re.search(r"tarfile\.open\([^)]*[\"']w", (ROOT / name).read_text(encoding="utf-8"))]
