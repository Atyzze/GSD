from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from tests.integration.test_the_fleet_runs_one_mode_at_a_time_and_the_push_its_own_ladder_postgres import _finish, _job, _law, folder

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")
__all__ = ["folder"]

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


class Log:
    def write(self, *args, **kwargs):
        pass


@pytest.fixture
def study(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, hand_fed, imports, study_seed
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.services.controller.engine_campaign import run_engine_campaign
    init_db(isolated_postgres_schema.dsn)
    laws = tmp_path / "import"
    laws.mkdir()
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "189"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        shutil.copyfile(hand_fed.KNOWN_ANSWERS, laws / "known_answers.json")
        imports.settle(repo, laws, steady=imports.stamps_of(laws))
        home = study_seed.campaign_of(focus.load(repo))

        def decide() -> None:
            run_engine_campaign(repo, Log(), {"campaign_id": home, "spec": repo.campaign(home)["spec"]})

        decide()
        law = str(repo.conn.execute("SELECT MIN(candidate_id) AS law FROM jobs WHERE kind='simulate'").fetchone()["law"])
        yield repo, home, law, decide


def _runs(repo, law: str) -> dict[str, dict]:
    return {str(row["job_id"]): dict(row) for row in repo.conn.execute(
        "SELECT job_id, start, seed, status, error, requested_by FROM jobs WHERE candidate_id=? AND kind='simulate'", (law,)).fetchall()}


def _statuses(repo, law: str) -> set[str]:
    return {run["status"] for run in _runs(repo, law).values()}


def test_a_press_ends_what_waits_runs_and_is_paused_at_that_size_and_nothing_else(folder):
    from graph_scale_dynamics.db.lane_yield import ENDED_REASON, mode_yield_reason
    from graph_scale_dynamics.operations import held_runs, push, study_map
    from graph_scale_dynamics.services.api import focus_route
    repo, W, focus, camps, _laws = folder
    focus.step(repo, force=True)
    repo.conn.execute("UPDATE jobs SET status='cancelled' WHERE status='queued'")
    law, other = (study_map._insert(repo, camps["blind"], _law(beta)) for beta in (0.51, 0.52))
    here = [_job(repo, camps["blind"], law, 64, seed) for seed in range(4)]
    done = _job(repo, camps["blind"], law, 64, 9)
    repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (done,))
    elsewhere = [_job(repo, camps["blind"], law, 256), _job(repo, camps["blind"], other, 64)]
    repo.conn.execute("UPDATE jobs SET error='an earlier try was cut short' WHERE job_id=?", (here[0],))
    repo.conn.execute("UPDATE jobs SET priority=priority-50 WHERE job_id=?", (here[0],))
    running = W.claim_simulation_for_owner(repo, "executor-0")
    held_runs.pause(repo, here[2])
    held_runs.pause(repo, elsewhere[1])
    counted = {size["n"]: size["unfinished"] for size in push.runs(push.run_rows(repo, law))["sizes"]}
    assert running["job_id"] == here[0] and counted == {64: 4, 256: 1}, "the page counts what the press ends, the run that is over left out"

    said = focus_route.act(repo, {"do": "end_all", "law": law, "n": 64})
    assert (said["did"], said["waited"], said["under_way"]) == ("end_all", 3, 1) and said["said"].startswith("3 waiting and 1 under way at N=64 ended")
    assert [held_runs.state_of(repo, job) for job in here] == [held_runs.ENDED] * 4, "whatever it said of an earlier try, each can be gone on with"
    assert mode_yield_reason(repo, running) == ENDED_REASON, "its worker is told within seconds"
    assert held_runs.state_of(repo, done) == held_runs.OVER and held_runs.state_of(repo, elsewhere[0]) == held_runs.WAITS
    assert set(held_runs.paused(repo)) == {elsewhere[1]}, "a pause of another law stands"

    again = focus_route.act(repo, {"do": "end_all", "law": law, "n": 64})
    assert again["waited"] == again["under_way"] == 0 and "nothing to end" in again["said"]
    with pytest.raises(ValueError, match="name the law and the size"):
        focus_route.act(repo, {"do": "end_all", "law": law})


