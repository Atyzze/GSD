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
                                                   "requested_by=? ORDER BY n, start", (B.asked_by({"number": number, "pressed": True}),)).fetchall()]


def _ends(repo, job: dict, engines: dict, wall: float = 1.0) -> None:
    from graph_scale_dynamics.services.worker.engine_race import KEY
    repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (job["job_id"],))
    repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,worker,started_utc,finished_utc,exit_code,wall_seconds,resource_json) "
                      "VALUES(?,?,?,?,?,?,?,?,?)", (f"b-{job['job_id']}", job["job_id"], 1, "w", "2026-12-22T10:00:00Z", "2026-12-22T10:01:00Z", 0,
                                                    wall, json.dumps({KEY: {"bench": 1, "engines": engines, "seconds": 9.0}})))


def _took(seconds: float, *, same: bool = True) -> dict:
    return {"cpu_seconds": seconds, "wall_seconds": seconds, "resident_before_bytes": 100, "peak_rss_bytes": 300, "same": same}


def test_a_press_queues_every_start_at_the_size_chosen_alone_on_one_seed_the_law_has_not_run(classed):
    from graph_scale_dynamics.operations import engine_bench as B
    from graph_scale_dynamics.operations import recorded_seeds
    from graph_scale_dynamics.services.api import focus_route
    from graph_scale_dynamics.services.worker.engine_race import KEY
    repo, home, law = classed
    recorded_seeds.note(repo, {law: {"64": [0, 1, 11]}})
    done = focus_route.act(repo, {"do": "engine_bench", "sizes": [4096], "engines": ENGINES})
    assert done["bench"] == {"number": 1, "sizes": [4096], "laws": 1, "queued": 8}
    jobs = _jobs(repo)
    assert {(job["n"], job["start"]) for job in jobs} == {(4096, start) for start in ("empty", *P.EVERY)}
    assert {job["seed"] for job in jobs} == {12}, "one past every seed run here and every seed its record holds"
    assert {job["campaign_id"] for job in jobs} == {home} and {job["candidate_id"] for job in jobs} == {law}
    execution = json.loads(jobs[0]["spec_json"])["execution"]
    assert execution[KEY] == {"bench": 1, "engines": ENGINES} and "engine" not in execution, "the fleet's own engine makes the seed"
    assert B.reading(repo, 4)["bench"]["sizes"] == [4096]
    with pytest.raises(ValueError, match="a bench is under way"):
        focus_route.act(repo, {"do": "engine_bench", "sizes": [64], "engines": ENGINES})


def test_a_second_size_is_set_beside_the_first_and_no_size_between_them_is_run(classed):
    from graph_scale_dynamics.operations import engine_bench as B
    repo, _home, _law = classed
    assert B.press(repo, [16384, 256], ENGINES)["sizes"] == [256, 16384]
    assert {job["n"] for job in _jobs(repo)} == {256} and B.keep(repo) == 0, "the larger size is queued once the smaller one's runs are taken"
    repo.conn.execute("UPDATE jobs SET status='leased' WHERE n=256")
    assert B.keep(repo) == 8 and sorted({job["n"] for job in _jobs(repo)}) == [256, 16384] and len(_jobs(repo)) == 16
    read = B.reading(repo, 4)
    assert read["bench"]["sizes"] == read["kept"][0]["sizes"] == [256, 16384] and read["first"] == 4096
    alone = B.cost(B.each_of(repo, None), {256: 8}, B.TIMES_BEFORE_ANY, 4, "rust")
    assert read["costs"]["256"] == alone, "each size is priced by itself: the page adds the ones chosen"
    each = B.each_of(repo, None)
    assert each["python"][64] / each["rust"][64] == pytest.approx(10.0) and each["python"][65536] / each["rust"][65536] == pytest.approx(45.0)


def test_the_central_laws_of_the_best_hundred_classes_are_taken_best_score_first(classed, monkeypatch):
    from graph_scale_dynamics.classes import pages
    from graph_scale_dynamics.operations import engine_bench as B
    repo, home, _law = classed
    scores = {1: 5, 2: 40, 3: 5, 4: 12}
    found = {number: {"number": number, "centre": f"centre {number}", "members": [{"law": f"best {number}", "score": 99}, {"law": f"centre {number}", "score": score}]}
             for number, score in scores.items()}
    monkeypatch.setattr(pages, "listing", lambda _repo: {"classes": [{"number": number} for number in found]})
    monkeypatch.setattr(pages, "page", lambda _repo, number: found[int(number)])
    monkeypatch.setattr(B, "homes_of", lambda _repo, laws, _sizes: {law: {"campaign": home, "ladder": [64, 4096]} for law in laws if law != "centre 4"})
    laws, without = B.chosen(repo)
    assert [(one["class"], one["law"], one["centre"]) for one in laws] == [(4, "best 4", False), (2, "centre 2", True), (1, "centre 1", True), (3, "centre 3", True)]
    assert without == []
    monkeypatch.setattr(B, "TOP", 3)
    B._CHOSEN.clear()
    read = B.reading(repo, 4)
    assert (read["classes"], read["of_classes"], read["stand_ins"], read["sizes"]) == (3, 4, 1, [64, 4096]), "only sizes every law's campaign runs are offered"


