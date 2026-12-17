from __future__ import annotations

import json

from graph_scale_dynamics.operations import start_costs as S


class _Rows:
    def __init__(self, rows):
        self._rows = rows

    def fetchall(self):
        return list(self._rows)


class _Conn:
    def __init__(self, seeds):
        self.seeds, self.asked = seeds, []

    def execute(self, sql, given=()):
        self.asked.append(sql)
        if "FROM campaigns" in sql or "FROM jobs" in sql:
            return _Rows([])
        return _Rows(self.seeds)


class _Repo:
    def __init__(self, conn):
        self.conn = conn


def seed(n: int, number: int, seconds: float, *, job: str = "", bcc: float | None = None) -> dict:
    chains = [{"start": "empty", "seconds": seconds, "skipped": False, "final": {"peak_edge_count": n}},
              {"start": "bcc", "seconds": 2 * seconds if bcc is None else bcc, "skipped": False,
               "final": {"peak_edge_count": 7 * n}}]
    return {"n": n, "seed": number, "campaign_id": "1", "job_id": f"j{n}{number}{job}", "chains_json": json.dumps(chains),
            "peak": 100 * n}


def test_the_trend_is_a_line_through_the_logarithms_from_1024_held_between_one_and_three():
    found = S.trend({256: 1.0, 1024: 4.0, 4096: 16.0, 16384: 64.0})
    assert found["sizes"] == [1024, 4096, 16384] and abs(found["fitted"] - 1.0) < 1e-9 and found["power"] == 1.0
    assert abs(S.along(found, 65536) - 256.0) < 1e-9, "anchored at the largest size it ran"
    steep = S.trend({1024: 1.0, 4096: 1000.0})
    assert steep["fitted"] > 3 and steep["power"] == 3.0
    assert S.trend({64: 1.0, 256: 2.0})["sizes"] == [64, 256], "below 1,024 its last two sizes"
    assert S.trend({1024: 3.0}) is None and S.along(None, 4096) is None


def test_each_start_carries_its_trend_and_each_size_its_projection():
    seeds = [seed(1024, 1, 10.0), seed(4096, 1, 40.0), seed(4096, 2, 44.0)]
    conn = _Conn(seeds)
    found = S.reading(_Repo(conn), "a" * 64, room_bytes=None, ladder=(1024, 4096, 16384))
    assert found["contract"] == "gsd-start-costs-3" and found["trend_said"] == S.TREND_SAID
    bcc = next(row for row in found["starts"] if row["start"] == "bcc")
    assert bcc["trend"]["sizes"] == [1024, 4096] and bcc["trend"]["anchor"] == 4096
    rows = {row["n"]: row for row in bcc["sizes"]}
    assert rows[16384]["ran"] is False and rows[16384]["trend_seconds"] is not None
    assert abs(rows[16384]["trend_seconds"] - S.along(bcc["trend"], 16384)) < 0.01
    assert "load" not in found and not any("resource_telemetry" in sql for sql in conn.asked), (
        "the rest of the machine's CPU is no part of a start's cost: the page drew it as a row nobody could read")


def test_a_seed_run_twice_at_a_size_is_one_seed_its_chain_s_seconds_summed():
    seeds = [seed(65536, 15, 50.0), seed(65536, 15, 190.0, job="-longer"), seed(65536, 16, 55.0),
             seed(65536, 17, 54.0), seed(65536, 17, 107.0, job="-longer")]
    found = S.reading(_Repo(_Conn(seeds)), "a" * 64, room_bytes=None, ladder=(65536,))
    empty = next(row for row in found["starts"] if row["start"] == "empty")["sizes"][0]
    assert (empty["seeds"], empty["runs"], empty["untimed"]) == (3, 5, 0), (
        "193's 23422932 at 65,536: six seeds in nine runs read as nine seeds, a refused run and its longer chain "
        "counted as two")
    assert empty["seconds"] == [55.0, 161.0, 240.0], "what each seed cost in all, the fastest, the median, the slowest"
    merged = S.one_a_seed([{"n": 64, "seed": 0, "runs": 1, "partial": False, "peak": 10,
                            "chains": {"empty": {"seconds": 1.0, "edges": 5}}},
                           {"n": 64, "seed": 0, "runs": 1, "partial": False, "peak": 30,
                            "chains": {"empty": {"seconds": 2.0, "edges": 9}, "bcc": {"seconds": 4.0, "edges": None}}},
                           {"n": 64, "seed": 0, "runs": 1, "partial": True, "peak": None,
                            "chains": {"empty": {"seconds": 8.0, "edges": 1}}}])
    assert [(one["partial"], one["runs"], one["peak"]) for one in merged] == [(False, 2, 30), (True, 1, None)], (
        "a seed of chosen starts is never merged with a whole seed of the same number")
    assert merged[0]["chains"] == {"empty": {"seconds": 3.0, "edges": 9}, "bcc": {"seconds": 4.0, "edges": None}}


