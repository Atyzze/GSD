from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.operations import start_costs as S
from graph_scale_dynamics.research import run_forecast

GIB = 1024 ** 3
BASE, AN_EDGE = 150 * 1024 ** 2, 400
STARTS = {"empty": (0.10, 1.0), "given": (0.20, 4.0), "square": (0.05, 2.0), "fcc": (1.60, 6.0)}
LADDER = (65536, 262144, 1048576, 4194304)
LAW = "a" * 64


class _Rows:
    def __init__(self, rows):
        self._rows = rows

    def fetchall(self):
        return list(self._rows)

    def fetchone(self):
        return next(iter(self._rows), None)


class _Repo:
    def __init__(self, runs, said=None, going=()):
        self.conn, self.runs, self.said, self.asked, self.going = self, runs, said or {}, [], list(going)

    def execute(self, sql, given=()):
        self.asked.append(sql)
        if "FROM control" in sql:
            return _Rows([])
        if "j.status='leased'" in sql:
            return _Rows(self.going)
        if "FROM measurements" in sql:
            return _Rows([{"artifact": key, "said": json.dumps({"empty_chain_seconds": self.said[key]})}
                          for key in given[1:] if key in self.said])
        assert "FROM seed_chains" in sql and given
        return _Rows(self.runs)


def run(n: int, seed: int, start: str = "empty", seconds: float = 1.0, *, edges: float | None = None,
        peak: int | None = 100, artifact: str | None = None) -> dict:
    held = n if edges is None else edges
    return {"n": n, "seed": seed, "start": start, "peak": peak, "artifact": artifact, "chains_json": json.dumps(
        [{"start": start, "seconds": seconds, "skipped": False, "final": {"peak_edge_count": int(held)}}])}


def _folder(starts=STARTS, sizes=(64, 256, 1024, 4096, 16384)):
    return [run(n, seed, start, round(per * n / 1024 * (1.0 + 0.1 * seed), 3), edges=edges * n,
                peak=int(BASE + AN_EDGE * edges * n * (1.0 + 0.02 * seed)))
            for n in sizes for seed in range(3) for start, (per, edges) in starts.items()]


def read(runs, *, room=68 * GIB, ladder=LADDER, said=None) -> dict:
    return S.reading(_Repo(runs, said), LAW, room_bytes=room, ladder=ladder)


def cells(found: dict, start: str) -> dict[int, dict]:
    return {size["n"]: size for size in next(row for row in found["starts"] if row["start"] == start)["sizes"]}


