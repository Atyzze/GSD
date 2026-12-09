from __future__ import annotations

import json
from pathlib import Path

import pytest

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
    job_id = f"kept-{campaign}-{n}-{seed}-{spec['execution']['sweeps_multiplier']}"
    repo.insert_job(job_id=job_id, campaign_id=campaign, candidate_id=law, kind="simulate", stage=f"rung_n{n}", n=n,
                    seed=seed, spec=spec, priority=n)
    if status == "done":
        repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (job_id,))
        repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,worker,started_utc,finished_utc,exit_code,"
                          "peak_rss_bytes,wall_seconds,peak_edge_count) VALUES(?,?,?,?,?,?,?,?,?,?)",
                          (f"a-{job_id}", job_id, 1, "w", "2026-12-03T10:00:00Z", "2026-12-03T10:01:00Z", 0,
                           20_000 * n, n / 1000.0, 4 * n))
    return job_id


def _queued(repo, campaign: str, law: str) -> dict[int, list[int]]:
    out: dict[int, list[int]] = {}
    for row in repo.conn.execute("SELECT n, seed FROM jobs WHERE campaign_id=? AND candidate_id=? AND status='queued' "
                                 "ORDER BY n, seed", (campaign, law)).fetchall():
        out.setdefault(int(row["n"]), []).append(int(row["seed"]))
    return out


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
    assert {n: [s["seed"] for s in seeds] for n, seeds in kept.items()} == {64: [0, 1, 2], 256: [0, 1, 2],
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
    assert found[64]["done"] == 3 and found[64]["kept"] == 3 and found[4096]["done"] == 3


def test_a_seed_pressed_by_the_operator_is_never_trimmed_from_a_push(pushed):
    from graph_scale_dynamics.operations import kept_runs, push_ladder
    repo, home, camp, law = pushed
    spec = repo.campaign(camp)["spec"]
    candidate = repo.candidate(law, camp)["spec"]
    for seed in (0, 1, 2):
        _ran(repo, camp, law, 64, seed, kept_runs.wanted_spec(spec, law, candidate, 64))
    pressed = _ran(repo, camp, law, 64, 3, dict(kept_runs.wanted_spec(spec, law, candidate, 64)), status="queued")
    repo.conn.execute("UPDATE jobs SET requested_by=? WHERE job_id=?",
                      (f"more seeds, {push_ladder.PRESSED}", pressed))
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
    assert [(s["seed"], s["status"]) for s in taken[16384]] == [(0, "queued"), (1, "leased")]
    assert 16384 not in kept_runs.elsewhere(repo, camp, law), "a reading counts only what has run"

    push_ladder.tick(repo, force=True)
    assert repo.conn.execute("SELECT status FROM jobs WHERE job_id=?", (mine,)).fetchone()["status"] == "cancelled", (
        "the push lets its own queued copy go when the same seed is queued elsewhere")
    assert _queued(repo, camp, law) == {16384: [2]}, "only the seed no campaign holds"
    found = push_ladder.rungs(repo, camp, law, kept=taken)
    assert (found[16384]["queued"], found[16384]["leased"], found[16384]["kept"]) == (2, 1, 2)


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
