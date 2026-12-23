from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
LAW = json.loads((ROOT / "graph_scale_dynamics/resources/configs/candidate_sparse_anchor.json").read_text())
EVERY = ["given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract"]


def _ran(repo, campaign: str, law: str, n: int, seed: int = 0, start: str = "empty") -> None:
    job_id = f"ran-{law[:10]}-{n}-{start}-{seed}"
    repo.insert_job(job_id=job_id, campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=n,
                    seed=seed, start=start, spec={}, priority=100_000_000 + n)
    repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (job_id,))
    repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,worker,started_utc,finished_utc,exit_code,"
                      "peak_rss_bytes,wall_seconds,peak_edge_count) VALUES(?,?,?,?,?,?,?,?,?,?)",
                      (f"a-{job_id}", job_id, 1, "w", "2026-12-06T10:00:00Z", "2026-12-06T10:01:00Z", 0,
                       200 * 1024 ** 2, n / 1000.0, 4 * n))


@pytest.fixture
def folder(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, study_map
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    SD.start(repo, SD.design_for(ROOT, "187"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    blind = sorted((str(c["campaign_id"]) for c in repo.all_campaigns()
                    if c["spec"]["study_design"]["kind"] == "blind"), key=int)
    law = study_map._insert(repo, blind[0], LAW)
    for n in (64, 256, 1024):
        for seed in range(3):
            for start in ("empty", *EVERY):
                _ran(repo, blind[0], law, n, seed, start)
    focus.step(repo, force=True)
    yield repo, blind[0], law
    repo.close()


def _queued(repo, law: str) -> list[tuple]:
    return [(row["start"], int(row["n"]), int(row["seed"]), json.loads(row["spec_json"])["execution"]["one_shot"]) for row in
            repo.conn.execute("SELECT start, n, seed, spec_json FROM jobs WHERE candidate_id=? AND kind='simulate' "
                              "AND status='queued' ORDER BY n, seed, start", (str(law),)).fetchall()]


def test_a_press_on_the_triangular_start_queues_that_start_and_no_other(folder):
    from graph_scale_dynamics.operations import law_place, focus, push
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.services.api import focus_route
    repo, home, law = folder
    done = focus_route.act(repo, {"do": "more_seeds", "law": law, "campaign": home, "n": 1024, "count": 1, "starts": ["triangular"]})
    assert done["did"] == "more_seeds" and done["seeds"] == {"triangular": [3]} and done["queued"] == 1
    assert "triangular 3" in done["said"]
    [(start, n, seed, one_shot)] = _queued(repo, law)
    assert (start, n, seed) == ("triangular", 1024, 3)
    assert one_shot["only"] == "triangular" and [given["name"] for given in one_shot["more_given"]] == ["triangular"]
    assert "given_start" not in one_shot, "neither the start from empty nor the random one runs beside it"
    row = repo.conn.execute("SELECT requested_by FROM jobs WHERE status='queued'").fetchone()
    assert pressed.is_pressed(dict(row))
    ran = push.seeds_ran(repo, law)
    assert ran[("triangular", 1024)]["asked"] == {0, 1, 2, 3} and ran[("empty", 1024)]["asked"] == ran[("given", 1024)]["asked"] == {0, 1, 2}
    read = law_place.reading(repo, focus.load(repo), law, home)
    size = next(one for one in read["runs"]["sizes"] if one["n"] == 1024)
    assert [(one["start"], one["seed"], one["state"]) for one in size["seeds"]] == [("triangular", 3, "waiting")], size


def test_the_law_page_is_told_the_random_graph_its_runs_start_from(folder):
    from graph_scale_dynamics.measurements import random_starts
    from graph_scale_dynamics.operations import focus, law_place
    from graph_scale_dynamics.services.api import focus_route
    repo, home, law = folder
    focus_route.act(repo, {"do": "more_seeds", "law": law, "campaign": home, "n": 256, "count": 2, "starts": ["random"]})
    ran = {one_shot["given_start"]["family"] for _start, _n, _seed, one_shot in _queued(repo, law)}
    said = law_place.reading(repo, focus.load(repo), law, home)["given_start"]
    assert ran == {said} and 0 < random_starts.parse(said) <= 32, "one mean degree a law, the same on every seed, and the page says that one"


def test_the_random_start_is_asked_by_its_name_and_several_starts_make_a_run_each(folder):
    from graph_scale_dynamics.services.api import focus_route
    repo, home, law = folder
    ask = {"do": "more_seeds", "law": law, "campaign": home, "n": 256}
    done = focus_route.act(repo, dict(ask, count=2, starts=["random", "fcc"]))
    assert done["seeds"] == {"given": [3, 4], "fcc": [3, 4]} and done["queued"] == 4
    again = focus_route.act(repo, dict(ask, count=1, starts=["fcc"]))
    assert again["seeds"] == {"fcc": [5]}, "a start's next seed is counted on that start alone"
    every = focus_route.act(repo, dict(ask, count=1))
    assert every["queued"] == 8 and every["seeds"]["empty"] == [3] and every["seeds"]["fcc"] == [6], (
        "a press that names no start asks every start for its own next seed")


def test_a_start_goes_one_size_past_the_deepest_it_ran_whatever_the_others_did(folder):
    from graph_scale_dynamics.services.api import focus_route
    repo, home, law = folder
    ask = {"do": "more_seeds", "law": law, "campaign": home, "count": 1}
    with pytest.raises(ValueError, match="N=4,096 has no run of fcc of this law yet"):
        focus_route.act(repo, dict(ask, n=16384, starts=["fcc"]))
    first = focus_route.act(repo, dict(ask, n=4096, starts=["fcc"]))
    assert (first["n"], first["seeds"]) == (4096, {"fcc": [0]}), "no other start need run at this size first"
    repo.conn.execute("UPDATE jobs SET status='done' WHERE candidate_id=? AND n=4096", (law,))
    up = focus_route.act(repo, dict(ask, n=16384, starts=["fcc"]))
    assert (up["n"], up["queued"], up["seeds"]) == (16384, 1, {"fcc": [0]})
    with pytest.raises(ValueError, match="N=4,096 has no run of bcc of this law yet"):
        focus_route.act(repo, dict(ask, n=16384, starts=["bcc"]))


def test_a_press_that_cannot_run_is_refused_with_its_reason(folder):
    from graph_scale_dynamics.services.api import focus_route
    repo, home, law = folder
    ask = {"do": "more_seeds", "law": law, "campaign": home, "count": 1}
    with pytest.raises(ValueError, match="honeycomb"):
        focus_route.act(repo, dict(ask, n=1024, starts=["honeycomb"]))
    with pytest.raises(ValueError, match="one to 3 at a time"):
        focus_route.act(repo, dict(ask, n=1024, starts=["random"], count=4))
    with pytest.raises(ValueError, match="is no rung of the ladder"):
        focus_route.act(repo, dict(ask, n=5000))


def test_one_press_gives_every_start_one_seed_at_a_size_to_4096_whatever_it_ran_before(folder):
    from graph_scale_dynamics.services.api import focus_route
    repo, home, law = folder
    repo.conn.execute("DELETE FROM attempts WHERE job_id IN (SELECT job_id FROM jobs WHERE start='cubic' AND n>64)")
    repo.conn.execute("DELETE FROM jobs WHERE start='cubic' AND n>64")
    done = focus_route.act(repo, {"do": "more_seeds", "law": law, "campaign": home, "n": 1024, "count": 1})
    assert done["seeds"]["cubic"] == [0] and done["queued"] == 8, "a start left behind at a smaller size gets its seed here too"
    assert {start: seeds for start, seeds in done["seeds"].items() if start != "cubic"} == {start: [3] for start in ("empty", *EVERY) if start != "cubic"}
    with pytest.raises(ValueError, match="a start goes one size past the deepest it ran"):
        focus_route.act(repo, {"do": "more_seeds", "law": law, "campaign": home, "n": 16384, "count": 1})


def test_above_4096_the_starts_that_may_run_do_and_the_others_are_named(folder):
    from graph_scale_dynamics.operations import push
    names = {"empty": "empty", "given": "random", "cubic": "cubic"}
    ran = {(start, 4096): {"done": 3, "asked": 3} for start in ("empty", "given")}
    assert push.every_start_at(ran, names, 16384) == ({"empty": "empty", "given": "random"}, {"cubic": "cubic"})
    assert push.every_start_at({}, names, 4096) == (names, {})
