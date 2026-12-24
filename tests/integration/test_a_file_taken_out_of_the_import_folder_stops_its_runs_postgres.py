from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

pytestmark = [pytest.mark.integration, pytest.mark.postgres]

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


class Log:
    def write(self, *args, **kwargs):
        pass


def test_its_waiting_runs_are_cancelled_a_running_one_stops_and_put_back_they_wait_again(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, hand_fed, imports, push, study_seed
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.services.controller.engine_campaign import run_engine_campaign
    init_db(isolated_postgres_schema.dsn)
    folder, name = tmp_path / "import", "known_answers.json"
    folder.mkdir()
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "189"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        shutil.copyfile(hand_fed.KNOWN_ANSWERS, folder / name)
        settle = lambda: imports.settle(repo, folder, steady=imports.stamps_of(folder))
        settle()
        home = study_seed.campaign_of(focus.load(repo))
        run = lambda: run_engine_campaign(repo, Log(), {"campaign_id": home, "spec": repo.campaign(home)["spec"]})
        tally = lambda: {row["status"]: int(row["k"]) for row in repo.conn.execute(
            "SELECT status, COUNT(*) k FROM jobs WHERE campaign_id=? AND kind='simulate' GROUP BY 1", (home,)).fetchall()}
        run()
        queued = tally()["queued"]
        taken = repo.claim_job("worker-1", ("simulate",))
        assert taken["campaign_id"] == home and tally() == {"queued": queued - 1, "leased": 1}
        aside = tmp_path / name
        (folder / name).rename(aside)
        [done] = settle()
        assert done["let_go"] and done["runs_let_go"] == queued and tally() == {"cancelled": queued}
        assert repo.preempt_reason(taken) == repo.PREEMPT_CANDIDATE_TERMINAL and repo.claim_job("worker-1", ("simulate",)) is None
        run()
        assert tally() == {"cancelled": queued} and settle() == [], "the decisions queue none of them again"
        aside.rename(folder / name)
        assert settle()[0]["taken_again"] and tally() == {"queued": queued}
        run()
        assert tally() == {"queued": queued} and repo.claim_job("worker-1", ("simulate",)) is not None


def test_a_press_takes_a_seed_that_waits_before_it_adds_one(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, hand_fed, imports, push, study_seed
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.services.controller.engine_campaign import run_engine_campaign
    init_db(isolated_postgres_schema.dsn)
    folder = tmp_path / "import"
    folder.mkdir()
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "189"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        shutil.copyfile(hand_fed.KNOWN_ANSWERS, folder / "known_answers.json")
        imports.settle(repo, folder, steady=imports.stamps_of(folder))
        home = study_seed.campaign_of(focus.load(repo))
        run_engine_campaign(repo, Log(), {"campaign_id": home, "spec": repo.campaign(home)["spec"]})
        rows = lambda: [dict(row) for row in repo.conn.execute("SELECT * FROM jobs WHERE kind='simulate' ORDER BY candidate_id, start, seed").fetchall()]
        law, count = rows()[0]["candidate_id"], len(rows())
        seeds = {(row["start"], row["seed"]) for row in rows() if row["candidate_id"] == law}
        first = min(seed for start, seed in seeds if start == "empty")
        made = push.more_seeds(repo, law, 64, count=1, starts=["empty"])
        assert made["seeds"] == {"empty": [first]} and made["put_first"] == made["queued"] == 1 and "1 seed put first" in made["said"], made
        assert len(rows()) == count, "no seed is added while one waits"
        assert [(row["start"], row["seed"]) for row in rows() if pressed.is_pressed(row)] == [("empty", first)]
        taken = repo.claim_job("worker-1", ("simulate",))
        assert (taken["candidate_id"], taken["start"], taken["seed"]) == (law, "empty", first), "it runs before every other"
        waits = len([1 for start, _seed in seeds if start == "empty"]) - 1
        for _ in range(waits):
            assert push.more_seeds(repo, law, 64, count=1, starts=["empty"])["put_first"] == 1
        added = push.more_seeds(repo, law, 64, count=1, starts=["empty"])
        assert added["put_first"] == 0 and added["queued"] == 1 and added["seeds"]["empty"][0] not in {seed for _start, seed in seeds}, "none waits: one more is added"