def test_a_bench_kept_from_before_sizes_were_chosen_apart_is_still_read(classed):
    from graph_scale_dynamics.operations import engine_bench as B
    repo, _home, _law = classed
    B.press(repo, [64], ENGINES)
    held = B.document(repo)
    held["benches"][0].update(n=1024)
    held["benches"][0].pop("sizes")
    held["benches"][0]["laws"][0].pop("centre")
    held["benches"][0].pop("pressed")
    B._keep(repo, held)
    repo.conn.execute("UPDATE jobs SET requested_by='the engines'' bench 1', status='done' WHERE requested_by LIKE 'the engines%'")
    bench = B.reading(repo, 4)["bench"]
    assert bench["runs"]["done"] == 8, "its runs are found under the name they were asked by"
    assert bench["sizes"] == [64, 256, 1024] and bench["laws"][0]["centre"] is True


def test_a_worker_takes_the_bench_s_runs_before_smaller_ones_the_dex_s_check_has_queued(classed):
    from graph_scale_dynamics.operations import engine_bench as B
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.services.worker import main as W
    repo, _home, _law = classed
    B.press(repo, [4096], ENGINES)
    armed = json.loads(_jobs(repo)[0]["spec_json"])
    armed["execution"].setdefault("one_shot", {})["run_length_floor_from"] = 64
    repo.conn.execute("UPDATE jobs SET spec_json=? WHERE n=4096", (json.dumps(armed),))
    repo.conn.execute("UPDATE jobs SET requested_by='decider', n=64, priority=1 WHERE job_id=?", (_jobs(repo)[0]["job_id"],))
    assert len(pressed.waiting(repo)) == 7 and {row["n"] for row in pressed.waiting(repo)} == {4096}
    taken = W.claim_simulation_for_owner(repo, "a worker")
    assert taken["n"] == 4096 and pressed.is_pressed(taken)


def test_what_was_asked_wrongly_is_refused_in_words(classed):
    from graph_scale_dynamics.operations import engine_bench as B
    repo, _home, _law = classed
    for n, engines, said in (([100], ENGINES, "N=64, N=256, N=1,024, N=4,096, N=16,384, N=65,536"), ([64], ["cobol"], "no engine cobol"),
                             ([True], ENGINES, "choose one size"), (None, ENGINES, "choose one size"), ([], ENGINES, "choose one size"),
                             ([64, 64], ENGINES, "or two to compare"), ([64, 256, 1024], ENGINES, "or two to compare")):
        with pytest.raises(ValueError, match=said):
            B.press(repo, n, engines)
    assert _jobs(repo) == [] and B.document(repo)["benches"] == []


def test_an_engine_this_processor_cannot_run_is_refused_by_name(classed, monkeypatch):
    from graph_scale_dynamics.operations import engine_bench as B
    from graph_scale_dynamics.services.worker import engine_registry as R
    monkeypatch.setattr(R, "cpu_runs", lambda name: name != "vector")
    with pytest.raises(ValueError, match="this host cannot run Vector"):
        B.press(classed[0], [64], ["rust", "vector"])


def test_the_engines_are_set_against_rust_on_the_runs_both_made_and_the_seeds_are_counted(classed):
    from graph_scale_dynamics.operations import engine_bench as B
    repo, _home, law = classed
    B.press(repo, [64], ENGINES)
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
    assert bench["laws"] == [{"class": 7, "law": law, "centre": False, "seed": 3, "done": 3, "asked": 8, "seconds": {"python": 12.0, "rust": 5.4}, "same": False}]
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
    B.press(repo, [64, 256], ENGINES)
    _ends(repo, _jobs(repo)[0], {"rust": _took(0.1)})
    assert focus_route.act(repo, {"do": "engine_bench_stop"})["bench"] == {"number": 1, "let_go": 7}
    assert sorted({job["status"] for job in _jobs(repo)}) == ["cancelled", "done"]
    found = B.reading(repo, 4)["bench"]
    assert found["going"] is False and found["runs"] == {"done": 1, "of": 1} and found["seeds"]["made"] == 1
    with pytest.raises(ValueError, match="no bench is under way"):
        B.stop(repo)
    assert B.press(repo, [64], ENGINES)["number"] == 2 and {job["seed"] for job in _jobs(repo, 2)} == {4}


def test_a_bench_after_one_stopped_before_its_first_run_asks_runs_of_its_own(classed):
    from graph_scale_dynamics.operations import engine_bench as B
    repo, _home, _law = classed
    B.press(repo, [4096], ENGINES)
    assert B.stop(repo)["let_go"] == 8
    assert B.press(repo, [4096], ["rust"])["queued"] == 8
    assert {(job["seed"], job["status"]) for job in _jobs(repo)} == {(3, "cancelled")} and {(job["seed"], job["status"]) for job in _jobs(repo, 2)} == {(4, "queued")}
    assert B.reading(repo, 4)["bench"]["runs"] == {"done": 0, "of": 8}


def test_a_large_bench_is_queued_a_part_at_a_time_smallest_size_first(classed, monkeypatch):
    from graph_scale_dynamics.operations import engine_bench as B
    repo, _home, _law = classed
    monkeypatch.setattr(B.ask, "__kwdefaults__", {"at_once": 8})
    assert B.press(repo, [1024, 64], ENGINES)["queued"] == 8 and {job["n"] for job in _jobs(repo)} == {64}
    assert B.reading(repo, 2)["bench"]["runs"] == {"done": 0, "of": 16}
    repo.conn.execute("UPDATE jobs SET status='leased' WHERE n=64")
    before = B.document(repo)
    assert B.keep(repo) == 8 and {job["n"] for job in _jobs(repo)} == {64, 1024}
    monkeypatch.setattr(B, "document", lambda _repo: before)
    assert B.reading(repo, 2)["bench"]["runs"] == {"done": 0, "of": 16}, "runs queued while the page was being read are counted once"
    monkeypatch.undo()
    assert B.keep(repo) == 0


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
