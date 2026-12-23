from __future__ import annotations

import gzip

import pytest

from graph_scale_dynamics.infrastructure import archives
from graph_scale_dynamics.operations import dex, dex3, imports


def _archive(path, members: dict[str, int]) -> None:
    archives.write(path, ((name, b" " * size) for name, size in members.items()))


def test_an_archive_that_unpacks_to_far_more_than_its_size_is_refused_before_it_is_read(tmp_path):
    bomb = tmp_path / "dex_195_2026-12-19T00-00-00Z.zip"
    _archive(bomb, {"x/dex.json": dex.UNPACKED_FLOOR + 1})
    assert bomb.stat().st_size * dex.UNPACKED_TIMES < dex.UNPACKED_FLOOR, "a few kilobytes that unpack to past the floor"
    with pytest.raises(ValueError, match="unpacks to more than"):
        dex.files(bomb)
    said = imports.read_one(bomb)
    assert said["readable"] is False and "unpacks to more than" in said["why"], "the import page says why, and nothing is held"


def test_an_archive_of_its_usual_size_is_read_as_before(tmp_path):
    kept = tmp_path / "study_195_2026-12-19T00-00-00Z.zip"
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
