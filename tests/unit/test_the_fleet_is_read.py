from __future__ import annotations

import gzip
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("fleet_reading", ROOT / "tools" / "fleet_reading.py")
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def _runs(cost: dict, queued: dict, begun: str) -> list[dict]:
    rows = []
    for n, (count, seconds) in cost.items():
        rows += [{"job_id": f"{n}-{i}", "campaign_id": "1", "n": n, "status": "done", "created_utc": begun, "started_utc": begun,
                  "wall_seconds": seconds / count} for i in range(count)]
    for n, count in queued.items():
        rows += [{"job_id": f"q{n}-{i}", "campaign_id": "1", "n": int(n), "status": "queued", "created_utc": begun,
                  "started_utc": None, "wall_seconds": None} for i in range(count)]
    return rows


def _bundle(tmp: Path, built: str, laws: int, cost: dict, queued: dict, *, runs: list | None = None, log: str | None = None) -> Path:
    root = tmp / f"study_x_{built.replace(':', '-')}"
    (root / "tables").mkdir(parents=True)
    (root / "evidence").mkdir()
    (root / "study.json").write_text(json.dumps({"built_utc": built, "build_number": 607,
                                                 "campaigns": [{"campaign_id": "1", "laws": laws}]}))
    rows = runs if runs is not None else _runs(cost, queued, "2026-10-09T00:00:00Z")
    (root / "tables" / "runs.ndjson.gz").write_bytes(gzip.compress("\n".join(map(json.dumps, rows)).encode()))
    if log is not None:
        (root / "evidence" / "supervisor_tail.log").write_text(log)
    return root


def test_between_two_bundles_each_size_and_half_is_read_per_hour(tmp_path):
    first = F.read(_bundle(tmp_path, "2026-10-09T00:00:00Z", 100, {4096: (10, 3600.0), 16384: (2, 1800.0)},
                           {"16384": 50}))
    second = F.read(_bundle(tmp_path, "2026-10-09T02:00:00Z", 160, {4096: (20, 7200.0), 16384: (8, 9000.0)},
                            {"16384": 40}))
    found = F.between(first, second)
    assert found["hours"] == 2.0 and found["attempts"] == {"4096": 10, "16384": 6}
    assert found["attempts_per_hour"] == {"4096": 5.0, "16384": 3.0} and found["workers"] == {"4096": 0.5, "16384": 1.0}
    assert found["halves"]["extension_share_of_wall"] == round(7200 / 10800, 3), "two of three workers' time"
    assert (found["laws"], found["laws_per_hour"], found["queued_seeds"]) == (60, 30.0, {"16384": [50, 40]})


LOG = """2026-10-09T00:00:01.100Z [supervisor] coordinator backend: postgresql
2026-10-09T00:00:01.200Z [supervisor] build 609 (f47bb792): installation-stable runtime source id
2026-10-09T00:30:00.000Z [supervisor]
2026-10-09T00:30:00.004Z [supervisor] interrupt: stopping fleet and killing in-flight engine children (durable state is preserved)
2026-10-09T01:00:00.000Z [supervisor] coordinator backend: postgresql
2026-10-09T01:00:00.050Z [supervisor] build 611 (dcf15adb): installation-stable runtime source id
2026-10-09T01:00:02.000Z [supervisor] repair: 2 law(s) stay stopped `failed` for failures of their own (memory_hard_cap 1, timeout 1): 0094d0d405 (campaign 8, N=65536), 1d19794fe2 (campaign 5, N=65536)
2026-10-09T01:20:00.000Z [web] [web] bundle prepared
2026-10-09T01:30:00.000Z [supervisor] coordinator backend: postgresql
2026-10-09T01:30:00.010Z [supervisor] build 611 (dcf15adb): installation-stable runtime source id
"""


def test_the_supervisor_s_log_says_when_the_fleet_stood_and_what_it_left_stopped(tmp_path):
    first = F.read(_bundle(tmp_path / "a", "2026-10-09T00:00:00Z", 100, {4096: (10, 3600.0)}, {}))
    second = F.read(_bundle(tmp_path / "b", "2026-10-09T02:00:00Z", 160, {4096: (20, 7200.0)}, {}, log=LOG))
    log = second["supervisor"]
    assert [(s["utc"], s["build"]) for s in log["starts"]] == [
        ("2026-10-09T00:00:01Z", 609), ("2026-10-09T01:00:00Z", 611), ("2026-10-09T01:30:00Z", 611)]
    assert [(s["stopped_utc"], s["resumed_utc"]) for s in log["stops"]] == [
        ("2026-10-09T00:30:00Z", "2026-10-09T01:00:00Z"), ("2026-10-09T01:20:00Z", "2026-10-09T01:30:00Z")]
    assert log["stops"][1]["how"].startswith("no stop line"), "the host went down: from the line before"
    left = log["stopped_failed"]
    assert (left["laws"], left["classes"]) == (2, "memory_hard_cap 1, timeout 1")
    assert [(x["law"], x["campaign"], x["n"]) for x in left["named"]] == [("0094d0d405", "8", 65536),
                                                                          ("1d19794fe2", "5", 65536)]
    found = F.between(first, second)
    assert found["stood"]["hours"] == round(40 / 60, 2) and found["stood"]["whole"] is False, "the log starts later"
    assert found["running_hours"] == round(2 - 40 / 60, 2)
    assert found["laws_per_hour"] == 30.0 and found["laws_per_running_hour"] == round(60 / (2 - 40 / 60), 1)
    page = F.render(dict(second, against=found))
    assert "The fleet stood 0.67 of these hours" in page and "`0094d0d405` (campaign 8, 65,536)" in page
    assert "supervisor" not in first and "stood" not in F.between(first, first), "no log, no reading of one"


def test_the_runs_begun_are_counted_hour_by_hour_and_a_queued_run_by_its_size(tmp_path):
    runs = [{"job_id": f"j{i}", "campaign_id": "1", "n": 16384, "status": "done", "started_utc": f"2026-10-09T0{hour}:10:00Z",
             "created_utc": "2026-10-09T00:00:00Z", "wall_seconds": 60.0} for i, hour in enumerate((0, 0, 1, 1, 1))]
    again = dict(runs[0], started_utc="2026-10-09T01:40:00Z", status="queued")
    reading = F.read(_bundle(tmp_path, "2026-10-09T02:00:00Z", 1, {}, {}, runs=[*runs, again]))
    assert [(hour["hour"], hour["rungs"]) for hour in reading["ladder"]] == [
        ("2026-10-09T00:00Z", {"16384": 2}), ("2026-10-09T01:00Z", {"16384": 4})]
    assert reading["queued_seeds"] == {"16384": 1} and reading["halves"]["extension_share_of_wall"] == 1.0
    assert "| 2026-10-09T01:00Z | 4 |" in F.render(reading)


def test_a_bundle_without_the_table_of_runs_is_refused_and_two_of_different_campaigns_are_not_compared(tmp_path):
    root = _bundle(tmp_path, "2026-10-09T02:00:00Z", 1, {}, {}, runs=[])
    with pytest.raises(ValueError, match="no table of its runs"):
        F.read(root)
    with pytest.raises(ValueError, match="different campaigns"):
        F.between({"campaigns": ["1", "2"], "built_utc": "2026-10-20T10:00:00Z"}, {"campaigns": ["1"], "built_utc": "2026-10-20T11:00:00Z"})
