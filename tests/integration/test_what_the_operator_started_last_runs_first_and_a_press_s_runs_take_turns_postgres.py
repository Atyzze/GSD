from __future__ import annotations

import json
import shutil
from collections import Counter

import pytest

from tests.integration.test_the_fleet_runs_one_mode_at_a_time_and_the_push_its_own_ladder_postgres import _law, folder
from tests.support.moved_fleet import Fleet, MovedClock

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")
__all__ = ["folder"]
BASE = 100_000_000


@pytest.fixture
def host(folder, monkeypatch):
    from graph_scale_dynamics.operations import study_map
    from graph_scale_dynamics.scheduling import pressed
    repo, _W, focus, camps, _laws = folder
    focus.step(repo, force=True)
    repo.conn.execute("UPDATE jobs SET status='cancelled' WHERE status='queued'")
    clock, laws = MovedClock(monkeypatch), iter(range(1, 400))

    def law() -> str:
        return study_map._insert(repo, camps["blind"], _law(0.5 + 0.0005 * next(laws)))

    def queue(count: int, *, by: str | None = None, of: str | None = None, n: int = 64) -> list[str]:
        of = of or law()
        made = [f"{by or 'design'}-{of[:10]}-{n}-{clock.stamp()}-{seed}" for seed in range(count)]
        for seed, job in enumerate(made):
            assert repo.insert_job(job_id=job, campaign_id=camps["blind"], candidate_id=of, kind="simulate", stage="base", n=n, seed=seed, spec={}, priority=BASE + n, requested_by=by)
        return made

    def press(count: int, **which) -> list[str]:
        return queue(count, by=pressed.BY, **which)
    yield repo, clock, lambda workers: Fleet(repo, clock, workers, monkeypatch), queue, press


def test_a_newer_press_takes_one_worker_of_sixteen_older_runs_and_the_older_run_goes_on_after_it(host):
    from graph_scale_dynamics.scheduling import pressed
    repo, clock, fleet, _queue, press = host
    fleet = fleet(16)
    older = press(16)
    fleet.settles()
    assert sorted(fleet.runs()) == sorted(older)
    clock.on(4000)
    assert fleet.settles() == [], "with nothing waiting no turn ends"
    [newer] = press(1)
    assert fleet.turn() == [], "a press is given three seconds to find a free worker"
    clock.on(4)
    [moved] = fleet.settles()
    assert moved["took"] == newer and moved["gave"] in older and moved["reason"] == pressed.YIELD_REASON, "201, 2026-12-24 16:28: sixteen old presses held every worker and the new one waited"
    clock.on(600)
    assert fleet.settles() == [], "and the older run asks no younger one for its place back"
    clock.on(400)
    [turn] = fleet.settles()
    assert turn["took"] == moved["gave"] and turn["gave"] in older and turn["reason"] == pressed.TURN_REASON, "a quarter of an hour later it has the place of one of its own press"
    fleet.ends(newer)
    fleet.settles()
    assert sorted(fleet.runs()) == sorted(older)
    row = repo.conn.execute("SELECT lease_generation, attempts FROM jobs WHERE job_id=?", (moved["gave"],)).fetchone()
    assert (row["lease_generation"], row["attempts"]) == (2, 1) and newer not in fleet.runs(), "the same run taken up again, its first attempt given back"


def test_what_they_did_not_start_gives_way_first_and_then_the_oldest_of_what_they_did(host):
    from graph_scale_dynamics.domain.model import MODE_YIELD_REASON
    _repo, clock, fleet, queue, press = host
    fleet = fleet(8)
    oldest = press(2)
    clock.on(100)
    second = press(2)
    design = queue(4)
    fleet.settles()
    assert sorted(fleet.runs()) == sorted(oldest + second + design)
    clock.on(100)
    third = press(3)
    clock.on(4)
    assert {row["gave"] for row in fleet.settles()} < set(design) and set(oldest + second + third) < set(fleet.runs())
    clock.on(100)
    fourth = press(4)
    clock.on(4)
    moved = [row["gave"] for row in fleet.settles()]
    assert len(moved) == 4 and len(set(moved) & set(design)) == 1 and set(oldest) < set(moved) and len(set(moved) & set(second)) == 1, "the last of the design's, both of the oldest press, one of the next"
    assert set(third + fourth) < set(fleet.runs())
    clock.on(100)
    assert fleet.settles() == [] and MODE_YIELD_REASON not in {row["reason"] for row in fleet.gave}


