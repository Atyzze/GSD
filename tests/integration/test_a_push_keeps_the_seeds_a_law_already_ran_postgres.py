from __future__ import annotations

import json
from pathlib import Path

import pytest

from tests.support.starts import asked

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
H12 = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.31, "kind": "equilibrium", "locality": 0.357622,
                    "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30},
       "terms": [{"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}},
                 {"coeff": {"c0": -0.0113247, "scale": "one"}, "op": "degree_neighbor_gradient", "params": {}},
                 {"coeff": {"c0": -1.76001, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}
G = 10 ** 9


def _ran(repo, campaign: str, law: str, n: int, seed: int, spec: dict, status: str = "done") -> str:
    from graph_scale_dynamics.operations import kept_runs
    ids = []
    for start in asked(repo, campaign):
        alone = kept_runs.wanted_spec(repo.campaign(campaign)["spec"], law, spec["candidate_spec"], n, start)["execution"]["one_shot"]
        job_id = f"kept-{campaign}-{n}-{seed}-{spec['execution']['sweeps_multiplier']}-{start}"
        repo.insert_job(job_id=job_id, campaign_id=campaign, candidate_id=law, kind="simulate", stage=f"rung_n{n}", n=n,
                        seed=seed, start=start, spec=dict(spec, execution=dict(spec["execution"], one_shot=alone)), priority=n)
        if status == "done":
            repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (job_id,))
            repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,worker,started_utc,finished_utc,exit_code,"
                              "peak_rss_bytes,wall_seconds,peak_edge_count) VALUES(?,?,?,?,?,?,?,?,?,?)",
                              (f"a-{job_id}", job_id, 1, "w", "2026-12-03T10:00:00Z", "2026-12-03T10:01:00Z", 0,
                               20_000 * n, n / 1000.0, 4 * n))
        ids.append(job_id)
    return ids[0]


def _queued(repo, campaign: str, law: str) -> dict[int, list[int]]:
    out: dict[int, dict[int, set]] = {}
    for row in repo.conn.execute("SELECT n, seed, start FROM jobs WHERE campaign_id=? AND candidate_id=? AND status='queued'",
                                 (campaign, law)).fetchall():
        out.setdefault(int(row["n"]), {}).setdefault(int(row["seed"]), set()).add(row["start"])
    assert all(starts == set(asked(repo, campaign)) for seeds in out.values() for starts in seeds.values()), "each start's own run"
    return {n: sorted(out[n]) for n in sorted(out)}


def _seeds_of(kept: list[dict]) -> list[tuple]:
    found = sorted({(run["seed"], run["status"]) for run in kept})
    assert len(kept) == 8 * len(found), "every start of a seed is counted, each a run of its own"
    return found


@pytest.fixture
def pushed(isolated_postgres_schema, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, push_ladder, study_map
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling import memory as M
    from graph_scale_dynamics.scheduling import worker_count
    from graph_scale_dynamics.services.api import focus_route
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    SD.start(repo, SD.design_for(ROOT, "178"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    home = sorted((str(c["campaign_id"]) for c in repo.all_campaigns()
                   if c["spec"]["study_design"]["kind"] == "blind"), key=int)[5]
    law = study_map._insert(repo, home, H12)
    repo.set_flag(worker_count.MOST_FLAG, "32")
    repo.set_flag(worker_count.FLAG, "16")
    monkeypatch.setattr(push_ladder, "reach", lambda repo, kept=None: 10 * G)
    monkeypatch.setattr(push_ladder, "asked", lambda repo, campaign_id, law, n: None)
    monkeypatch.setattr(push_ladder, "read_at", lambda *_a, **_k: {"state": push_ladder.READ})
    monkeypatch.setattr(M, "memory_pressure_snapshot", lambda: {"available": False})
    monkeypatch.setattr(M, "system_memory", lambda: M.MemorySnapshot(total=98746621952, available=60 * G))
    focus.step(repo, force=True)
    focus_route.act(repo, {"do": "push", "law": law, "campaign": home})
    camp = str(focus.load(repo)["campaigns"][push_ladder.PUSH])
    push_ladder._held(repo, camp, law, focus._spec_of(repo, home, law))
    yield repo, home, camp, law
    repo.close()


def test_a_push_counts_the_seeds_its_law_already_ran_and_runs_only_what_is_missing(pushed):
    from graph_scale_dynamics.operations import kept_runs, push_ladder
    repo, home, camp, law = pushed
    spec = repo.campaign(camp)["spec"]
    candidate = repo.candidate(law, camp)["spec"]
    for n in (64, 256, 1024):
        for seed in (0, 1, 2):
            _ran(repo, home, law, n, seed, kept_runs.wanted_spec(spec, law, candidate, n))
    _ran(repo, home, law, 4096, 0, kept_runs.wanted_spec(spec, law, candidate, 4096))
    other = kept_runs.wanted_spec(spec, law, candidate, 4096)
    other["execution"] = dict(other["execution"], sweeps_multiplier=int(other["execution"]["sweeps_multiplier"]) + 1)
    _ran(repo, home, law, 4096, 1, other)
    again = _ran(repo, camp, law, 1024, 0, kept_runs.wanted_spec(spec, law, candidate, 1024), status="queued")

    kept = kept_runs.elsewhere(repo, camp, law)
    assert {n: [seed for seed, _status in _seeds_of(runs)] for n, runs in kept.items()} == {64: [0, 1, 2], 256: [0, 1, 2],
                                                                           1024: [0, 1, 2], 4096: [0]}, (
        "the same chains count; a seed run longer from the start is another run and does not")

    push_ladder.tick(repo, force=True)
    assert repo.conn.execute("SELECT status FROM jobs WHERE job_id=?", (again,)).fetchone()["status"] == "cancelled", (
        "a queued seed the law already ran is let go")
    assert _queued(repo, camp, law) == {4096: [1, 2]}, (
        "never the ladder again from 64: the rung its law ran in part gets only the seeds it lacks, beside seed 0")

    repo.conn.execute("UPDATE jobs SET status='done' WHERE campaign_id=? AND n=4096 AND status='queued'", (camp,))
    push_ladder.tick(repo, force=True)
    assert _queued(repo, camp, law) == {16384: [0, 1, 2]}, "then the next size, three seeds of its own"
    found = push_ladder.rungs(repo, camp, law, kept=kept_runs.elsewhere(repo, camp, law))
    assert found[64]["done"] == found[64]["kept"] == found[4096]["done"] == 24


def test_a_seed_pressed_by_the_operator_is_never_trimmed_from_a_push(pushed):
    from graph_scale_dynamics.operations import kept_runs, push_ladder
    repo, home, camp, law = pushed
    spec = repo.campaign(camp)["spec"]
    candidate = repo.candidate(law, camp)["spec"]
    for seed in (0, 1, 2):
        _ran(repo, camp, law, 64, seed, kept_runs.wanted_spec(spec, law, candidate, 64))
    pressed = _ran(repo, camp, law, 64, 3, dict(kept_runs.wanted_spec(spec, law, candidate, 64)), status="queued")
    repo.conn.execute("UPDATE jobs SET requested_by=? WHERE campaign_id=? AND n=64 AND seed=3",
                      (f"more seeds, {push_ladder.PRESSED}", camp))
    assert push_ladder.trim(repo, camp, law) == 0
    assert repo.conn.execute("SELECT status FROM jobs WHERE job_id=?", (pressed,)).fetchone()["status"] == "queued"


def test_a_seed_queued_or_running_in_another_campaign_is_waited_for_and_never_run_twice(pushed):
    from graph_scale_dynamics.operations import kept_runs, push_ladder
    repo, home, camp, law = pushed
    spec = repo.campaign(camp)["spec"]
    candidate = repo.candidate(law, camp)["spec"]
    for n in (64, 256, 1024, 4096):
        for seed in (0, 1, 2):
            _ran(repo, home, law, n, seed, kept_runs.wanted_spec(spec, law, candidate, n))
    wanted = kept_runs.wanted_spec(spec, law, candidate, 16384)
    for seed in (0, 1):
        _ran(repo, home, law, 16384, seed, wanted, status="queued")
    repo.conn.execute("UPDATE jobs SET status='leased' WHERE campaign_id=? AND n=16384 AND seed=1", (home,))
    mine = _ran(repo, camp, law, 16384, 0, wanted, status="queued")

    taken = kept_runs.elsewhere(repo, camp, law, in_flight=True)
    assert _seeds_of(taken[16384]) == [(0, "queued"), (1, "leased")]
    assert 16384 not in kept_runs.elsewhere(repo, camp, law), "a reading counts only what has run"

    push_ladder.tick(repo, force=True)
    assert repo.conn.execute("SELECT status FROM jobs WHERE job_id=?", (mine,)).fetchone()["status"] == "cancelled", (
        "the push lets its own queued copy go when the same seed is queued elsewhere")
    assert _queued(repo, camp, law) == {16384: [2]}, "only the seed no campaign holds"
    found = push_ladder.rungs(repo, camp, law, kept=taken)
    assert (found[16384]["queued"], found[16384]["leased"], found[16384]["kept"]) == (16, 8, 16)


def test_the_push_buys_no_size_above_one_its_seeds_did_not_certify_and_ends_its_law_s_state(pushed, monkeypatch):
    from graph_scale_dynamics.domain.model import CandidateState
    from graph_scale_dynamics.operations import focus, kept_runs, push_ladder
    repo, home, camp, law = pushed
    spec = repo.campaign(camp)["spec"]
    candidate = repo.candidate(law, camp)["spec"]
    for n in (64, 256, 1024, 4096):
        for seed in (0, 1, 2):
            _ran(repo, home, law, n, seed, kept_runs.wanted_spec(spec, law, candidate, n))
    asked = []

    def unread(_repo, _camp, _law, n, _kept=None):
        asked.append(int(n))
        return {"state": push_ladder.UNREAD, "campaign": home}

    monkeypatch.setattr(push_ladder, "read_at", unread)
    push_ladder.tick(repo, force=True)
    assert asked == [4096] and _queued(repo, camp, law) == {}, "a size not yet read buys nothing above it"

    refused = {"state": push_ladder.REFUSED, "campaign": home, "own": False, "words": "refused (1 of 3 seeds certified)"}
    monkeypatch.setattr(push_ladder, "read_at", lambda *_a, **_k: dict(refused))
    push_ladder.tick(repo, force=True)
    assert _queued(repo, camp, law) == {}, "no size above a refused one is bought"
    ended = focus.load(repo)["pushed_done"][-1]
    row = repo.conn.execute("SELECT state FROM campaign_candidates WHERE campaign_id=? AND candidate_id=?",
                            (camp, law)).fetchone()
    assert row["state"] == CandidateState.STOPPED.value, "the push's law does not stay running once its push ends"
    assert ended["law"] == law and ended["rule"] == push_ladder.REFUSED


def _a_campaign_the_mode_leaves_out(repo, state: dict, law: str, home: str) -> str:
    from graph_scale_dynamics.operations import focus, modes, push_ladder
    left_out = next(str(c["campaign_id"]) for c in repo.all_campaigns()
                    if modes.kind_of(c.get("spec")) == modes.ZONE and str(c.get("status") or "active") == "active")
    push_ladder._held(repo, left_out, law, focus._spec_of(repo, home, law))
    repo.conn.execute("UPDATE campaigns SET status='closed' WHERE campaign_id=?", (left_out,))
    mode = modes.keep(repo, state)
    assert mode["mode"] == modes.PUSH and left_out not in mode["campaigns"], (
        "a closed campaign is in no mode, its queued runs served by no worker")
    return left_out


def test_a_seed_only_queued_where_the_fleet_s_mode_serves_no_run_is_not_waited_for(pushed):
    from graph_scale_dynamics.operations import focus, kept_runs, modes, push_ladder
    repo, home, camp, law = pushed
    spec = repo.campaign(camp)["spec"]
    candidate = repo.candidate(law, camp)["spec"]
    state = focus.load(repo)
    left_out = _a_campaign_the_mode_leaves_out(repo, state, law, home)
    wanted = kept_runs.wanted_spec(spec, law, candidate, 64)
    stranded = [_ran(repo, left_out, law, 64, seed, wanted, status="queued") for seed in (0, 1, 2)]

    assert kept_runs.elsewhere(repo, camp, law, in_flight=True) == {}, (
        "three seeds queued where no worker may take them are no seeds of the push in flight")
    assert left_out not in modes.keep(repo, focus.load(repo))["campaigns"], "runs queued in a closed campaign wait on it"
    push_ladder.tick(repo, force=True)
    assert _queued(repo, camp, law) == {64: [0, 1, 2]}, "the push runs its own three seeds, the first it asks for"
    assert push_ladder.waits_of(focus.load(repo), law) is None, "and waits on nothing it cannot have"
    assert [repo.conn.execute("SELECT status FROM jobs WHERE job_id=?", (job,)).fetchone()["status"]
            for job in stranded] == ["queued"] * 3, "the stranded seeds are neither run twice nor cancelled"

    repo.conn.execute("UPDATE jobs SET status='leased' WHERE job_id=?", (stranded[1],))
    taken = kept_runs.elsewhere(repo, camp, law, in_flight=True)
    assert [(run["seed"], run["start"], run["status"]) for run in taken[64]] == [(1, "empty", "leased")], (
        "a seed a worker holds is in flight wherever it runs: the push counts it and lets its own copy go")


def test_the_push_says_whether_its_seeds_are_queued_or_running_and_where(pushed):
    from graph_scale_dynamics.operations import focus, kept_runs, push, push_ladder
    repo, home, camp, law = pushed
    spec = repo.campaign(camp)["spec"]
    candidate = repo.candidate(law, camp)["spec"]
    wanted = kept_runs.wanted_spec(spec, law, candidate, 64)
    for seed in (0, 1, 2):
        _ran(repo, home, law, 64, seed, wanted, status="queued")
    push_ladder.tick(repo, force=True)
    state = focus.load(repo)
    assert push_ladder.waits_of(state, law) == f"its 24 seeds at N=64 are queued in campaign {home}, none running yet", (
        "seeds no worker has taken are queued, never under way")
    listed = next(entry for entry in push.listing(state)["pushed"] if entry["law"] == law)
    assert listed["waits"] == push_ladder.waits_of(state, law) and listed["waits_since"] == push_ladder.waits_since(state, law)
    assert listed["waits_since"], "the list says since when it waits, so a wait that does not end is seen"

    repo.conn.execute("UPDATE jobs SET status='leased' WHERE campaign_id=? AND n=64 AND seed IN (0, 1)", (home,))
    push_ladder.tick(repo, force=True)
    assert push_ladder.waits_of(focus.load(repo), law) == "its seeds at N=64 are under way: 16 running, 8 queued"
    assert push_ladder.seeds_said({64: {"queued": 0, "leased": 3}}, [64], None, "at N=64") == (
        "its seeds at N=64 are under way: 3 running")
    assert push_ladder.seeds_said({64: {"queued": 1, "leased": 0}}, [64], None, "below N=256") == (
        "its 1 seed below N=256 is queued, none running yet")


def test_a_pushed_law_s_seeds_are_claimed_first_wherever_they_are_queued(pushed):
    from graph_scale_dynamics.operations import focus, kept_runs, modes, push_ladder
    from graph_scale_dynamics.services.worker import main as worker
    repo, home, camp, law = pushed
    spec = repo.campaign(camp)["spec"]
    candidate = repo.candidate(law, camp)["spec"]
    wanted = kept_runs.wanted_spec(spec, law, candidate, 64)
    for seed in (0, 1, 2):
        _ran(repo, home, law, 64, seed, wanted, status="queued")
    push_ladder.tick(repo, force=True)
    mode = modes.keep(repo, focus.load(repo))
    assert mode["mode"] == modes.PUSH and home in mode["campaigns"] and _queued(repo, camp, law) == {}, (
        "the push waits on its law's seeds queued in its home campaign and asks for none of its own")

    found = worker.pushed_seed_queued(repo, camp, law)
    assert found is not None and str(found["job_id"]).startswith(f"kept-{home}-64-") and found["campaign_id"] == home and found["n"] == 64, (
        "a seed the push waits on is the push's next seed, in whichever campaign it is queued")
    job = worker.claim_depth_for_owner(repo, "worker-of-the-test")
    assert job is not None and job["job_id"] == found["job_id"] and str(job["campaign_id"]) == home, (
        "and a worker takes it before any run of the blind draw")
    repo.conn.execute("UPDATE jobs SET next_attempt_utc='2999-01-01T00:00:00Z' WHERE campaign_id=? AND status='queued'",
                      (home,))
    assert worker.pushed_seed_queued(repo, camp, law) is None, "a seed told to wait for its twin is not taken early"


def test_a_longer_chain_the_decision_engine_bought_is_never_trimmed_as_a_seed(pushed):
    from graph_scale_dynamics.operations import kept_runs, push_ladder
    repo, home, camp, law = pushed
    spec = repo.campaign(camp)["spec"]
    candidate = repo.candidate(law, camp)["spec"]
    for seed in (0, 1, 2):
        _ran(repo, camp, law, 64, seed, kept_runs.wanted_spec(spec, law, candidate, 64))
    wanted = kept_runs.wanted_spec(spec, law, candidate, 64)
    longer = _ran(repo, camp, law, 64, 0, dict(wanted, execution=dict(wanted["execution"], sweeps_multiplier=8)),
                  status="queued")
    repo.conn.execute("UPDATE jobs SET stage='longer_n64_x8' WHERE campaign_id=? AND n=64 AND status='queued'", (camp,))
    assert push_ladder.trim(repo, camp, law) == 0, (
        "1071's rehearsal: three longer chains the engine bought at 16,384 were let go as seeds beyond the rung's")
    assert repo.conn.execute("SELECT status FROM jobs WHERE job_id=?", (longer,)).fetchone()["status"] == "queued"
