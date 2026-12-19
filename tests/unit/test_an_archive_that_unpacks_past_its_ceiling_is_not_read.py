from __future__ import annotations

import gzip
import io
import shutil
import subprocess
import tarfile

import pytest

from graph_scale_dynamics.operations import dex, dex3, imports

pytestmark = pytest.mark.skipif(shutil.which("zstd") is None, reason="reading a .tar.zst needs zstd")


def _archive(path, members: dict[str, int]) -> None:
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w") as archive:
        for name, size in members.items():
            info = tarfile.TarInfo(name)
            info.size = size
            archive.addfile(info, io.BytesIO(b" " * size))
    subprocess.run(["zstd", "-q", "-19", "-o", str(path)], input=raw.getvalue(), check=True)


def test_an_archive_that_unpacks_to_far_more_than_its_size_is_refused_before_it_is_read(tmp_path):
    bomb = tmp_path / "dex_195_2026-12-19T00-00-00Z.tar.zst"
    _archive(bomb, {"x/dex.json": dex.UNPACKED_FLOOR + 1})
    assert bomb.stat().st_size * dex.UNPACKED_TIMES < dex.UNPACKED_FLOOR, "a few kilobytes that unpack to past the floor"
    with pytest.raises(ValueError, match="unpacks to more than"):
        dex.files(bomb)
    said = imports.read_one(bomb)
    assert said["readable"] is False and "unpacks to more than" in said["why"], "the import page says why, and nothing is held"


def test_an_archive_of_its_usual_size_is_read_as_before(tmp_path):
    kept = tmp_path / "study_195_2026-12-19T00-00-00Z.tar.zst"
    _archive(kept, {"x/study.json": 1000})
    assert dex.files(kept, ("study.json",))["study.json"] == b" " * 1000
    assert dex.unpacked_at_most(10) == dex.UNPACKED_FLOOR and dex.unpacked_at_most(10**9) == 100 * 10**9


def test_a_table_that_inflates_past_its_ceiling_is_refused_and_one_of_two_members_reads_whole():
    small = gzip.compress(b"x" * 1000) + gzip.compress(b"y" * 10)
    assert dex3.inflated(small) == b"x" * 1000 + b"y" * 10 and dex3.inflated(b"") == b""
    bomb = gzip.compress(b"\0" * (dex3.INFLATED_FLOOR + 1), 9)
    assert len(bomb) * dex3.INFLATED_TIMES < dex3.INFLATED_FLOOR
    with pytest.raises(ValueError, match="inflates past"):
        dex3.inflated(bomb)
