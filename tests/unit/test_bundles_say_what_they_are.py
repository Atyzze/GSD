from __future__ import annotations

import json
import shutil

import pytest

from graph_scale_dynamics.reporting import study_bundle as B
from tests.unit.test_one_bundle_for_the_whole_study import Repo, _members, _recorded, _report_root

needs_zstd = pytest.mark.skipif(shutil.which("zstd") is None, reason="the bundle codec is zstd")


def _study(entry, base) -> dict:
    stem = entry["filename"][:-len(".tar.zst")]
    return json.loads(_members(B.bundles_dir(base) / entry["filename"])[f"{stem}/study.json"])


@needs_zstd
def test_a_cycle_that_did_not_finish_in_the_request_is_missing_not_an_older_one_bundled(tmp_path):
    base = _recorded(tmp_path / "F" / "var" / "reports")
    for cid in ("1", "2"):
        _report_root(base, cid)
    entry = B.build(base, Repo(), ["1", "2"], finished=["1"])
    assert [c["campaign_id"] for c in entry["campaigns"]] == ["1"]
    assert {m["campaign_id"]: m["why"] for m in entry["missing"]}["2"] == "its report cycle did not finish in this request"


@needs_zstd
def test_an_incoherent_part_is_named_and_the_rest_are_bundled(tmp_path):
    base = _recorded(tmp_path / "F" / "var" / "reports")
    _report_root(base, "1")
    root = _report_root(base, "2")
    body = json.loads((root / "reports" / "05.json").read_text())
    (root / "reports" / "05.json").write_text(json.dumps(dict(body, report_cycle_id="another cycle")))
    entry = B.build(base, Repo(), ["1", "2"])
    assert [c["campaign_id"] for c in entry["campaigns"]] == ["1"]
    why = {m["campaign_id"]: m["why"] for m in entry["missing"]}["2"]
    assert why.startswith("its reports are not one cycle"), why


def test_the_ledgers_are_written_only_once_the_archive_is(tmp_path, monkeypatch):
    base = _recorded(tmp_path / "F" / "var" / "reports")
    _report_root(base, "1")

    def fails(_target, members):
        for _ in members:
            raise OSError("the disk filled")

    monkeypatch.setattr(B, "_write_tar_zstd", fails)
    with pytest.raises(OSError):
        B.build(base, Repo(), ["1"])
    var = base.parent
    assert not (var / "salt" / "ledger.json").exists(), "no ledger from a bundle that was never made"


@needs_zstd
def test_every_campaign_of_the_folder_not_asked_for_is_named_with_its_status(tmp_path):
    base = _recorded(tmp_path / "F" / "var" / "reports")
    _report_root(base, "1")
    repo = Repo()
    closed = dict(repo.campaign("2"), status="closed")
    repo.campaign = lambda cid, _was=repo.campaign: closed if str(cid) == "2" else _was(cid)
    entry = B.build(base, repo, ["1"])
    absent = {m["campaign_id"]: m for m in entry["missing"]}
    assert absent["2"]["status"] == "closed" and absent["2"]["why"].startswith("not in this request: campaign 2 is closed")
    assert set(absent) == {cid for cid in repo.specs if cid != "1"}, "every one, never left out without a word"


@needs_zstd
def test_the_rows_read_after_the_fleet_resumed_say_so(tmp_path):
    base = _recorded(tmp_path / "F" / "var" / "reports")
    _report_root(base, "1")
    entry = B.build(base, Repo(), ["1"], finished=["1"], resumed_utc="2026-10-29T01:00:00Z")
    study = _study(entry, base)
    read = study["read_utc"]
    assert read["fleet_resumed_utc"] == "2026-10-29T01:00:00Z" and {"counts", "tables", "anchors"} <= set(read)
    front = (B.bundles_dir(base) / entry["front"]).read_text()
    assert "after the fleet was resumed at 2026-10-29T01:00:00Z" in front and "may run ahead of the reports" in front


