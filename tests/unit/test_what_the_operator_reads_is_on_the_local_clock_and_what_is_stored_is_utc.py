from __future__ import annotations

import datetime as dt
import io
import os
import time
from pathlib import Path

import pytest

from graph_scale_dynamics.domain import clock

WINTER = dt.datetime(2026, 12, 19, 18, 32, 40, 697000, tzinfo=dt.timezone.utc)
SUMMER = dt.datetime(2026, 7, 1, 10, 0, 0, tzinfo=dt.timezone.utc)
BACK_FIRST = dt.datetime(2026, 10, 25, 0, 30, 0, tzinfo=dt.timezone.utc)
BACK_SECOND = dt.datetime(2026, 10, 25, 1, 30, 0, tzinfo=dt.timezone.utc)


@pytest.fixture
def amsterdam():
    held = os.environ.get("TZ")
    os.environ["TZ"] = "Europe/Amsterdam"
    time.tzset()
    yield
    if held is None:
        os.environ.pop("TZ", None)
    else:
        os.environ["TZ"] = held
    time.tzset()


def test_a_log_line_and_a_file_name_carry_the_local_clock_with_its_offset(amsterdam):
    assert clock.line_stamp(WINTER) == "2026-12-19T19:32:40.697+01:00"
    assert clock.name_stamp(WINTER) == "2026-12-19T19-32-40+0100"
    assert clock.name_stamp(SUMMER) == "2026-07-01T12-00-00+0200", "summer time shows as summer time"
    assert clock.utc_text(WINTER) == "2026-12-19T18:32:40Z", "what is stored stays UTC"


def test_the_hour_the_clocks_go_back_gives_two_names_and_both_read_back_to_their_own_moment(amsterdam):
    first, second = clock.name_stamp(BACK_FIRST), clock.name_stamp(BACK_SECOND)
    assert (first, second) == ("2026-10-25T02-30-00+0200", "2026-10-25T02-30-00+0100")
    assert clock.utc_of_name(f"dex_195_{first}") == BACK_FIRST and clock.utc_of_name(f"dex_195_{second}") == BACK_SECOND


def test_a_name_of_before_and_a_name_of_now_both_read_back_to_utc(amsterdam):
    assert clock.utc_of_name("dex_194_2026-12-18T23-20-51Z") == dt.datetime(2026, 12, 18, 23, 20, 51, tzinfo=dt.timezone.utc)
    assert clock.utc_of_name("study_195_2026-12-19T19-32-40+0100") == dt.datetime(2026, 12, 19, 18, 32, 40, tzinfo=dt.timezone.utc)
    assert clock.utc_of_name("study_195_2026-12-19T13-32-40-0500") == dt.datetime(2026, 12, 19, 18, 32, 40, tzinfo=dt.timezone.utc)
    assert clock.utc_of_name("dex_183.tar") is None and clock.utc_of_name(None) is None


def test_a_log_line_of_before_and_of_now_read_back_to_the_same_utc():
    assert clock.utc_of_line("2026-12-19T18:32:40.697Z [supervisor] x") == "2026-12-19T18:32:40Z"
    assert clock.utc_of_line("2026-12-19T19:32:40.697+01:00 [supervisor] x") == "2026-12-19T18:32:40Z"
    assert clock.utc_of_line("no stamp here") is None


def test_a_moment_without_its_zone_is_refused():
    with pytest.raises(ValueError, match="without its zone"):
        clock.line_stamp(dt.datetime(2026, 12, 19, 18, 0, 0))


def test_the_console_stamps_each_line_on_the_local_clock(amsterdam, monkeypatch):
    from graph_scale_dynamics.observability import console
    monkeypatch.setattr(clock, "now", lambda: WINTER)
    out = io.StringIO()
    console.TimestampedStream(out, "supervisor").write("study 195 started\n")
    assert out.getvalue() == "2026-12-19T19:32:40.697+01:00 [supervisor] study 195 started\n"


def test_a_dex_and_a_bundle_are_named_on_the_local_clock_and_the_dex_still_reads_old_names(amsterdam, monkeypatch, tmp_path):
    from graph_scale_dynamics.operations import dex as D
    assert D.stamp_of(Path("dex_183_2026-12-01T13-45-36Z.tar.zst")) == (2026, 12, 1, 13, 45, 36)
    assert D.stamp_of(Path("dex_195_2026-12-19T19-32-40+0100.tar.zst")) == (2026, 12, 19, 18, 32, 40), "kept and pruned by UTC"
    monkeypatch.setattr(clock, "now", lambda: WINTER)
    names = []
    monkeypatch.setattr(D, "archived", lambda target, members: names.append(Path(target).name) or Path(target))
    monkeypatch.setattr(D, "members_of_contract", lambda *args, **kwargs: [])
    D.write({}, tmp_path, "195", contract="gsd-dex-2")
    assert names == ["dex_195_2026-12-19T19-32-40+0100.tar.zst"]


def test_the_dexes_of_one_hour_are_kept_by_their_utc_hour_across_both_name_forms(tmp_path):
    from graph_scale_dynamics.operations import dex as D
    for name in ("dex_195_2026-12-19T18-10-00Z", "dex_195_2026-12-19T19-50-00+0100", "dex_195_2026-12-19T20-05-00+0100"):
        (tmp_path / f"{name}.tar.zst").write_bytes(b"x")
    gone = D.prune(tmp_path, "195")
    assert [path.name for path in gone] == ["dex_195_2026-12-19T18-10-00Z.tar.zst"], (
        "18:10Z and 19:50+01:00 are one hour, 18 UTC: the older is let go, whatever its name's form")


def test_the_fleet_reader_reads_both_kinds_of_log_line():
    from tools import fleet_reading as F
    lines = ("2026-12-19T18:00:00.000Z [supervisor] research runtime up: home campaign 1\n"
             "2026-12-19T19:30:00.000+01:00 [supervisor] research runtime up: home campaign 1\n")
    found = F.stamped_lines(lines)
    assert [utc for utc, _line in found] == ["2026-12-19T18:00:00Z", "2026-12-19T18:30:00Z"]


def test_a_campaign_s_report_folder_is_named_on_the_local_clock():
    import datetime as dt

    from graph_scale_dynamics.domain import clock
    from graph_scale_dynamics.research.report_bundle import bundle_stem
    moment = dt.datetime(2026, 12, 19, 23, 11, 49, tzinfo=dt.timezone.utc)
    name = bundle_stem({"campaign_id": "4", "generation_finished_utc": "2026-12-19T23:11:49Z"}, "aa72111f0000")
    assert name == f"campaign_4_reports_{clock.name_stamp(moment)}_aa72111f"
    assert clock.utc_of_name(name.rsplit("_", 1)[0]) == moment
    assert bundle_stem({"campaign_id": "4"}, "aa72111f") == "campaign_4_reports_unknown-time_aa72111f"
