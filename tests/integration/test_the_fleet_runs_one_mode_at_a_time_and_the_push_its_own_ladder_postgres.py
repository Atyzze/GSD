from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
H12 = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.188203, "kind": "equilibrium", "locality": 0.357622,
                    "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30},
       "terms": [{"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}},
                 {"coeff": {"c0": -0.0113247, "scale": "one"}, "op": "degree_neighbor_gradient", "params": {}},
                 {"coeff": {"c0": -1.76001, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}
G = 10 ** 9


def _law(beta: float) -> dict:
    return dict(H12, dynamics=dict(H12["dynamics"], beta=beta))


def _job(repo, campaign: str, law: str, n: int, seed: int = 0) -> str:
    job_id = f"mode-{campaign}-{law[:10]}-{n}-{seed}"
    repo.insert_job(job_id=job_id, campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=n,
                    seed=seed, spec={}, priority=100_000_000 + n)
    return job_id


def _finish(repo, campaign: str, law: str, n: int, *, per_node: int = 20_000) -> int:
    rows = repo.conn.execute("SELECT job_id FROM jobs WHERE campaign_id=? AND candidate_id=? AND n=? AND "
                             "status='queued'", (campaign, law, n)).fetchall()
    for row in rows:
        repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (row["job_id"],))
        repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,worker,started_utc,finished_utc,exit_code,"
                          "peak_rss_bytes,wall_seconds,peak_edge_count) VALUES(?,?,?,?,?,?,?,?,?,?)",
                          (f"a-{row['job_id']}", row["job_id"], 1, "w", "2026-11-27T10:00:00Z", "2026-11-27T10:01:00Z",
                           0, per_node * n, n / 1000.0, 4 * n))
    return len(rows)


@pytest.fixture
def folder(isolated_postgres_schema, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, push_ladder, study_map
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling import memory as M
    from graph_scale_dynamics.scheduling import worker_count
    from graph_scale_dynamics.services.worker import main as W
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    SD.start(repo, SD.design_for(ROOT, "178"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    blind = sorted((str(c["campaign_id"]) for c in repo.all_campaigns()
                    if c["spec"]["study_design"]["kind"] == "blind"), key=int)
    laws = {"blind": study_map._insert(repo, blind[0], _law(0.41)), "focus": study_map._insert(repo, blind[2], _law(0.19)),
            "pushed": study_map._insert(repo, blind[5], _law(0.31))}
    repo.set_flag(worker_count.MOST_FLAG, "32")
    repo.set_flag(worker_count.FLAG, "16")
    monkeypatch.setattr(push_ladder, "reach", lambda repo: 10 * G)
    monkeypatch.setattr(push_ladder, "asked", lambda repo, campaign_id, law, n: None)
    monkeypatch.setattr(push_ladder, "read_at", lambda *_a, **_k: {"state": push_ladder.READ})
    monkeypatch.setattr(M, "memory_pressure_snapshot", lambda: {"available": False})
    monkeypatch.setattr(M, "system_memory", lambda: M.MemorySnapshot(total=98746621952, available=60 * G))
    monkeypatch.setattr(W, "predicted_claim_peak_bytes", lambda conn, **kw: G // 10)
    monkeypatch.setattr(W, "hard_process_limit_bytes", lambda spec, **kw: None)
    yield repo, W, focus, {"blind": blind[0], "focus": blind[2], "pushed": blind[5]}, laws
    repo.close()


def test_the_fleet_is_in_one_mode_at_a_time_and_the_push_runs_with_the_zone_beside_it(folder, monkeypatch):
    from graph_scale_dynamics.db.lane_yield import mode_yield_reason
    from graph_scale_dynamics.domain.model import MODE_YIELD_REASON
    from graph_scale_dynamics.operations import modes, push_ladder
    from graph_scale_dynamics.services.analyzer import main as A
    from graph_scale_dynamics.services.api import focus_route
    repo, W, focus, camps, laws = folder
    focus.step(repo, force=True)
    state = focus.load(repo)
    zone = str(state["campaigns"][focus.NEIGHBOURS])
    mode = modes.here(repo)
    assert mode["mode"] == modes.BLIND and camps["blind"] in mode["campaigns"] and zone not in mode["campaigns"]
    from graph_scale_dynamics.operations import study_map
    neighbour = study_map._insert(repo, zone, _law(0.2))
    blind_job = _job(repo, camps["blind"], laws["blind"], 64)
    zone_job = _job(repo, zone, neighbour, 1024)
    assert W.claim_simulation_for_owner(repo, "executor-0-1")["job_id"] == blind_job, "blind: the blind ladder"
    assert W.claim_simulation_for_owner(repo, "executor-1-1") is None, "until the mode is read again"
    assert mode_yield_reason(repo, {"campaign_id": zone, "candidate_id": neighbour, "n": 1024}) == MODE_YIELD_REASON
    mode = modes.keep(repo, focus.load(repo))
    assert mode["mode"] == modes.BLIND and mode["campaigns"][0] == zone and zone not in (mode.get("first") or []), (
        "with no zone at work, a zone campaign with a run left queued is in the mode, before the blind ladder")
    assert "served before the blind ladder" in mode["why"]
    assert mode_yield_reason(repo, {"campaign_id": zone, "candidate_id": neighbour, "n": 1024}) is None
    left = W.claim_simulation_for_owner(repo, "executor-1-1")
    assert left["job_id"] == zone_job, "a run left queued in a zone campaign is served, never stranded"
    repo.release_job(left["job_id"], "executor-1-1", int(left["lease_generation"]))
    repo.conn.execute("UPDATE jobs SET next_attempt_utc=NULL WHERE job_id=?", (zone_job,))

    scored = [{"candidate_id": laws["focus"], "campaign": camps["focus"], "score": 1, "graph": 1, "label": "S178-C3-G1"}]
    monkeypatch.setattr(focus, "best", lambda repo, study, state=None: [dict(e) for e in scored])
    focus.step(repo, force=True)
    mode = modes.here(repo)
    assert mode["mode"] == modes.ZONE and "is in focus" in mode["why"] and zone in mode["first"]
    assert mode["beside"] == modes.BLIND and camps["blind"] in mode["campaigns"] and camps["blind"] not in mode["first"]
    assert mode_yield_reason(repo, {"campaign_id": camps["blind"], "candidate_id": laws["blind"], "n": 64}) is None, (
        "the blind run under way goes on while a worker is free: the zone leads, it does not bar (998)")
    blind_256 = _job(repo, camps["blind"], laws["blind"], 256)
    taken = [W.claim_simulation_for_owner(repo, f"executor-{i}-1")["job_id"] for i in (2, 3)]
    assert taken == [blind_256, zone_job], (
        "the blind ladder on what the zone leaves free, and a run queued before the focus began last, as every "
        "earlier law's leftover: 188 left 337 blind runs queued behind a zone with nothing to run, every worker idle")

    focus_route.act(repo, {"do": "push", "law": laws["pushed"], "campaign": camps["pushed"]})
    mode = modes.here(repo)
    state = focus.load(repo)
    pushed = str(state["campaigns"][push_ladder.PUSH])
    assert mode["mode"] == modes.PUSH and mode["campaigns"][0] == pushed and mode["laws"] == [laws["pushed"]]
    assert mode["beside"] == modes.ZONE and zone in mode["first"] and camps["blind"] in mode["campaigns"], (
        "the push first, the zone search beside it (903): a depth worker no longer pauses the fleet")
    assert mode["campaigns"].index(zone) < mode["campaigns"].index(camps["blind"]), "and the blind ladder after it"
    assert "runs beside it" in mode["why"]
    assert mode_yield_reason(repo, {"campaign_id": zone, "candidate_id": neighbour, "n": 1024}) is None, (
        "the zone's run under way goes on")
    assert mode_yield_reason(repo, {"campaign_id": camps["blind"], "candidate_id": laws["blind"], "n": 64}) is None
    push_ladder.tick(repo, force=True)
    queued = repo.conn.execute("SELECT n, COUNT(*) AS c FROM jobs WHERE campaign_id=? AND status='queued' GROUP BY n",
                               (pushed,)).fetchall()
    assert [(int(r["n"]), int(r["c"])) for r in queued] == [(64, 3)], "the ladder from 64, 3 seeds a rung (900)"
    blind_1024 = _job(repo, camps["blind"], laws["blind"], 1024)
    beside = _job(repo, zone, neighbour, 256, seed=1)
    taken = [W.claim_simulation_for_owner(repo, f"executor-{i}-2") for i in range(6)]
    assert all(job and job["campaign_id"] == pushed for job in taken[:3]), "the pushed law's three seeds first"
    assert taken[3]["job_id"] == beside and taken[4]["job_id"] == blind_1024 and taken[5] is None, (
        "then the zone's run on a free worker, then the blind ladder's: no queued run waits on an idle worker")
    probe = _job(repo, zone, neighbour, 4096, seed=9)
    repo.conn.execute("UPDATE jobs SET status='done', result_artifact='art-zone' WHERE job_id=?", (probe,))
    repo.conn.execute("INSERT INTO artifacts(artifact_hash,size_bytes,media_type,producer_job,meta_json,created_utc) "
                      "VALUES(?,?,?,?,?,?)", ("art-zone", 1, "application/octet-stream", probe, "{}",
                                              "2026-11-27T10:00:00Z"))
    repo.conn.execute("INSERT INTO analysis_queue(campaign_id,input_artifact,analysis_version,candidate_id,n,seed,"
                      "producer_job,priority,status,created_utc,updated_utc) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                      (zone, "art-zone", A.ANALYSIS_VERSION, neighbour, 4096, 9, probe, 100, "queued",
                       "2026-11-27T10:00:00Z", "2026-11-27T10:00:00Z"))
    assert A.claim_analysis_for_owner(repo, "analyzer-1")["result_artifact"] == "art-zone", (
        "the zone's probes read beside the push")

    focus_route.act(repo, {"do": "unpush", "law": laws["pushed"], "campaign": camps["pushed"]})
    assert modes.here(repo)["mode"] == modes.ZONE, "the list empty, the zone search has the fleet alone"


def test_a_pushed_law_climbs_its_own_ladder_on_every_worker_until_not_one_seed_fits(folder):
    from graph_scale_dynamics.operations import modes, push, push_ladder
    from graph_scale_dynamics.services.api import focus_route
    repo, _W, focus, camps, laws = folder
    focus.step(repo, force=True)
    focus_route.act(repo, {"do": "push", "law": laws["pushed"], "campaign": camps["pushed"]})
    pushed = str(focus.load(repo)["campaigns"][push_ladder.PUSH])
    seeds: dict[int, int] = {}
    seen = None
    for _ in range(40):
        push_ladder.tick(repo, force=True)
        state = focus.load(repo)
        if state["depth_now"] is None:
            break
        found = push_ladder.rungs(repo, pushed, laws["pushed"])
        top = max(found)
        seeds[top] = found[top]["seeds"]
        if top == 16384:
            seen = push_ladder.forecast(repo, pushed, laws["pushed"], now=0.0)
        _finish(repo, pushed, laws["pushed"], top)
    assert seeds == {64: 3, 256: 3, 1024: 3, 4096: 3, 16384: 3, 65536: 3, 262144: 3}, (
        "3 seeds a rung, as every law's ladder runs (900); as many at once as memory holds")
    done = focus.load(repo)["pushed_done"][-1]
    assert done["law"] == laws["pushed"] and done["at_n"] == 262144 and done["rule"] == "memory"
    assert push.laws(focus.load(repo)) == [] and modes.here(repo)["mode"] != modes.PUSH, (
        "the law reached its limit: it leaves the list and the fleet goes back")
    assert any(e.get("push_ended") and "not one seed of N=1,048,576 fits" in e["why"]
               for e in focus.load(repo)["events"])

    marks, rows = seen["marks"], {r["n"]: r for r in seen["rungs"]}
    assert rows[64]["state"] == "done" and rows[16384]["state"] == "running" and rows[65536]["state"] == "ahead"
    assert marks["fewer"]["n"] == 262144 and marks["fewer"]["at_once"] == 1, (
        "the first break: fewer at once than its 3 seeds, where memory binds")
    assert marks["two_passes"]["n"] == 262144 and marks["one_worker"]["n"] == 262144
    assert rows[262144]["seeds"] == 3 and rows[262144]["passes"] == 3 and rows[262144]["at_once"] == 1
    assert seen["limit"]["n"] == 1048576 and seen["end"]["n"] == 262144 and seen["end"]["hours"] > 0
    assert rows[65536]["hours"] == pytest.approx(rows[65536]["seconds"] / 3600, abs=1e-3), "three at once: one pass"
    assert rows[64]["at_once"] == 3 and rows[64]["passes"] == 1 and rows[64]["starts_utc"] and rows[64]["hours"] >= 0, (
        "a rung done says how many of its seeds ran at once, its passes and when it ran")
    assert rows[262144]["hours"] == pytest.approx(3 * rows[262144]["seconds"] / 3600, abs=1e-3), "three passes"
    spec = repo.campaign(pushed)["spec"]
    assert push_ladder.is_push(spec) and spec["ladder"][0] == 64