def test_a_seed_that_still_runs_counts_with_the_time_it_has_run_so_far():
    from datetime import datetime, timedelta, timezone
    since = (datetime.now(timezone.utc) - timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
    going = [{"job_id": "g", "candidate_id": LAW, "n": 64, "start": "given", "seed": 2, "before": 2145.0, "since": since}]
    runs = [run(64, 0, "given", 22.0), run(64, 1, "given", 48.0), run(64, 2, "given", 24.0)]
    at = cells(S.reading(_Repo(runs, going=going), LAW, room_bytes=None, ladder=()), "given")[64]
    assert at["seeds"] == 3 and at["going"][0]["seed"] == 2 and at["going"][0]["seconds"] == pytest.approx(12945.0, abs=5.0)
    assert at["seconds"] == [22.0, pytest.approx((22.0 + 48.0 + 12945.0) / 3, abs=3.0), pytest.approx(12945.0, abs=5.0)], (
        "2026-12-23 20:33: the page said 48 s, the median, beside a third seed 3 h 35 min into its run")
    assert cells(S.reading(_Repo(runs), LAW, room_bytes=None, ladder=()), "given")[64]["seconds"] == [22.0, 31.33, 48.0]


def test_each_start_reads_its_own_time_and_growth():
    by = {row["start"]: row for row in read(_folder())["starts"]}
    assert list(by) == ["empty", "given", "square", "fcc"], "in the page's order of starts"
    at = next(size for size in by["fcc"]["sizes"] if size["n"] == 16384)
    assert at["ran"] and at["seeds"] == 3 and at["seconds"] == [25.6, 28.16, 30.72], "fastest, mean, slowest"
    ahead = next(size for size in by["fcc"]["sizes"] if size["n"] == 65536)
    grown = run_forecast.table()["65536"][run_forecast.density(6.0 * 16384, 16384)]
    assert not ahead["ran"] and at["told"] is None and ahead["told"]["seconds"] == pytest.approx(28.16 * 4 * grown, rel=1e-3), (
        "its time at the size below, four times the nodes, and a move dearer as study 195 found for graphs of its density")
    assert ahead["told"]["basis"] == run_forecast.STUDY and by["fcc"]["sizes"][-1]["told"]["basis"] == run_forecast.BEYOND
    assert by["square"]["sizes"][-1]["told"]["seconds"] < by["fcc"]["sizes"][-1]["told"]["seconds"] / 20, (
        "a start's cost is its own: the fcc run is 32 times the square one's here")


def test_a_start_s_memory_is_what_its_seeds_held_and_priced_from_its_own_edges_above():
    found = read(_folder())
    fit = found["fit"]
    assert fit["seeds"] == 36 and fit["from_n"] == 1024, "one line over the seeds of every start from N=1,024"
    assert fit["bytes_an_edge"] == pytest.approx(AN_EDGE * 1.02, rel=0.05) and 1.0 <= fit["worst_ratio"] < 1.05
    square = cells(found, "square")
    assert square[16384]["held_bytes"] == int(BASE + AN_EDGE * 2.0 * 16384 * 1.02), "the median seed, where it ran"
    assert square[16384]["needs_bytes"] == int(BASE + AN_EDGE * 2.0 * 16384 * 1.04), "the most a seed held, where it ran"
    assert square[1048576]["edges"] == 2 * 1048576 and square[1048576]["held_bytes"] is None
    assert square[1048576]["needs_bytes"] == S.asks(fit, 2.0 * 1048576), "its own edges, and no other start's"
    assert {row["start"]: row["reach"] for row in found["starts"]}["fcc"] == 4194304
    reach = {row["start"]: row["reach"] for row in read(_folder(), room=2 * GIB)["starts"]}
    assert reach["square"] == 1048576 and reach["fcc"] == 262144, "with less room each start reaches as far as its graph allows"


def test_a_law_with_too_little_to_fit_says_so_and_a_law_never_run_reads_nothing():
    few = read([run(n, 0, peak=None) for n in (64, 256)], ladder=(1024,))
    assert few["fit"] is None and all(size["needs_bytes"] is None for size in cells(few, "empty").values())
    assert few["starts"][0]["reach"] is None
    assert read([]) == {"contract": S.CONTRACT, "said": S.SAID, "starts": [], "rungs": [], "fit": None}
    flat = read(_folder({"empty": (0.1, 0.0), "fcc": (1.6, 0.0)}, (1024, 4096)))
    assert flat["fit"] is None and cells(flat, "fcc")[4096]["held_bytes"] == BASE, "no price an edge where no graph held one"
    bare = read(_folder(dict(STARTS, empty=(0.10, 0.0)), (1024, 4096)))
    assert 0 < cells(bare, "empty")[65536]["needs_bytes"] < cells(bare, "fcc")[65536]["needs_bytes"], (
        "a graph with no edge still holds its sites")


def test_a_size_counts_the_seeds_of_every_start_added_up():
    every = ("empty", "given", "square", "bcc")
    runs = [run(64, seed, start) for seed in range(3) for start in every] + [
        run(64, 3, "empty"), run(64, 4, "empty"), run(64, 3, "square"), *(run(256, 0, start) for start in every)]
    found = read(runs, ladder=(64, 256, 1024))
    assert found["rungs"] == [{"n": 64, "seeds": 15, "by_start": {"empty": 5, "given": 3, "square": 4, "bcc": 3}},
                              {"n": 256, "seeds": 4, "by_start": {"empty": 1, "given": 1, "square": 1, "bcc": 1}}]
    for rung in found["rungs"]:
        assert rung["seeds"] == sum(cells(found, start)[rung["n"]]["seeds"] for start in every), "the row's cells added up"


def test_a_seed_run_twice_at_a_size_is_one_seed_its_seconds_summed():
    runs = [run(65536, 15, seconds=50.0), run(65536, 15, seconds=190.0), run(65536, 16, seconds=55.0),
            run(65536, 17, seconds=54.0), run(65536, 17, seconds=107.0)]
    empty = cells(read(runs), "empty")[65536]
    assert (empty["seeds"], empty["runs"], empty["untimed"]) == (3, 5, 0), (
        "193's 23422932 at 65,536: a refused run and its longer chain were counted as two seeds")
    assert empty["seconds"] == [55.0, 161.0, 240.0], "what each seed cost in all, the fastest, the median, the slowest"


def test_a_run_with_no_time_recorded_is_counted_apart_and_left_out_of_the_times():
    runs = [run(4096, 0, seconds=0.0), run(4096, 1, seconds=0.0), run(4096, 2, seconds=30.0), run(16384, 0, seconds=0.0)]
    rows = cells(read(runs), "empty")
    assert (rows[4096]["seeds"], rows[4096]["untimed"], rows[4096]["seconds"]) == (3, 2, [30.0, 30.0, 30.0]), (
        "two runs carried at 0 s made the median 0 s: a start's time reads the runs that were timed")
    assert rows[16384]["ran"] and rows[16384]["seconds"] is None and rows[16384]["untimed"] == 1
    assert rows[65536]["told"]["from_n"] == 4096 and rows[65536]["told"]["seconds"] > 30.0 * 16, "told from the last size it was timed at"


def test_a_seed_s_time_is_its_whole_run_s_and_a_run_two_campaigns_hold_is_one():
    runs = [run(65536, 15, seconds=0.0, artifact="run-15"), run(65536, 15, seconds=0.0, artifact="run-15"),
            run(65536, 16, seconds=20.0, artifact="run-16"), run(65536, 16, seconds=20.0, artifact="run-16-longer")]
    said = {"run-15": 133.0, "run-16": 20.0, "run-16-longer": 40.0}
    S._TOTALS.clear()
    cell = cells(read(runs, said=said), "empty")[65536]
    assert (cell["seeds"], cell["untimed"]) == (2, 0), "a run stopped after its chain ended still says its time"
    assert cell["seconds"] == [40.0, 133.0, 133.0], "a longer run's time holds the run it went on from, a copy adds nothing"
    again = _Repo(runs, said)
    S.reading(again, LAW, room_bytes=None, ladder=LADDER)
    assert not any("FROM measurements" in sql for sql in again.asked), "a run's time does not change: it is read once"
    S._TOTALS.clear()