def test_the_study_leaves_ended_runs_alone_and_a_press_takes_them_up_first_in_line(study):
    from graph_scale_dynamics.operations import held_runs
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.services.api import focus_route
    repo, home, law, decide = study
    before = _runs(repo, law)
    assert len(before) == 24 and _statuses(repo, law) == {"queued"}
    assert held_runs.waits_said(repo, home, law, repo.engine_decisions(home, law)) is None
    assert focus_route.act(repo, {"do": "end_all", "law": law, "n": 64})["waited"] == 24
    for _ in range(3):
        decide()
    assert _statuses(repo, law) == {"cancelled"} and _runs(repo, law).keys() == before.keys(), "the study's next passes queue none of them again"
    state = repo.conn.execute("SELECT state FROM campaign_candidates WHERE campaign_id=? AND candidate_id=?", (home, law)).fetchone()["state"]
    assert state != "PARKED", "and the law is not put away for having no work"
    assert held_runs.waits_said(repo, home, law, repo.engine_decisions(home, law)) == "waits for a press on + or + all: its runs there were ended by hand"

    repo.conn.execute("UPDATE jobs SET created_utc='2026-12-01T10:00:00Z' WHERE candidate_id=?", (law,))
    asked = focus_route.act(repo, {"do": "more_seeds", "law": law, "campaign": home, "n": 64, "count": 1})
    after = _runs(repo, law)
    back = [run for run in after.values() if run["status"] == "queued"]
    assert asked["queued"] == asked["taken_up"] == 8 and asked["said"].startswith("8 seeds taken up again at N=64")
    assert after.keys() == before.keys(), "the ended runs themselves, one of each start, and no new ones beside them"
    assert len({run["start"] for run in back}) == 8 and all(pressed.is_pressed(run) and run["error"] is None for run in back)
    assert all(row["asked"] > "2026-12-02" for row in pressed.waiting(repo)), "their place in line is that of the press, not of the day they were made"
    first = repo.claim_job("worker-1", ("simulate",))
    assert first["candidate_id"] == law and {row["job_id"] for row in pressed.waiting(repo)} == {run["job_id"] for run in back} - {first["job_id"]}
    assert held_runs.waits_said(repo, home, law, repo.engine_decisions(home, law)) is None, "nothing waits for a press once some run"


def test_a_press_for_more_seeds_than_were_ended_takes_those_up_and_adds_new_ones(study):
    from graph_scale_dynamics.operations import held_runs
    from graph_scale_dynamics.services.api import focus_route
    repo, home, law, _decide = study
    ours = {run["seed"]: job for job, run in _runs(repo, law).items() if run["start"] == "empty"}
    kept, *others = sorted(ours)
    repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (ours[kept],))
    held_runs.end(repo, ours[others[0]])
    held_runs.end(repo, ours[others[1]])
    asked = focus_route.act(repo, {"do": "more_seeds", "law": law, "campaign": home, "n": 64, "count": 3, "starts": ["empty"]})
    [seeds] = asked["seeds"].values()
    assert (asked["taken_up"], asked["queued"]) == (2, 3) and seeds == [*others, others[1] + 1], asked
    waiting = [run["seed"] for run in _runs(repo, law).values() if run["start"] == "empty" and run["status"] == "queued"]
    assert sorted(waiting) == seeds, "each seed once"


def test_a_run_let_go_for_another_reason_is_still_queued_again_by_the_study(study):
    repo, _home, law, decide = study
    repo.conn.execute("UPDATE jobs SET status='cancelled', error='let go for memory' WHERE candidate_id=?", (law,))
    decide()
    assert _statuses(repo, law) == {"queued"} and {run["requested_by"] for run in _runs(repo, law).values()} == {"decider"}


@pytest.mark.parametrize("climbed", [False, True])
def test_a_push_waits_at_a_size_whose_runs_were_ended_and_goes_on_once_they_are_asked_for(folder, climbed):
    from graph_scale_dynamics.operations import push_ladder
    from graph_scale_dynamics.services.api import focus_route
    repo, _W, focus, camps, laws = folder
    law = laws["pushed"]
    focus.step(repo, force=True)
    focus_route.act(repo, {"do": "push_to", "law": law, "campaign": camps["pushed"], "n": 16384})
    push_ladder.tick(repo, force=True)
    camp = str(focus.load(repo)["campaigns"][push_ladder.PUSH])
    if climbed:
        _finish(repo, camp, law, max(push_ladder.rungs(repo, camp, law)))
        push_ladder.tick(repo, force=True)
    n = max(push_ladder.rungs(repo, camp, law))
    focus_route.act(repo, {"do": "end_all", "law": law, "n": n})
    for _ in range(2):
        push_ladder.tick(repo, force=True)
        assert not (push_ladder.rungs(repo, camp, law).get(n) or {}).get("queued"), "the push queues none of them again"
        assert focus.load(repo)[push_ladder.WAITS][law]["why"] == f"its runs at N={n:,} were ended by hand: + or + all takes them up again"
    focus_route.act(repo, {"do": "more_seeds", "law": law, "campaign": camps["pushed"], "n": n, "count": 1})
    push_ladder.tick(repo, force=True)
    assert push_ladder.rungs(repo, camp, law)[n]["queued"] == 8 and "ended by hand" not in focus.load(repo)[push_ladder.WAITS][law]["why"]
