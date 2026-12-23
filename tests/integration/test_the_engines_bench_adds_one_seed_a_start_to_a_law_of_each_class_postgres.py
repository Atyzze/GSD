from __future__ import annotations

import json

import pytest

from tests.integration import test_a_press_on_one_start_runs_that_start_alone_postgres as P

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")
folder = P.folder
ENGINES = ["python", "rust"]


@pytest.fixture
def classed(folder, monkeypatch):
    from graph_scale_dynamics.classes import pages
    from graph_scale_dynamics.operations import engine_bench as B
    repo, home, law = folder
    B._READ.clear()
    B._ENGINES.clear()
    B._CHOSEN.clear()
    members = [{"law": "a law that runs in no campaign here", "score": 9}, {"law": law, "score": 3}]
    found = {7: {"number": 7, "centre": "a law that runs in no campaign here", "members": members},
             9: {"number": 9, "centre": None, "members": [{"law": "another that does not run here", "score": 1}]}}
    monkeypatch.setattr(pages, "listing", lambda _repo: {"classes": [{"number": number} for number in found]})
    monkeypatch.setattr(pages, "page", lambda _repo, number: found[int(number)])
    return repo, home, law


def _jobs(repo, number: int = 1) -> list[dict]:
    from graph_scale_dynamics.operations import engine_bench as B
    return [dict(row) for row in repo.conn.execute("SELECT job_id, start, n, seed, status, spec_json, campaign_id, candidate_id FROM jobs WHERE "
                                                   "requested_by=? ORDER BY n, start", (B.asked_by(number),)).fetchall()]


def _ends(repo, job: dict, engines: dict, wall: float = 1.0) -> None:
    from graph_scale_dynamics.services.worker.engine_race import KEY
    repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (job["job_id"],))
    repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,worker,started_utc,finished_utc,exit_code,wall_seconds,resource_json) "
                      "VALUES(?,?,?,?,?,?,?,?,?)", (f"b-{job['job_id']}", job["job_id"], 1, "w", "2026-12-22T10:00:00Z", "2026-12-22T10:01:00Z", 0,
                                                    wall, json.dumps({KEY: {"bench": 1, "engines": engines, "seconds": 9.0}})))


def _took(seconds: float, *, same: bool = True) -> dict:
    return {"cpu_seconds": seconds, "wall_seconds": seconds, "resident_before_bytes": 100, "peak_rss_bytes": 300, "same": same}


def test_a_press_queues_every_start_at_each_size_on_one_seed_the_law_has_not_run(classed):
    from graph_scale_dynamics.operations import recorded_seeds
    from graph_scale_dynamics.services.api import focus_route
    from graph_scale_dynamics.services.worker.engine_race import KEY
    repo, home, law = classed
    recorded_seeds.note(repo, {law: {"64": [0, 1, 11]}})
    done = focus_route.act(repo, {"do": "engine_bench", "n": 256, "engines": ENGINES})
    assert done["bench"] == {"number": 1, "n": 256, "laws": 1, "queued": 16}
    jobs = _jobs(repo)
    assert {(job["n"], job["start"]) for job in jobs} == {(n, start) for n in (64, 256) for start in ("empty", *P.EVERY)}
    assert {job["seed"] for job in jobs} == {12}, "one past every seed run here and every seed its record holds"
    assert {job["campaign_id"] for job in jobs} == {home} and {job["candidate_id"] for job in jobs} == {law}
    execution = json.loads(jobs[0]["spec_json"])["execution"]
    assert execution[KEY] == {"bench": 1, "engines": ENGINES} and "engine" not in execution, "the fleet's own engine makes the seed"
    with pytest.raises(ValueError, match="a bench is under way"):
        focus_route.act(repo, {"do": "engine_bench", "n": 64, "engines": ENGINES})


def test_what_was_asked_wrongly_is_refused_in_words(classed):
    from graph_scale_dynamics.operations import engine_bench as B
    repo, _home, _law = classed
    for n, engines, said in ((16384, ENGINES, "N=64, N=256, N=1,024, N=4,096"), (64, ["cobol"], "no engine cobol"), (True, ENGINES, "compared to one of")):
        with pytest.raises(ValueError, match=said):
            B.press(repo, n, engines)
    assert _jobs(repo) == [] and B.document(repo)["benches"] == []


def test_an_engine_this_processor_cannot_run_is_refused_by_name(classed, monkeypatch):
    from graph_scale_dynamics.operations import engine_bench as B
    from graph_scale_dynamics.services.worker import engine_registry as R
    monkeypatch.setattr(R, "cpu_runs", lambda name: name != "vector")
    with pytest.raises(ValueError, match="this host cannot run Vector"):
        B.press(classed[0], 64, ["rust", "vector"])


