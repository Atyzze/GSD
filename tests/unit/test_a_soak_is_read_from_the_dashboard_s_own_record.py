from __future__ import annotations

import gzip
import json
from datetime import datetime, timedelta, timezone

from graph_scale_dynamics.services import dashboard_record as R
from tools import dashboard_soak_reading as S

START = datetime(2026, 12, 11, 9, 0, tzinfo=timezone.utc)


def _row(process: str, minute: int, *, cores: float, rss: float, p99: float = 20.0, errors: int = 0,
         refused: int = 0) -> dict:
    at = (START + timedelta(minutes=minute)).strftime("%Y-%m-%dT%H:%M:%SZ")
    routes = {route: {"n": 60, "4xx": 0, "5xx": errors if route == "/api/overview/study" else 0, "p50_ms": 4.0,
                      "p99_ms": p99, "max_ms": p99 * 2} for route in S.HEADER_ROUTES}
    routes[S.PRESS] = {"n": 1, "4xx": 0, "5xx": 0, "p50_ms": 30.0, "p99_ms": 30.0, "max_ms": 30.0}
    return {"contract": R.CONTRACT, "process": process, "at_utc": at, "seconds": 60.0, "cpu_cores": cores,
            "rss_mb": rss, "threads": 40, "routes": routes, "door": {"limit": 16, "busy": 2, "refused": refused},
            **({"event_streams": 30} if process == "api" else {})}


def _bundle(tmp_path, rows, runs=()):
    (tmp_path / "study.json").write_text("{}")
    (tmp_path / R.FILE).write_text("".join(json.dumps(row) + "\n" for row in rows))
    (tmp_path / "tables").mkdir()
    with gzip.open(tmp_path / "tables" / "runs.ndjson.gz", "wt") as handle:
        handle.writelines(json.dumps(run) + "\n" for run in runs)
    return tmp_path


def _soak(minutes: int, **changes) -> list[dict]:
    rows = []
    for minute in range(minutes):
        rows.append(_row("api", minute, cores=0.2, rss=200.0 + (changes.get("api_growth", 0.0) * minute / minutes)))
        rows.append(_row("web", minute, cores=0.1, rss=80.0))
    return rows


def test_a_quiet_room_of_four_and_a_half_hours_holds_the_target(tmp_path):
    before = [_row("api", -400 + m, cores=3.0, rss=900.0, p99=900.0, errors=5) for m in range(30)]
    runs = [{"finished_utc": (START + timedelta(minutes=m)).strftime("%Y-%m-%dT%H:%M:%SZ"), "user_cpu_seconds": 600}
            for m in range(0, 270, 2)]
    found = S.read(_bundle(tmp_path, before + _soak(270), runs))
    assert found["verdict"] == "holds the target" and found["misses"] == [], found["misses"]
    assert found["stretch"]["hours"] >= 4.5 and found["cores"]["peak"] == 0.3, "the restart's earlier stretch is set aside"
    assert found["memory"]["api"]["growth"] == 0.0 and found["most_event_streams"] == 30
    assert found["fleet"]["runs_finished"] == 135 and found["fleet"]["runs_an_hour"] > 29


def test_a_short_stretch_holds_only_so_far_and_memory_is_not_judged(tmp_path):
    found = S.read(_bundle(tmp_path, _soak(90, api_growth=40.0)))
    assert found["verdict"].startswith("holds so far, 1.5 hours") and found["misses"] == []


def test_each_part_of_the_target_is_said_when_missed(tmp_path):
    rows = _soak(250, api_growth=30.0)
    rows.append(_row("web", 100, cores=0.95, rss=80.0, p99=450.0, errors=2, refused=3))
    rows[-1]["routes"][S.PRESS]["max_ms"] = 2600.0
    found = S.read(_bundle(tmp_path, rows))
    said = " | ".join(found["misses"])
    assert found["verdict"] == "misses the target"
    assert "1 of 250 minutes above 1.0 core" in said
    assert "/api/overview/study: 1 of 251 minutes" in said and "server errors" in said and "the press took 2600.0 ms" in said
    assert "api's memory grew 14.9%" in said and found["refused_at_the_door"]["web"] == 3


def test_a_bundle_made_before_the_record_says_so(tmp_path):
    (tmp_path / "study.json").write_text("{}")
    assert S.read(tmp_path)["verdict"] == "no record"