def test_runs_of_two_presses_never_put_each_other_away_in_turn(host):
    from graph_scale_dynamics.scheduling import pressed
    _repo, clock, fleet, queue, press = host
    fleet = fleet(4)
    waits = queue(12)
    older = press(4)
    fleet.settles()
    for _ in range(3):
        clock.on(100)
        [newer] = press(1)
        clock.on(4)
        assert [row["took"] for row in fleet.settles()] == [newer]
        for _look in range(40):
            clock.on(10)
            assert {row["reason"] for row in fleet.settles()} <= {pressed.TURN_REASON} and newer in fleet.runs()
        fleet.ends(newer)
        fleet.settles()
        assert sorted(fleet.runs()) == sorted(older) and not set(fleet.runs()) & set(waits), "what they started before what they did not"
    assert Counter(row["reason"] for row in fleet.gave) == {pressed.YIELD_REASON: 3, pressed.TURN_REASON: 1}, "201, 2026-12-24 14:00 to 15:37: 426 slots given up and taken back"


def test_the_runs_of_one_press_take_turns_and_none_takes_back_the_slot_it_just_gave(host):
    from graph_scale_dynamics.scheduling import pressed
    repo, clock, fleet, _queue, press = host
    fleet = fleet(4)
    runs = press(14)
    fleet.settles()
    first = set(fleet.runs())
    clock.on(pressed.TURN_SECONDS - 60)
    assert fleet.settles() == [], "a turn is fifteen minutes"
    had = Counter()
    for _ in range(14 * 6):
        before = fleet.runs()
        clock.on(60)
        moved = fleet.settles()
        assert all(row["reason"] == pressed.TURN_REASON and row["took"] in runs for row in moved)
        assert not {row["gave"] for row in moved} & set(fleet.runs()), "the one that gave its place up waits behind every other"
        had.update(set(fleet.runs()) - set(before))
    assert set(had) == set(runs) and max(had.values()) - min(had[run] + (run in first) for run in runs) <= 1, had
    waited = repo.conn.execute("SELECT MAX(wall_seconds) AS most, MIN(wall_seconds) AS least FROM attempts WHERE error LIKE 'preempted%'").fetchone()
    assert waited["least"] >= pressed.TURN_SECONDS and waited["most"] <= pressed.TURN_SECONDS + 60


def test_one_run_more_than_workers_moves_one_run_a_turn_and_not_the_whole_fleet(host):
    from graph_scale_dynamics.scheduling import pressed
    _repo, clock, fleet, _queue, press = host
    fleet = fleet(4)
    runs = press(5)
    fleet.settles()
    away = []
    for _ in range(10):
        clock.on(pressed.TURN_SECONDS)
        moved = fleet.settles()
        assert len(moved) == 1, "each of four gave its place to the one before it, within seconds of each other"
        away.append(moved[0]["gave"])
    assert Counter(away) == dict.fromkeys(runs, 2)


def test_a_turn_a_newer_press_cut_short_is_gone_on_with_before_a_new_one_begins(host):
    from graph_scale_dynamics.scheduling import pressed
    _repo, clock, fleet, _queue, press = host
    fleet = fleet(2)
    runs = press(6)
    fleet.settles()
    assert set(fleet.runs()) == set(runs[:2])
    clock.on(pressed.TURN_SECONDS - 200)
    newer = press(2)
    clock.on(4)
    assert {row["gave"] for row in fleet.settles()} == set(runs[:2])
    clock.on(300)
    for job in newer:
        fleet.ends(job)
    fleet.settles()
    assert set(fleet.runs()) == set(runs[:2]), "they had most of a turn, and take the rest of it"
    clock.on(190)
    assert fleet.settles() == []
    clock.on(10)
    moved = fleet.settles()
    assert {row["gave"] for row in moved} == set(runs[:2]) and set(fleet.runs()) == set(runs[2:4])


def test_the_turns_of_one_press_leave_a_newer_press_and_an_older_one_alone(host):
    from graph_scale_dynamics.scheduling import pressed
    _repo, clock, fleet, _queue, press = host
    fleet = fleet(4)
    oldest = press(4)
    fleet.settles()
    clock.on(100)
    middle = press(6)
    clock.on(4)
    fleet.settles()
    assert not set(fleet.runs()) & set(oldest), "the newer press has every worker, its fifth and sixth run wait"
    clock.on(100)
    [newest] = press(1)
    clock.on(4)
    fleet.settles()
    for _ in range(8):
        clock.on(pressed.TURN_SECONDS)
        moved = fleet.settles()
        assert moved and {row["gave"] for row in moved} | {row["took"] for row in moved} <= set(middle) and newest in fleet.runs()


