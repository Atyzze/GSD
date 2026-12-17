from __future__ import annotations

import json

from graph_scale_dynamics.operations import start_costs as S


class _Rows:
    def __init__(self, rows):
        self._rows = rows

    def fetchall(self):
        return list(self._rows)


class _Conn:
    def __init__(self, seeds, samples):
        self.seeds, self.samples, self.asked = seeds, samples, []

    def execute(self, sql, given=()):
        self.asked.append(sql)
        if "FROM campaigns" in sql or "FROM jobs" in sql:
            return _Rows([])
        if "FROM resource_telemetry" in sql:
            low, high = given
            return _Rows([row for row in self.samples if low <= row["sampled_utc"] <= high])
        return _Rows(self.seeds)


class _Repo:
    def __init__(self, conn):
        self.conn = conn


def seed(n: int, number: int, seconds: float, began: str, ended: str) -> dict:
    chains = [{"start": "empty", "seconds": seconds, "skipped": False, "final": {"peak_edge_count": n}},
              {"start": "bcc", "seconds": 2 * seconds, "skipped": False, "final": {"peak_edge_count": 7 * n}}]
    return {"n": n, "seed": number, "campaign_id": "1", "job_id": f"j{n}{number}", "chains_json": json.dumps(chains),
            "peak": 100 * n, "began": began, "ended": ended}


def test_the_trend_is_a_line_through_the_logarithms_from_1024_held_between_one_and_three():
    found = S.trend({256: 1.0, 1024: 4.0, 4096: 16.0, 16384: 64.0})
    assert found["sizes"] == [1024, 4096, 16384] and abs(found["fitted"] - 1.0) < 1e-9 and found["power"] == 1.0
    assert abs(S.along(found, 65536) - 256.0) < 1e-9, "anchored at the largest size it ran"
    steep = S.trend({1024: 1.0, 4096: 1000.0})
    assert steep["fitted"] > 3 and steep["power"] == 3.0
    assert S.trend({64: 1.0, 256: 2.0})["sizes"] == [64, 256], "below 1,024 its last two sizes"
    assert S.trend({1024: 3.0}) is None and S.along(None, 4096) is None


def test_each_start_carries_its_trend_and_each_size_its_projection_and_the_host_s_load_beside():
    seeds = [seed(1024, 1, 10.0, "2026-12-13T01:00:00Z", "2026-12-13T01:00:30Z"),
             seed(4096, 1, 40.0, "2026-12-13T02:00:00Z", "2026-12-13T02:01:00Z"),
             seed(4096, 2, 44.0, "2026-12-13T03:00:00Z", "2026-12-13T03:01:00Z")]
    samples = [{"sampled_utc": "2026-12-13T01:00:10Z", "external_cpu_percent_estimate": 10.0},
               {"sampled_utc": "2026-12-13T02:00:30Z", "external_cpu_percent_estimate": 30.0},
               {"sampled_utc": "2026-12-13T03:00:30Z", "external_cpu_percent_estimate": 50.0},
               {"sampled_utc": "2026-12-13T04:00:00Z", "external_cpu_percent_estimate": 99.0}]
    found = S.reading(_Repo(_Conn(seeds, samples)), "a" * 64, room_bytes=None, ladder=(1024, 4096, 16384))
    assert found["contract"] == "gsd-start-costs-2" and found["trend_said"] == S.TREND_SAID
    bcc = next(row for row in found["starts"] if row["start"] == "bcc")
    assert bcc["trend"]["sizes"] == [1024, 4096] and bcc["trend"]["anchor"] == 4096
    rows = {row["n"]: row for row in bcc["sizes"]}
    assert rows[16384]["ran"] is False and rows[16384]["trend_seconds"] is not None
    assert abs(rows[16384]["trend_seconds"] - S.along(bcc["trend"], 16384)) < 0.01
    assert found["load"] == {"1024": {"rest_of_machine": 10.0, "seeds": 1},
                             "4096": {"rest_of_machine": 50.0, "seeds": 2}}, "the upper median of each seed's own mean, as every time here"


def test_a_folder_with_no_telemetry_or_no_windows_says_no_load():
    seeds = [dict(seed(1024, 1, 10.0, None, None), began=None, ended=None)]
    assert S.load_of(_Repo(_Conn(seeds, [])), [{"n": 1024, "began": None, "ended": None, "partial": False}]) == {}
    assert S.load_of(object(), [{"n": 1024, "began": "a", "ended": "b", "partial": False}]) == {}
