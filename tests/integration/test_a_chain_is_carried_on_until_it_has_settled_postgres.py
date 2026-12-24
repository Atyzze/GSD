from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
SQUARES = {"dsl_version": 1, "init": "empty",
           "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 5.0, "scale": "one"}},
                     {"op": "induced_square_count", "params": {}, "coeff": {"c0": -6.0, "scale": "one"}},
                     {"op": "square_edge_overlap", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}],
           "dynamics": {"kind": "equilibrium", "beta": 4.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}, "sweeps": 250}}
AT = "2026-12-23T18:00:00Z"


@pytest.fixture
def folder(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, study_map, to_the_end
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling import worker_count
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    SD.start(repo, SD.design_for(ROOT, "198"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    blind = sorted((str(c["campaign_id"]) for c in repo.all_campaigns() if c["spec"]["study_design"]["kind"] == "blind"), key=int)[0]
    law = study_map._insert(repo, blind, SQUARES)
    focus.step(repo, force=True)
    repo.set_flag(worker_count.MOST_FLAG, "16")
    repo.set_flag(worker_count.FLAG, "16")
    to_the_end._SEEN.clear()
    yield repo, blind, law
    repo.close()


def _recorded(repo, job: dict, *, ended: str, certified: bool, sweeps: int = 1000) -> None:
    chains = [{"start": job["start"], "run_ended": ended, "certified": certified, "parts": {"moves": sweeps * int(job["n"])}}]
    repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (job["job_id"],))
    repo.conn.execute("INSERT INTO seed_chains(job_id,campaign_id,candidate_id,n,seed,start,replicate,sweeps_multiplier,execution_key,result_artifact,chains_json,created_utc) "
                      "VALUES(?,?,?,?,?,?,0,1,'k',?,?,?)", (job["job_id"], job["campaign_id"], job["candidate_id"], job["n"], job["seed"], job["start"], job["job_id"],
                                                          json.dumps(chains, sort_keys=True, separators=(",", ":")), AT))


def _ran(repo, campaign: str, law: str, n: int, start: str, seed: int, *, ended: str = "budget", certified: bool = False, by: str = "decider") -> None:
    from graph_scale_dynamics.operations import push_ladder
    store = push_ladder._store(repo, campaign)
    assert store.enqueue_seeds(campaign, law, n, seeds=1, queue_order=0, named=[seed], starts=[start], by=by) == 1
    [job] = repo.conn.execute("SELECT * FROM jobs WHERE campaign_id=? AND candidate_id=? AND n=? AND start=? AND seed=?", (campaign, law, n, start, seed)).fetchall()
    _recorded(repo, dict(job), ended=ended, certified=certified)


def _carried(repo) -> list[dict]:
    from graph_scale_dynamics.operations import to_the_end
    return [dict(row, execution=json.loads(row["spec_json"])["execution"]) for row in repo.conn.execute(
        "SELECT * FROM jobs WHERE requested_by=? ORDER BY n, start, seed", (to_the_end.BY,)).fetchall()]


def _later(minutes: int = 2):
    return lambda: 60.0 * minutes


def test_only_a_run_still_moving_when_its_budget_ended_is_made_again_longer_and_on_the_same_seed(folder):
    from graph_scale_dynamics.operations import push_ladder, to_the_end
    from graph_scale_dynamics.scaleflow import settled
    repo, blind, law = folder
    _ran(repo, blind, law, 64, "empty", 21)
    _ran(repo, blind, law, 64, "square", 21, ended="completed", certified=True)
    _ran(repo, blind, law, 64, "fcc", 21, ended="mean_degree_cap")
    assert [(row["n"], row["start"], row["seed"]) for row in to_the_end.owed(repo)] == [(64, "empty", 21)]
    assert to_the_end.tick(repo, clock=_later()) == {"asked": 1, "waiting": 0}
    [job] = _carried(repo)
    assert (job["n"], job["start"], job["seed"], job["status"]) == (64, "empty", 21, "queued")
    assert push_ladder.is_push(repo.campaign(str(job["campaign_id"]))["spec"]), "it runs outside the study's own campaign, whose decisions it leaves alone"
    one_shot = job["execution"]["one_shot"]
    assert one_shot["work_budget"] == 8 * 100_000_000_000 and one_shot["max_sweeps_multiplier"] == to_the_end.NO_LENGTH and one_shot["only"] == "empty"
    assert one_shot[settled.KEY] == settled.CONTRACT, "what ends it is what is seen of it"
    assert job["execution"]["sweeps_multiplier"] == 4 and one_shot["min_sweeps_multiplier"] == 8, "looked at from the study's own first look on, it ends no sooner than at twice the 1,000 sweeps the short one ran"
    assert to_the_end.owed(repo) == [] and to_the_end.tick(repo, clock=_later(4)) is None, "asked once, also while it runs"
    repo.conn.execute("UPDATE jobs SET status='failed' WHERE job_id=?", (job["job_id"],))
    assert to_the_end.owed(repo) == [], "one that failed is not tried for ever"


def test_a_chain_goes_on_round_after_round_and_the_one_that_has_had_least_goes_first(folder):
    from graph_scale_dynamics.operations import to_the_end
    repo, blind, law = folder
    _ran(repo, blind, law, 64, "empty", 21)
    for round_ in range(1, 5):
        assert to_the_end.tick(repo, clock=_later(2 * round_)) == {"asked": 1, "waiting": 0}, "no round is the last while it has not settled"
        [job] = [job for job in _carried(repo) if job["status"] == "queued"]
        assert job["execution"]["one_shot"]["work_budget"] == 8 ** round_ * 100_000_000_000
        _recorded(repo, job, ended="budget", certified=False, sweeps=1000 * 7 ** round_)
    _ran(repo, blind, law, 1024, "bcc", 21)
    assert [(row["n"], row["start"]) for row in to_the_end.owed(repo)] == [(1024, "bcc"), (64, "empty")]
    assert to_the_end.ended(repo) == {"chains": 1, "at_rest": 0, "at_the_cap": 0, "not_yet": 1, "rounds": 4}


def test_a_start_s_first_runs_go_before_where_they_take_their_length_from_it(folder):
    from graph_scale_dynamics.operations import push_ladder, to_the_end
    repo, blind, law = folder
    for n in (64, 256):
        _ran(repo, blind, law, n, "empty", 21)
    push_ladder._store(repo, blind).enqueue_seeds(blind, law, 1024, seeds=1, queue_order=0, named=[21], starts=["empty"])
    assert to_the_end.floors_from(repo) == 256
    assert [row["n"] for row in to_the_end.owed(repo)] == [64], "a run at 1,024 would wait for a longer one at 256; no run takes its length from 64"
    repo.conn.execute("UPDATE jobs SET status='cancelled' WHERE status='queued' AND candidate_id=?", (law,))
    assert {row["n"] for row in to_the_end.owed(repo)} == {64, 256}


def test_no_more_run_at_once_than_the_share_and_a_start_s_smaller_size_ends_first(folder):
    from graph_scale_dynamics.operations import to_the_end
    repo, blind, law = folder
    for start in ("empty", "square", "cubic", "bcc", "fcc"):
        _ran(repo, blind, law, 256, start, 21)
    _ran(repo, blind, law, 64, "empty", 21)
    assert to_the_end.at_once(repo) == 4 and to_the_end.tick(repo, clock=_later())["asked"] == 4
    under_way = {(job["n"], job["start"]) for job in _carried(repo)}
    assert (64, "empty") in under_way and (256, "empty") not in under_way and len(under_way) == 4
    assert to_the_end.tick(repo, clock=_later()) is None, "four of sixteen workers and no more"
    repo.conn.execute("UPDATE jobs SET status='done' WHERE requested_by=? AND n=64", (to_the_end.BY,))
    assert to_the_end.tick(repo, clock=_later())["asked"] == 1


def test_the_share_is_chosen_on_the_page_and_nought_lets_the_queued_go(folder):
    from graph_scale_dynamics.operations import to_the_end
    from graph_scale_dynamics.services.api import focus_route
    repo, blind, law = folder
    for start in ("empty", "square", "cubic"):
        _ran(repo, blind, law, 64, start, 21)
    to_the_end.tick(repo, clock=_later())
    off = focus_route.act(repo, {"do": "to_the_end", "share": 0})["to_the_end"]
    assert off["let_go"] == 3 and off["at_once"] == 0 and to_the_end.tick(repo, clock=_later(9)) is None
    with pytest.raises(ValueError, match="from 0 to 1"):
        focus_route.act(repo, {"do": "to_the_end", "share": 2})
    on = focus_route.act(repo, {"do": "to_the_end", "share": 1})["to_the_end"]
    assert on["at_once"] == 16 and to_the_end.tick(repo, clock=_later(12))["asked"] == 3, "those let go are asked for again"
    assert {job["status"] for job in _carried(repo)} == {"queued"} and "3 waiting" in to_the_end.words(to_the_end.reading(repo))
    assert to_the_end.command(repo, None)[1].startswith("share of the workers: 1\n0 running, 3 waiting") and to_the_end.command(repo, 2.0)[0] == 2


def test_a_seed_pressed_for_is_carried_on_before_the_others(folder):
    from graph_scale_dynamics.operations import to_the_end
    from graph_scale_dynamics.scheduling import pressed
    repo, blind, law = folder
    _ran(repo, blind, law, 64, "square", 21)
    _ran(repo, blind, law, 1024, "cubic", 21, by=pressed.BY)
    assert [(row["n"], row["start"]) for row in to_the_end.owed(repo)] == [(1024, "cubic"), (64, "square")]


def test_a_longer_run_that_came_to_rest_is_counted_and_stands_for_its_seed(folder):
    from graph_scale_dynamics.operations import to_the_end
    repo, blind, law = folder
    _ran(repo, blind, law, 64, "empty", 21)
    to_the_end.tick(repo, clock=_later())
    [job] = _carried(repo)
    _recorded(repo, job, ended="completed", certified=True, sweeps=90_000)
    assert to_the_end.ended(repo) == {"chains": 1, "at_rest": 1, "at_the_cap": 0, "not_yet": 0, "rounds": 1} and to_the_end.owed(repo) == []


def test_a_free_worker_takes_a_chain_carried_on_before_the_fleet_s_other_work(folder, monkeypatch):
    from graph_scale_dynamics.operations import push_ladder, to_the_end
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.services.worker import main as W
    monkeypatch.setattr(W, "_admitted", lambda *_a: True)
    repo, blind, law = folder
    _ran(repo, blind, law, 64, "empty", 21)
    push_ladder._store(repo, blind).enqueue_seeds(blind, law, 64, seeds=1, queue_order=0, named=[22], starts=["bcc"])
    to_the_end.tick(repo, clock=_later())
    [job] = _carried(repo)
    push_ladder._store(repo, blind).enqueue_seeds(blind, law, 64, seeds=1, queue_order=0, named=[23], starts=["bcc"], by=pressed.BY)
    said: dict = {}
    assert W.claim_simulation_for_owner(repo, "executor-0-1", said)["requested_by"] == pressed.BY, "a seed pressed for goes first"
    assert W.claim_simulation_for_owner(repo, "executor-1-1", said)["job_id"] == job["job_id"] and said["claim"] == "a chain carried on to its end"
    assert to_the_end.waiting(repo) == [] and W.claim_simulation_for_owner(repo, "executor-2-1", said)["requested_by"] == "decider"


def test_a_chain_carried_on_keeps_its_worker_while_the_dex_is_checked_and_gives_it_to_a_pressed_seed(folder, monkeypatch):
    from graph_scale_dynamics.db import lane_yield
    from graph_scale_dynamics.operations import modes, push_ladder, to_the_end
    from graph_scale_dynamics.scheduling import pressed
    repo, blind, law = folder
    _ran(repo, blind, law, 64, "empty", 21)
    to_the_end.tick(repo, clock=_later())
    [job] = _carried(repo)
    repo.conn.execute("UPDATE jobs SET status='leased' WHERE job_id=?", (job["job_id"],))
    push_ladder._store(repo, blind).enqueue_seeds(blind, law, 64, seeds=3, queue_order=0, starts=["bcc"])
    repo.conn.execute("UPDATE jobs SET created_utc=? WHERE status='queued'", (AT,))
    monkeypatch.setattr(push_ladder, "workers", lambda _repo: 1)
    mode = {"mode": modes.ZONE, "campaigns": [blind], "first": [blind], "laws": [], "beside": modes.BLIND}
    monkeypatch.setattr(modes, "here", lambda _repo: mode)
    assert modes.first_campaigns(mode) == (blind,) and lane_yield.mode_yield_reason(repo, job) is None, "the dex's runs wait and it goes on all the same"
    monkeypatch.setitem(mode, "mode", modes.PUSH)
    assert lane_yield.mode_yield_reason(repo, job) is not None, "a push has every worker"
    monkeypatch.setitem(mode, "mode", modes.ZONE)
    push_ladder._store(repo, blind).enqueue_seeds(blind, law, 64, seeds=1, queue_order=0, named=[40], starts=["fcc"], by=pressed.BY)
    repo.conn.execute("UPDATE jobs SET created_utc=? WHERE status='queued'", (AT,))
    assert lane_yield.mode_yield_reason(repo, job) == pressed.YIELD_REASON