def test_the_engines_are_set_against_rust_on_the_runs_both_made_and_the_seeds_are_counted(classed):
    from graph_scale_dynamics.operations import engine_bench as B
    repo, _home, law = classed
    B.press(repo, 64, ENGINES)
    first, second, third, *rest = _jobs(repo)
    _ends(repo, first, {"python": _took(8.0), "rust": _took(0.2)})
    _ends(repo, second, {"python": _took(4.0, same=False), "rust": _took(0.2)})
    _ends(repo, third, {"python": {"stopped": True}, "rust": _took(5.0)})
    read = B.reading(repo, 4)
    bench = read["bench"]
    python, rust = bench["engines"]
    assert (python["runs"], python["times_rust"], python["same"], python["stopped"]) == (2, round(0.4 / 12.0, 3), 1, 1)
    assert python["apart"] == [{"law": law, "n": 64, "start": second["start"]}]
    assert (rust["runs"], rust["times_rust"], rust["same"], rust["peak_bytes"]) == (3, 1.0, 3, 200)
    assert bench["seeds"]["made"] == 3 and bench["runs"] == {"done": 3, "of": 8} and bench["going"] is True
    assert bench["laws"] == [{"class": 7, "law": law, "seed": 3, "done": 3, "asked": 8, "seconds": {"python": 12.0, "rust": 5.4}, "same": False}]
    assert bench["without"] == [9] and read["classes"] == 1 and read["without"] == [9]
    assert 0 < bench["share"] < 1 and bench["left_seconds"] > 0
    for job in rest:
        _ends(repo, job, {"python": _took(1.0), "rust": _took(1.0)})
    ended = B.reading(repo, 4)["bench"]
    assert ended["going"] is False and ended["share"] == 1.0 and ended["left_seconds"] is None


def test_a_stop_lets_the_queued_runs_go_and_keeps_the_seeds_made(classed):
    from graph_scale_dynamics.operations import engine_bench as B
    from graph_scale_dynamics.services.api import focus_route
    repo, _home, _law = classed
    B.press(repo, 256, ENGINES)
    _ends(repo, _jobs(repo)[0], {"rust": _took(0.1)})
    assert focus_route.act(repo, {"do": "engine_bench_stop"})["bench"] == {"number": 1, "let_go": 15}
    assert sorted({job["status"] for job in _jobs(repo)}) == ["cancelled", "done"]
    found = B.reading(repo, 4)["bench"]
    assert found["going"] is False and found["runs"] == {"done": 1, "of": 1} and found["seeds"]["made"] == 1
    with pytest.raises(ValueError, match="no bench is under way"):
        B.stop(repo)
    assert B.press(repo, 64, ENGINES)["number"] == 2 and {job["seed"] for job in _jobs(repo, 2)} == {4}


def test_a_large_bench_is_queued_a_part_at_a_time_smallest_size_first(classed, monkeypatch):
    from graph_scale_dynamics.operations import engine_bench as B
    repo, _home, _law = classed
    monkeypatch.setattr(B.ask, "__kwdefaults__", {"at_once": 8})
    assert B.press(repo, 1024, ENGINES)["queued"] == 8 and {job["n"] for job in _jobs(repo)} == {64}
    assert B.reading(repo, 2)["bench"]["runs"] == {"done": 0, "of": 24}
    assert B.keep(repo) == 8 and {job["n"] for job in _jobs(repo)} == {64, 256}
    assert B.keep(repo) == 8 and B.keep(repo) == 0


def test_a_raced_seed_s_own_time_leaves_the_race_out_and_the_dex_s_recipe_holds_no_bench():
    from graph_scale_dynamics.operations import zone_bench
    from graph_scale_dynamics.services.worker.engine_race import KEY
    plain = {"execution": {"sweeps_multiplier": 1}, "record_points": 240, "engine_version": "x"}
    raced = {"execution": {"sweeps_multiplier": 1, KEY: {"bench": 1, "engines": ENGINES}}, "record_points": 240, "engine_version": "x"}
    assert zone_bench.execution_of(raced) == zone_bench.execution_of(plain)


def test_the_time_left_goes_by_what_a_run_took_whole_and_by_the_share_of_the_workers_the_bench_got():
    from datetime import datetime, timezone

    from graph_scale_dynamics.operations import engine_bench as B
    bench = {"engines": ENGINES, "asked_utc": "2026-12-22T10:00:00Z"}
    each = {"rust": {64: 1.0, 256: 2.0}, "python": {64: 10.0, 256: 20.0}}
    now = datetime(2026, 12, 22, 10, 10, tzinfo=timezone.utc)
    assert B.seconds_left(bench, [], {64: 4, 256: 2}, each, 2, "rust", now) == round((4 * 12.6 + 2 * 24.6) / 2, 1), "before any run: as priced"
    rows = [{"status": "done", "n": 64, "seconds": 2.0, "race": {"seconds": 26.4}, "probes": 1.0}] * 10
    assert B.seconds_left(bench, rows, {64: 4}, each, 1, "rust", now) == 240.0, "ten runs of 30 s in ten minutes of one worker: half of it was the bench's"