def test_a_run_whose_memory_is_refused_moves_no_other_run_for_it(host, monkeypatch):
    from graph_scale_dynamics.services.worker import main as W
    repo, clock, fleet, _queue, press = host
    fleet = fleet(4)
    older = press(4)
    fleet.settles()
    clock.on(100)
    [large] = press(1, n=1024)
    admitted = W._admitted

    def refused(repo, owner, job, held):
        if job["job_id"] != large:
            return admitted(repo, owner, job, held)
        repo.emit("memory_admission_deferred", {"job_id": job["job_id"]})
        repo.conn.execute("UPDATE events SET created_utc=? WHERE topic='memory_admission_deferred'", (clock.stamp(),))
        repo.release_job(job["job_id"], owner, int(job["lease_generation"]), defer_seconds=W.TRANSIENT_MEMORY_BACKOFF_SECONDS)
        return False
    monkeypatch.setattr(W, "_admitted", refused)
    clock.on(4)
    assert len(fleet.settles()) == 1
    for _ in range(50):
        clock.on(10)
        fleet.settles()
    assert len(fleet.gave) == 1 and sorted(fleet.runs()) == sorted(older), "one try, and then the worker goes back to the run it was taken from"


def test_a_waiting_seed_put_first_by_a_new_press_counts_as_pressed_now(host):
    from graph_scale_dynamics.scheduling import pressed
    repo, clock, fleet, _queue, press = host
    fleet = fleet(2)
    oldest = press(3)
    clock.on(100)
    newer = press(2)
    clock.on(4)
    fleet.settles()
    assert sorted(fleet.runs()) == sorted(newer)
    clock.on(100)
    pressed.note_put_first(repo, [oldest[2]])
    assert [row["job_id"] for row in pressed.waiting(repo)][0] == oldest[2]
    [moved] = fleet.settles()
    assert moved["took"] == oldest[2] and moved["gave"] in newer
    clock.on(100)
    assert fleet.settles() == []
    fleet.ends(oldest[2])
    pressed.note_put_first(repo, [])
    assert pressed._document(repo, pressed.PUT_FIRST_FLAG)["jobs"] == {}, "and nothing is kept of a run that has ended"


def _put_in(repo, folder, name: str, rows: list[dict]) -> None:
    from graph_scale_dynamics.operations import hand_fed, imports
    folder.mkdir(exist_ok=True)
    (folder / name).write_text(json.dumps(hand_fed.file_of(rows, "a test's laws")))
    imports.settle(repo, folder, steady=imports.stamps_of(folder))


def test_a_file_put_into_the_import_folder_goes_before_an_older_press_and_gives_way_to_a_newer_one(host, monkeypatch, tmp_path):
    from graph_scale_dynamics.operations import focus, study_seed
    from graph_scale_dynamics.scheduling import pressed
    repo, clock, fleet, queue, press = host
    monkeypatch.setattr(study_seed, "utc_now", clock.stamp)
    fleet = fleet(4)
    older, design = press(2), queue(6)
    fleet.settles()
    clock.on(100)
    _put_in(repo, tmp_path / "import", "mine.json", [{"label": "one", "spec": _law(0.05)}, {"label": "two", "spec": _law(0.07)}])
    [file] = pressed.files(repo)
    assert file["name"] == "mine.json" and len(file["laws"]) == 2 and file["campaign"] == str(study_seed.campaign_of(focus.load(repo)))
    of_file = [f"file-{at}" for at in range(3)]
    for at, job in enumerate(of_file):
        repo.insert_job(job_id=job, campaign_id=file["campaign"], candidate_id=file["laws"][at % 2], kind="simulate", stage="base", n=64, seed=at, spec={}, priority=BASE + 64)
    clock.on(4)
    moved = [row["gave"] for row in fleet.settles()]
    assert len(set(moved) & set(design)) == 2 and len(set(moved) & set(older)) == 1, "the design's two first, and then one of the older press"
    assert set(of_file) < set(fleet.runs())
    clock.on(100)
    newer = press(4)
    clock.on(4)
    fleet.settles()
    assert sorted(fleet.runs()) == sorted(newer)
    for job in newer:
        fleet.ends(job)
    clock.on(100)
    fleet.settles()
    assert set(of_file) < set(fleet.runs()) and set(fleet.runs()) - set(of_file) < set(older)


def test_a_file_the_design_gives_is_not_the_operator_s(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import hand_fed, imports
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling import pressed
    from tests.integration.test_the_fleet_runs_one_mode_at_a_time_and_the_push_its_own_ladder_postgres import ROOT, SURVEY
    init_db(isolated_postgres_schema.dsn)
    folder = tmp_path / "import"
    folder.mkdir()
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "189"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        shutil.copyfile(hand_fed.KNOWN_ANSWERS, folder / "known_answers.json")
        repo.set_flag(hand_fed.GIVEN, json.dumps(["known_answers.json"]))
        imports.settle(repo, folder, steady=imports.stamps_of(folder))
        assert pressed.files(repo) == []
        repo.set_flag(hand_fed.GIVEN, "[]")
        assert imports.note_whose(repo) and [file["name"] for file in pressed.files(repo)] == ["known_answers.json"]
