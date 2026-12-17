from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
LAW = json.loads((ROOT / "graph_scale_dynamics/resources/configs/candidate_sparse_anchor.json").read_text())
EVERY = ["random", "square", "triangular", "cubic", "bcc", "fcc", "tesseract"]


def _ran(repo, campaign: str, law: str, n: int, seed: int = 0) -> None:
    job_id = f"ran-{law[:10]}-{n}-{seed}"
    repo.insert_job(job_id=job_id, campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=n,
                    seed=seed, spec={}, priority=100_000_000 + n)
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
            _ran(repo, blind[0], law, n, seed)
    focus.step(repo, force=True)
    yield repo, blind[0], law
    repo.close()


def _jobs(repo, campaign: str, law: str) -> list[dict]:
    return [dict(row) for row in repo.conn.execute(
        "SELECT job_id, n, seed, status, requested_by, spec_json FROM jobs WHERE campaign_id=? AND candidate_id=? "
        "AND kind='simulate' ORDER BY n, seed", (str(campaign), str(law))).fetchall()]


def test_a_press_of_chosen_starts_runs_them_in_the_law_s_own_campaign_its_job_carrying_the_list(folder):
    from graph_scale_dynamics.operations import chosen_starts, focus, kept_runs, law_place, push, push_ladder
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.scheduling.job_creation import OF_STARTS
    from graph_scale_dynamics.services.api import focus_route
    repo, home, law = folder

    done = focus_route.act(repo, {"do": "more_seeds", "law": law, "campaign": home, "n": 4096, "count": 2,
                                  "starts": ["empty", "random"]})
    assert done["did"] == "chosen_starts" and done["starts"] == ["empty", "random"] and done["seeds"] == [0, 1]
    camp = done["campaign"]
    state = focus.load(repo)
    assert camp == push_ladder.campaign(repo, state), "the push's own campaign, where its whole seeds run"
    assert chosen_starts.held(state) == {}, "no campaign of chosen starts is made"
    assert not chosen_starts.is_chosen(repo.campaign(camp)["spec"])
    jobs = _jobs(repo, camp, law)
    assert [(j["n"], j["seed"], j["status"]) for j in jobs] == [(4096, 0, "queued"), (4096, 1, "queued")]
    assert all(pressed.is_pressed(j) and "chosen starts: random" in j["requested_by"] for j in jobs)
    execution = json.loads(jobs[0]["spec_json"])["execution"]
    assert execution[OF_STARTS] == ["random"]
    assert execution["one_shot"]["given_start"]["family"].startswith("random")
    assert not execution["one_shot"].get("more_given"), "the job runs the chain from empty and the random start's"

    whole_key = kept_runs.wanted_key(repo.campaign(camp)["spec"], law, repo.candidate(law, camp)["spec"], 4096)
    assert kept_runs.chains_key(jobs[0]["spec_json"]) != whole_key, "its chains are keyed apart from a whole seed's"
    assert [r["campaign_id"] for r in push.run_rows(repo, law)] == [home] * 9, "whole seeds only"
    assert len(push.run_rows(repo, law, campaigns=[camp])) == 2
    assert {row["n"] for row in push.sizes(repo, law)} == {64, 256, 1024}

    read = law_place.reading(repo, state, law, home)
    starts = read["starts"]
    assert [s["name"] for s in starts["choosable"]] == ["empty", *EVERY]
    assert [s["key"] for s in starts["choosable"]][:3] == ["empty", "given", "square"]
    assert starts["partial"] == [{"campaign": camp, "starts": ["empty", "random"], "sizes": [
        {"n": 4096, "seeds": starts["partial"][0]["sizes"][0]["seeds"], "counts": {"waiting": 2}}]}]
    assert [seed["seed"] for seed in starts["partial"][0]["sizes"][0]["seeds"]] == [0, 1]
    assert 4096 not in {size["n"] for size in read["runs"]["sizes"]}, "the push's seeds column counts whole seeds only"

    again = focus_route.act(repo, {"do": "push_to", "law": law, "campaign": home, "n": 4096, "count": 1,
                                   "starts": ["random"]})
    assert again["campaign"] == camp and again["seeds"] == [2], "the same starts, the same campaign, the next seed"
    other = focus_route.act(repo, {"do": "more_seeds", "law": law, "campaign": home, "n": 4096, "count": 1,
                                   "starts": ["square"]})
    assert other["campaign"] == camp and other["starts"] == ["empty", "random", "square"], (
        "a law's runs of every start set in one campaign; the random start, a twin, runs in every seed")
    assert chosen_starts.held(focus.load(repo)) == {}
    assert sorted(key for _camp, key in chosen_starts.lists_of(repo, law)) == ["random", "random+square"]


def test_a_press_of_every_start_is_a_whole_seed_with_the_key_it_had(folder):
    from graph_scale_dynamics.operations import chosen_starts, focus, kept_runs
    from graph_scale_dynamics.services.api import focus_route
    repo, home, law = folder
    done = focus_route.act(repo, {"do": "more_seeds", "law": law, "campaign": home, "n": 1024, "count": 1,
                                  "starts": ["empty", *EVERY]})
    assert done["did"] == "more_seeds" and done["seeds"] == [3]
    assert chosen_starts.held(focus.load(repo)) == {}, "no campaign of chosen starts is made for every start"
    job = next(j for j in _jobs(repo, done["campaign"], law) if j["n"] == 1024 and j["seed"] == 3)
    wanted = kept_runs.wanted_key(repo.campaign(done["campaign"])["spec"], law,
                                  repo.candidate(law, done["campaign"])["spec"], 1024)
    assert kept_runs.chains_key(job["spec_json"]) == wanted
    plain = focus_route.act(repo, {"do": "more_seeds", "law": law, "campaign": home, "n": 1024, "count": 1})
    assert plain["did"] == "more_seeds" and plain["seeds"] == [4], "a press with no starts named is as before"