def test_a_chain_with_no_time_recorded_is_counted_apart_and_left_out_of_the_times():
    seeds = [seed(4096, 0, 12.0, bcc=0.0), seed(4096, 1, 14.0, bcc=0.0), seed(4096, 2, 16.0, bcc=30.0),
             seed(16384, 0, 50.0, bcc=0.0)]
    found = S.reading(_Repo(_Conn(seeds)), "a" * 64, room_bytes=None, ladder=(4096, 16384, 65536))
    rows = {row["n"]: row for row in next(row for row in found["starts"] if row["start"] == "bcc")["sizes"]}
    assert (rows[4096]["seeds"], rows[4096]["untimed"], rows[4096]["seconds"]) == (3, 2, [30.0, 30.0, 30.0]), (
        "two chains carried at 0 s made the median 0 s: a start's time reads the chains that were timed")
    assert rows[16384]["ran"] and rows[16384]["seconds"] is None and rows[16384]["untimed"] == 1
    assert rows[65536]["priced_seconds"] == 30.0 * 16, "priced from the last size it was timed at"


class _Measured(_Conn):
    def __init__(self, seeds, said):
        super().__init__(seeds)
        self.said = said

    def execute(self, sql, given=()):
        if "FROM measurements" in sql:
            self.asked.append(sql)
            return _Rows([{"artifact": key, "said": json.dumps(self.said[key])} for key in given[1:] if key in self.said])
        return super().execute(sql, given)


def test_a_chain_s_time_is_its_whole_run_s_and_a_run_two_campaigns_hold_is_one():
    stopped = dict(seed(65536, 15, 0.0, bcc=130.0), artifact="run-15")
    copied = dict(seed(65536, 15, 0.0, bcc=130.0, job="-copy"), artifact="run-15")
    short = dict(seed(65536, 16, 20.0, bcc=40.0), artifact="run-16")
    longer = dict(seed(65536, 16, 20.0, bcc=40.0, job="-longer"), artifact="run-16-longer")
    said = {"run-15": {"empty_chain_seconds": 133.0, "given_chain_seconds": 140.0, "more_given_chain_seconds": {"bcc": 284.0}},
            "run-16": {"empty_chain_seconds": 20.0, "more_given_chain_seconds": {"bcc": 40.0}},
            "run-16-longer": {"empty_chain_seconds": 40.0, "more_given_chain_seconds": {"bcc": 80.0}}}
    S._TOTALS.clear()
    conn = _Measured([stopped, copied, short, longer], said)
    found = S.reading(_Repo(conn), "b" * 64, room_bytes=None, ladder=(65536,))
    cell = {row["start"]: row["sizes"][0] for row in found["starts"]}
    assert (cell["empty"]["seeds"], cell["empty"]["untimed"]) == (2, 0), (
        "193's 23b6e2e4 at 65,536: six starts of eight said no time, their chains ended before the seed was last stopped")
    assert cell["empty"]["seconds"] == [40.0, 133.0, 133.0], "a longer chain's time holds the run it went on from"
    assert cell["bcc"]["seconds"] == [80.0, 284.0, 284.0], "not the last stretch alone, and not the copy added to the run"
    asked = len(conn.asked)
    S.reading(_Repo(conn), "b" * 64, room_bytes=None, ladder=(65536,))
    assert not any("FROM measurements" in sql for sql in conn.asked[asked:]), "a run's time does not change: it is read once"
    S._TOTALS.clear()
