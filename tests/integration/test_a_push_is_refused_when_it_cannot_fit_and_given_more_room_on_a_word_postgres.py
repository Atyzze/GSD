from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
LAW = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.31, "kind": "equilibrium", "locality": 0.357622,
                    "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30},
       "terms": [{"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}},
                 {"coeff": {"c0": -1.76001, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}
GIB = 1024 ** 3
HOST = 92 * GIB


def _ran(repo, campaign: str, law: str, n: int, peak_bytes: int) -> None:
    job_id = f"ran-{law[:10]}-{n}"
    repo.insert_job(job_id=job_id, campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=n,
                    seed=0, spec={}, priority=100_000_000 + n)
    repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (job_id,))
    repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,worker,started_utc,finished_utc,exit_code,"
                      "peak_rss_bytes,wall_seconds,peak_edge_count) VALUES(?,?,?,?,?,?,?,?,?,?)",
                      (f"a-{job_id}", job_id, 1, "w", "2026-11-27T10:00:00Z", "2026-11-27T10:01:00Z", 0,
                       int(peak_bytes), n / 1000.0, 4 * n))


@pytest.fixture
def folder(isolated_postgres_schema, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, study_map
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling import memory as M
    from graph_scale_dynamics.scheduling import worker_count
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    SD.start(repo, SD.design_for(ROOT, "178"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    blind = sorted((str(c["campaign_id"]) for c in repo.all_campaigns()
                    if c["spec"]["study_design"]["kind"] == "blind"), key=int)
    law = study_map._insert(repo, blind[5], LAW)
    other = study_map._insert(repo, blind[0], dict(LAW, dynamics=dict(LAW["dynamics"], beta=0.41)))
    repo.set_flag(worker_count.MOST_FLAG, "32")
    repo.set_flag(worker_count.FLAG, "16")
    monkeypatch.delenv("GSD_HOST_MEMORY_FLOOR_BYTES", raising=False)
    monkeypatch.setattr(M, "memory_pressure_snapshot", lambda: {"available": False})
    monkeypatch.setattr(M, "system_memory", lambda: M.MemorySnapshot(total=HOST, available=88 * GIB))
    monkeypatch.setattr(M, "recent_launch_reservations", lambda conn, **kw: {"bytes": 0, "count": 0, "readable": True})
    _ran(repo, blind[5], law, 262_144, int(4.5 * GIB))
    _ran(repo, blind[5], law, 1_048_576, 16 * GIB)
    focus.step(repo, force=True)
    yield repo, focus, {"pushed": blind[5], "blind": blind[0]}, {"pushed": law, "blind": other}
    repo.close()


def test_a_push_past_its_room_is_refused_and_starts_when_a_reserve_is_given_to_it(folder):
    from graph_scale_dynamics.operations import law_place, modes, push, push_ladder, push_reach
    from graph_scale_dynamics.scheduling import memory as M
    from graph_scale_dynamics.scheduling import memory_hold
    from graph_scale_dynamics.services.api import focus_route
    repo, focus, camps, laws = folder
    law, camp = laws["pushed"], camps["pushed"]
    ask = {"do": "push_to", "law": law, "campaign": camp, "n": 4_194_304}
    with pytest.raises(ValueError) as refused:
        focus_route.act(repo, dict(ask))
    said = str(refused.value)
    assert said.startswith("N=4,194,304 is not started: one seed would need about 70.4 GiB") and "68.0 GiB" in said
    assert "It fits with the scouts' reserve given to the push (78.0 GiB)" in said
    assert push.laws(focus.load(repo)) == [] and (modes.here(repo) or {}).get("mode") != modes.PUSH, (
        "a refused push joins no list and changes nothing")
    read = law_place.reading(repo, focus.load(repo), law, camp)["reach"]
    assert read["rooms"] == {"both": 68 * GIB, "scouts": 78 * GIB, "none": 88 * GIB} and read["level"] == "both"
    assert read["breaks"]["n"] == 4_194_304 and read["breaks"]["fits"] == "scouts"
    assert read["host"]["reserve_bytes"] == 10 * GIB and read["host"]["quarter_bytes"] == 23 * GIB

    done = focus_route.act(repo, dict(ask, room="scouts"))
    assert done["ok"] and done["room"] == "scouts" and done["to"] == 4_194_304
    state = focus.load(repo)
    assert push_reach.level_of(state, law) == "scouts" and modes.here(repo)["room"] == "scouts"
    assert "with the scouts' reserve given to the push" in modes.here(repo)["why"]
    assert push_ladder.room_of(repo, state, law) == 78 * GIB and push_ladder.room_of(repo, state, law, False) == 68 * GIB
    assert M.floor_given(repo.conn) is False and memory_hold.reach(repo.conn)["floor_bytes"] == 10 * GIB
    assert law_place.reading(repo, state, law, camp)["push"]["room"] == "scouts"
    assert any(e.get("pushed_to") and e.get("room") == "scouts" for e in state["events"])

    with pytest.raises(ValueError, match="only when its warning is confirmed"):
        focus_route.act(repo, dict(ask, room="none"))
    assert modes.here(repo)["room"] == "scouts", "an override not confirmed changes nothing"
    done = focus_route.act(repo, dict(ask, room="none", warned=True))
    state = focus.load(repo)
    assert done["room"] == "none" and modes.here(repo)["room"] == "none"
    assert M.floor_given(repo.conn) is True, "while that push leads, admission keeps no floor"
    assert memory_hold.reach(repo.conn)["floor_bytes"] == 0 and push_ladder.room_of(repo, state, law) == 88 * GIB
    assert push_reach.now(repo, "none")["host"]["reserve_bytes"] == 10 * GIB, "the reserves are still named at their size"

    done = focus_route.act(repo, {"do": "push_to", "law": law, "campaign": camp, "n": 1_048_576})
    state = focus.load(repo)
    assert done["room"] == "both" and "room" not in next(e for e in push.entries(state) if e["law"] == law)
    assert modes.here(repo)["room"] == "both" and M.floor_given(repo.conn) is False, (
        "pushed again without a word, both reserves are kept again")
    focus_route.act(repo, {"do": "unpush", "law": law, "campaign": camp})
    assert M.floor_given(repo.conn) is False and (modes.here(repo) or {}).get("mode") != modes.PUSH
    with pytest.raises(ValueError, match="a push keeps one of"):
        focus_route.act(repo, dict(ask, room="everything"))


def test_a_pushed_seed_is_admitted_at_what_it_asked_and_a_seed_of_the_survey_at_a_quarter_as_before(folder, monkeypatch):
    from graph_scale_dynamics.operations import modes, push_ladder
    from graph_scale_dynamics.services.api import focus_route
    from graph_scale_dynamics.services.worker import main as W
    repo, focus, camps, laws = folder
    law, camp = laws["pushed"], camps["pushed"]
    focus_route.act(repo, {"do": "push_to", "law": law, "campaign": camp, "n": 4_194_304, "room": "scouts"})
    push_ladder.tick(repo, force=True)
    pushed = str(focus.load(repo)["campaigns"][push_ladder.PUSH])
    asks = {"bytes": 30 * GIB}
    monkeypatch.setattr(push_ladder, "pushed_ask", lambda repo, campaign_id, law, n, job_id=None: asks["bytes"])
    job = W.claim_simulation_for_owner(repo, "executor-0-1")
    assert job["campaign_id"] == pushed and job["pushed"] is True
    assert job["memory_reservation_bytes"] == 30 * GIB and job["memory_ceiling_bytes"] == 30 * GIB, (
        "a pushed seed that asks more than a quarter of the host is admitted at its ask, and may hold it")
    held = repo.conn.execute("SELECT memory_reservation_bytes FROM jobs WHERE job_id=?", (job["job_id"],)).fetchone()
    assert int(held["memory_reservation_bytes"]) == 30 * GIB
    assert W.process_stop_bytes(job["spec"], int(job["n"]), job["memory_reservation_bytes"],
                                ceiling_bytes=job["memory_ceiling_bytes"]) == (30 * GIB, "ceiling")
    asks["bytes"] = 5 * GIB
    small = W.claim_simulation_for_owner(repo, "executor-1-1")
    assert small["memory_reservation_bytes"] == 5 * GIB and small["memory_ceiling_bytes"] == 23 * GIB, (
        "a pushed seed that asks less keeps the ceiling every seed has")
    asks["bytes"] = 85 * GIB
    wide = W.claim_simulation_for_owner(repo, "executor-2-1")
    assert wide is None, "past the push's room a seed is not admitted beside the two that hold 35 GiB"
    assert push_ladder.claim_ceiling(repo, {"pushed": True, "candidate_id": law}, 85 * GIB, 23 * GIB) == 78 * GIB
    assert push_ladder.claim_ceiling(repo, {"pushed": True, "candidate_id": "another"}, 85 * GIB, 23 * GIB) == 68 * GIB, (
        "a law pushed beside the first keeps both reserves")
    assert push_ladder.claim_ceiling(repo, {"pushed": False, "candidate_id": law}, 85 * GIB, 23 * GIB) == 23 * GIB
    assert push_ladder.claim_ceiling(repo, {"pushed": True, "candidate_id": law}, 85 * GIB, None) is None

    focus_route.act(repo, {"do": "unpush", "law": law, "campaign": camp})
    assert (modes.here(repo) or {}).get("mode") != modes.PUSH
    repo.conn.execute("UPDATE jobs SET status='done' WHERE status IN ('leased','queued')")
    repo.insert_job(job_id="survey-seed", campaign_id=camps["blind"], candidate_id=laws["blind"], kind="simulate",
                    stage="base", n=64, seed=0, spec={}, priority=100_000_064)
    monkeypatch.setattr(W, "predicted_claim_peak_bytes", lambda conn, **kw: 30 * GIB)
    survey = W.claim_simulation_for_owner(repo, "executor-3-1")
    assert survey["job_id"] == "survey-seed" and survey["memory_reservation_bytes"] == 23 * GIB, (
        "a seed no push asked for reserves the quarter and runs, as it did")
    assert "memory_ceiling_bytes" not in survey


def test_with_no_reserve_kept_a_seed_is_admitted_into_the_floor_and_with_one_kept_it_is_held_to_its_room(folder, monkeypatch):
    from graph_scale_dynamics.operations import push_ladder
    from graph_scale_dynamics.scheduling import memory as M
    from graph_scale_dynamics.services.api import focus_route
    from graph_scale_dynamics.services.worker import main as W
    repo, focus, camps, laws = folder
    law, camp = laws["pushed"], camps["pushed"]
    ask = {"do": "push_to", "law": law, "campaign": camp, "n": 4_194_304}
    focus_route.act(repo, dict(ask, room="scouts"))
    push_ladder.tick(repo, force=True)
    monkeypatch.setattr(push_ladder, "pushed_ask", lambda repo, campaign_id, law, n, job_id=None: 85 * GIB)
    held = W.claim_simulation_for_owner(repo, "executor-0-1")
    assert held["memory_reservation_bytes"] == 78 * GIB == held["memory_ceiling_bytes"], (
        "with the system's reserve kept, a seed asking 85 GiB is held to the 78 GiB the push may use")
    repo.conn.execute("UPDATE jobs SET status='done', memory_reservation_bytes=0 WHERE job_id=?", (held["job_id"],))
    assert M.admission_headroom(repo.conn, no_floor=M.floor_given(repo.conn))["headroom_bytes"] == 78 * GIB

    focus_route.act(repo, dict(ask, room="none", warned=True))
    assert M.admission_headroom(repo.conn, no_floor=M.floor_given(repo.conn))["headroom_bytes"] == 88 * GIB
    whole = W.claim_simulation_for_owner(repo, "executor-1-1")
    assert whole["memory_reservation_bytes"] == 85 * GIB == whole["memory_ceiling_bytes"], (
        "with no reserve kept the same seed is admitted at what it asked, inside the floor")
    verdict = M.admit_recorded_claim(repo.conn, kind="simulation", reservation_bytes=85 * GIB, budget_bytes=90 * GIB,
                                     job_id="none", owner="none", lease_generation=1, reserved_bytes=0)
    assert verdict["refusal"] == "permanent_over_budget", (
        "the same claim with the floor kept is larger than the host less its floor, as it was")