def test_a_press_that_names_no_campaign_still_knows_the_study_s_starts(folder):
    from graph_scale_dynamics.services.api import focus_route
    repo, _home, law = folder
    assert focus_route.act(repo, {"do": "more_seeds", "law": law, "n": 4096, "count": 1, "starts": ["fcc"]})["queued"] == 1


def test_a_press_of_chosen_starts_is_refused_with_its_reason(folder):
    from graph_scale_dynamics.services.api import focus_route
    repo, home, law = folder
    ask = {"do": "more_seeds", "law": law, "campaign": home, "count": 1}
    with pytest.raises(ValueError, match="tick one start beside empty"):
        focus_route.act(repo, dict(ask, n=4096, starts=["empty"]))
    with pytest.raises(ValueError, match="no start of this study is named honeycomb"):
        focus_route.act(repo, dict(ask, n=4096, starts=["honeycomb"]))
    with pytest.raises(ValueError, match="N=4,096 has no seed of random of this law yet"):
        focus_route.act(repo, dict(ask, n=16384, starts=["random"]))
    with pytest.raises(ValueError, match="one to 3 at a time"):
        focus_route.act(repo, dict(ask, n=4096, starts=["random"], count=4))
    with pytest.raises(ValueError, match="N=4,096 has no whole seed of this law yet"):
        focus_route.act(repo, dict(ask, n=16384))
    with pytest.raises(ValueError, match="is no rung of the ladder"):
        focus_route.act(repo, dict(ask, n=5000))


def test_a_start_climbs_on_its_own_seeds_one_size_at_a_time_where_no_whole_seed_ran(folder):
    from graph_scale_dynamics.services.api import focus_route
    repo, home, law = folder
    ask = {"do": "more_seeds", "law": law, "campaign": home, "count": 1}
    first = focus_route.act(repo, dict(ask, n=4096, starts=["fcc"]))
    with pytest.raises(ValueError, match="N=4,096 has no seed of random, fcc of this law yet"):
        focus_route.act(repo, dict(ask, n=16384, starts=["fcc"]))
    repo.conn.execute("UPDATE jobs SET status='done' WHERE campaign_id=? AND candidate_id=?", (first["campaign"], law))
    up = focus_route.act(repo, dict(ask, n=16384, starts=["fcc"]))
    assert (up["n"], up["queued"], up["starts"]) == (16384, 1, ["empty", "random", "fcc"])
    with pytest.raises(ValueError, match="N=4,096 has no seed of random, bcc of this law yet"):
        focus_route.act(repo, dict(ask, n=16384, starts=["bcc"]))
    with pytest.raises(ValueError, match="N=16,384 has no seed of random, fcc of this law yet"):
        focus_route.act(repo, dict(ask, n=65536, starts=["fcc"]))


def test_one_seed_of_every_start_goes_one_size_past_the_deepest_the_law_ran_whole(folder):
    from graph_scale_dynamics.operations import chosen_starts, focus, kept_runs, push_ladder
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.services.api import focus_route
    repo, home, law = folder
    ask = {"do": "more_seeds", "law": law, "campaign": home, "n": 4096, "count": 1}
    first = focus_route.act(repo, dict(ask))
    assert (first["did"], first["seeds"], first["queued"]) == ("more_seeds", [0], 1), (
        "the first seed the law ran at the size below, so a seed is followed up the ladder")
    camp = first["campaign"]
    assert camp == push_ladder.campaign(repo, focus.load(repo)), "the push's campaign, as a seed of one start's"
    assert focus_route.act(repo, dict(ask))["seeds"] == [1]
    jobs = _jobs(repo, camp, law)
    assert [(j["n"], j["seed"], j["status"]) for j in jobs] == [(4096, 0, "queued"), (4096, 1, "queued")]
    assert all(pressed.is_pressed(j) and chosen_starts.MARK not in j["requested_by"] for j in jobs)
    wanted = kept_runs.wanted_key(repo.campaign(camp)["spec"], law, repo.candidate(law, camp)["spec"], 4096)
    assert kept_runs.chains_key(jobs[0]["spec_json"]) == wanted, "a whole seed, every start, as the push runs it"


def test_a_seed_of_chosen_starts_runs_here_its_two_chains_alone(folder):
    from tests.support.engines import require_rust_engine
    require_rust_engine()
    from graph_scale_dynamics.scaleflow import engine_door
    from graph_scale_dynamics.scaleflow.one_shot import analyze_one_shot_envelope, run_one_shot
    from graph_scale_dynamics.services.api import focus_route
    repo, home, law = folder
    done = focus_route.act(repo, {"do": "more_seeds", "law": law, "campaign": home, "n": 4096, "count": 1,
                                  "starts": ["random"]})
    job = _jobs(repo, done["campaign"], law)[0]
    spec = json.loads(job["spec_json"])
    envelope = run_one_shot(spec["candidate_spec"], 4096, int(job["seed"]), one_shot=spec["execution"]["one_shot"],
                            initial_multiplier=int(spec["execution"]["sweeps_multiplier"]),
                            simulate=engine_door.simulate_of("rust"))
    metrics, _ = analyze_one_shot_envelope(envelope, seed=int(job["seed"]))
    assert sorted(metrics["census"]) == ["empty", "given"], "the chain from empty and the random start's, read"
