from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
SPEC = {"dsl_version": 1, "init": "empty",
        "dynamics": {"beta": 5.0, "kind": "equilibrium", "locality": 0.8, "sweeps": 30, "zero_temperature": True,
                     "move_mix": {"add": 0.1, "delete": 0.1, "swap": 0.8}},
        "terms": [{"coeff": {"c0": 0.35, "scale": "one"}, "op": "degree_cube_sum", "params": {}}]}


@pytest.fixture
def folder(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.operations import study_map
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    SD.start(repo, SD.design_for(ROOT, "177"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    campaign = sorted((str(c["campaign_id"]) for c in repo.all_campaigns() if c["spec"]["study_design"]["kind"] == "blind"), key=int)[0]
    law, other = (study_map._insert(repo, campaign, dict(json.loads(json.dumps(SPEC)), terms=[
        {"coeff": {"c0": c0, "scale": "one"}, "op": "degree_cube_sum", "params": {}}])) for c0 in (0.35, 0.36))
    yield repo, campaign, law, other
    repo.close()


def test_the_stamp_moves_with_what_the_law_s_page_draws_and_with_nothing_of_another_law(folder):
    from graph_scale_dynamics.operations import films, law_now
    repo, campaign, law, other = folder
    first = law_now.stamp(repo, law)
    assert law_now.stamp(repo, law) == first and law_now.stamp(repo, other) != first
    seen = [first]

    def moved(what):
        now = law_now.stamp(repo, law)
        assert now not in seen, what
        seen.append(now)

    repo.insert_job(job_id="one", campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=64, seed=9, spec={}, priority=0)
    moved("a seed queued")
    repo.conn.execute("UPDATE jobs SET status='leased' WHERE job_id='one'")
    moved("a seed taken by a worker")
    repo.conn.execute("INSERT INTO auxiliary_attempts(auxiliary_attempt_id,campaign_id,candidate_id,work_kind,status,submitted_utc,metadata_json) "
                      "VALUES('film-a',?,?,?,?,'2026-12-21T15:00:00Z','{}')", (campaign, law, films.WORK_KIND, films.SUBMITTED))
    moved("a film asked for")
    held = seen[-1]
    repo.insert_job(job_id="two", campaign_id=campaign, candidate_id=other, kind="simulate", stage="base", n=64, seed=9, spec={}, priority=0)
    assert law_now.stamp(repo, law) == held, "another law's seed is no news of this one"
    assert law_now.reading(repo, law)["stamp"] == held and [film["attempt"] for film in law_now.reading(repo, law)["films"]] == ["film-a"]


def test_a_law_at_rest_is_read_once_for_every_page_open_on_it_and_a_law_at_work_each_time(folder):
    from graph_scale_dynamics.operations import law_now
    repo, campaign, law, other = folder
    repo.conn.execute("DELETE FROM jobs")
    reads, clock = [], [0.0]

    def asked():
        return law_now.kept(repo, law, campaign, lambda: reads.append(1) or {"law": law, "films": {"films": []}}, clock=lambda: clock[0])

    first = asked()
    assert first["stamp"] == law_now.stamp(repo, law) and asked() == first and len(reads) == 1, "one reading serves the second page"
    clock[0] = law_now.KEPT_SECONDS + 1
    asked()
    assert len(reads) == 2, "kept a minute, no longer: ages said on the page go on"
    repo.insert_job(job_id="one", campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=64, seed=9, spec={}, priority=0)
    repo.conn.execute("UPDATE jobs SET status='leased' WHERE job_id='one'")
    asked()
    asked()
    assert law_now.going(repo, law) and len(reads) == 4, "a seed running changes by the second: its law is read each time"
