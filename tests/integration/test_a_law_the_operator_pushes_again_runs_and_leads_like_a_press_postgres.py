from __future__ import annotations

import pytest

from tests.integration.test_a_press_runs_first_and_makes_room_within_seconds_postgres import _pressed, _running
from tests.integration.test_the_fleet_runs_one_mode_at_a_time_and_the_push_its_own_ladder_postgres import (_finish, _job,
                                                                                                           folder)

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")
__all__ = ["folder"]


def _climb_to(repo, push_ladder, camp: str, law: str, n: int) -> None:
    for _ in range(12):
        push_ladder.tick(repo, force=True)
        found = push_ladder.rungs(repo, camp, law)
        if found and max(found) >= n and not found[max(found)]["queued"]:
            return
        if found:
            _finish(repo, camp, law, max(found))
    raise AssertionError(push_ladder.rungs(repo, camp, law))


def _state_in(repo, camp: str, law: str) -> str:
    return str(repo.conn.execute("SELECT state FROM campaign_candidates WHERE campaign_id=? AND candidate_id=?",
                                 (camp, law)).fetchone()["state"])


def _only_empty(repo, camp: str) -> None:
    repo.conn.execute("UPDATE jobs SET status='cancelled' WHERE campaign_id=? AND status='queued' AND start<>'empty'", (camp,))


def test_a_law_whose_push_ended_and_is_pushed_again_has_its_new_seeds_taken(folder):
    from graph_scale_dynamics.operations import push, push_ladder
    from graph_scale_dynamics.services.api import focus_route
    repo, W, focus, camps, laws = folder
    focus.step(repo, force=True)
    focus_route.act(repo, {"do": "push_to", "law": laws["pushed"], "campaign": camps["pushed"], "n": 16384})
    camp = str(focus.load(repo)["campaigns"][push_ladder.PUSH])
    _climb_to(repo, push_ladder, camp, laws["pushed"], 16384)
    push_ladder.tick(repo, force=True)
    state = focus.load(repo)
    assert laws["pushed"] not in push.laws(state), "its push ended at its ceiling, N=16,384"
    assert _state_in(repo, camp, laws["pushed"]) == "DONE", "and the push wrote it done in its own campaign"

    focus_route.act(repo, {"do": "push_to", "law": laws["pushed"], "campaign": camps["pushed"], "n": 65536})
    push_ladder.tick(repo, force=True)
    assert _state_in(repo, camp, laws["pushed"]) == "EXTENDING", "pushed again, its ladder in the push's campaign reopens"
    queued = repo.conn.execute("SELECT job_id FROM jobs WHERE campaign_id=? AND candidate_id=? AND n=65536 "
                               "AND status='queued'", (camp, laws["pushed"])).fetchall()
    assert len(queued) == 24, "three seeds of the next size from each of the eight starts"
    taken = W.claim_simulation_for_owner(repo, "executor-0-1")
    assert taken is not None and taken["campaign_id"] == camp and int(taken["n"]) == 65536, (
        "192's S192-C4-G7027 stood 9 h 12 min with three such seeds queued and none taken: the law was done there")


def test_a_second_push_s_seeds_queued_while_the_law_stood_done_are_taken_once_the_push_steps(folder):
    from graph_scale_dynamics.operations import push_ladder
    from graph_scale_dynamics.services.api import focus_route
    repo, W, focus, camps, laws = folder
    focus.step(repo, force=True)
    focus_route.act(repo, {"do": "push_to", "law": laws["pushed"], "campaign": camps["pushed"], "n": 16384})
    camp = str(focus.load(repo)["campaigns"][push_ladder.PUSH])
    _climb_to(repo, push_ladder, camp, laws["pushed"], 16384)
    push_ladder.tick(repo, force=True)
    stuck = _job(repo, camp, laws["pushed"], 65536, seed=1)
    assert W.claim_simulation_for_owner(repo, "executor-0-1") is None, "1067: a seed of a law done there waits forever"
    focus_route.act(repo, {"do": "push_to", "law": laws["pushed"], "campaign": camps["pushed"], "n": 65536})
    push_ladder.tick(repo, force=True)
    taken = W.claim_simulation_for_owner(repo, "executor-0-1")
    assert taken is not None and taken["job_id"] == stuck, "1068: the folder's stuck seeds start once the push steps"


def test_only_what_the_push_ended_reopens_and_a_stop_only_on_the_operator_s_own_push(folder):
    from graph_scale_dynamics.domain.model import CandidateState
    from graph_scale_dynamics.operations import push_ladder
    repo, _W, focus, camps, laws = folder
    focus.step(repo, force=True)
    camp = str(push_ladder.campaign(repo, focus.load(repo)))
    spec = focus._spec_of(repo, camps["pushed"], laws["pushed"])
    push_ladder._held(repo, camp, laws["pushed"], spec)
    repo.set_candidate_state(laws["pushed"], CandidateState.PARKED.value, "decision engine: starts_alike", camp)
    push_ladder._held(repo, camp, laws["pushed"], spec, operator=True)
    assert _state_in(repo, camp, laws["pushed"]) == "PARKED", "a state the push did not write is not the push's to undo"
    repo.set_candidate_state(laws["pushed"], CandidateState.STOPPED.value, "decision engine: the push: refused", camp)
    push_ladder._held(repo, camp, laws["pushed"], spec)
    assert _state_in(repo, camp, laws["pushed"]) == "STOPPED", (
        "a refusal is never cleared by a push the folder makes (a scout, a surprise one size deeper)")
    push_ladder._held(repo, camp, laws["pushed"], spec, operator=True)
    assert _state_in(repo, camp, laws["pushed"]) == "EXTENDING", "the operator's own push asks for it again"


def test_a_law_the_operator_pushed_makes_room_within_seconds_and_a_scout_s_push_does_not(folder):
    from graph_scale_dynamics.operations import modes, push, push_ladder
    from graph_scale_dynamics.scheduling import pressed, worker_count
    from graph_scale_dynamics.services.api import focus_route
    repo, _W, focus, camps, laws = folder
    focus.step(repo, force=True)
    focus_route.act(repo, {"do": "push", "law": laws["pushed"], "campaign": camps["pushed"]})
    push_ladder.tick(repo, force=True)
    camp = str(focus.load(repo)["campaigns"][push_ladder.PUSH])
    mode = modes.here(repo)
    assert mode["pressed"]["law"] == laws["pushed"] and mode["pressed"]["at_once"] == 16
    assert "pushed by the operator" in mode["why"]
    repo.set_flag(worker_count.FLAG, "4")
    zone = str(focus.load(repo)["campaigns"][focus.NEIGHBOURS])
    from graph_scale_dynamics.operations import study_map
    from tests.integration.test_the_fleet_runs_one_mode_at_a_time_and_the_push_its_own_ladder_postgres import _law
    neighbour = study_map._insert(repo, zone, _law(0.2))
    oldest = _running(repo, _job(repo, camps["blind"], laws["blind"], 64, seed=1), "2026-12-03T10:00:00Z")
    blind = _running(repo, _job(repo, camps["focus"], laws["focus"], 256, seed=1), "2026-12-03T10:03:00Z")
    the_zone = _running(repo, _job(repo, zone, neighbour, 1024, seed=1), "2026-12-03T10:06:00Z")
    _only_empty(repo, camp)
    first = repo.conn.execute("SELECT job_id FROM jobs WHERE campaign_id=? AND status='queued' ORDER BY seed LIMIT 1",
                              (camp,)).fetchone()["job_id"]
    own = _running(repo, first, "2026-12-03T10:09:00Z")
    repo.conn.execute("UPDATE jobs SET created_utc='2026-12-03T10:00:00Z' WHERE campaign_id=?", (camp,))
    assert len(pressed.pushed_waiting(repo, older_than=pressed.WAIT_SECONDS)) == 2, "three are asked for, one runs"
    reasons = {job["job_id"]: pressed.room_reason(repo, job) for job in (oldest, blind, the_zone, own)}
    assert reasons[the_zone["job_id"]] == reasons[blind["job_id"]] == pressed.YIELD_REASON, (
        "two seeds wait and no worker is free: the two newest runs of other work give their slots, the zone's among "
        "them, as a press makes room")
    assert reasons[oldest["job_id"]] is None and reasons[own["job_id"]] is None, "the oldest goes on, the push's own run too"

    state = focus.load(repo)
    entry = next(e for e in state[push.KEY] if e["law"] == laws["pushed"])
    entry["by"] = "a scout whose words hold at N=16,384"
    focus.save(repo, state)
    modes.keep(repo, focus.load(repo))
    assert modes.here(repo)["pressed"] is None
    assert pressed.pushed_waiting(repo) == [] and pressed.room_reason(repo, blind) is None, (
        "a push the folder made waits for a free worker, as before")


def test_more_seeds_at_a_size_the_push_ran_go_to_the_push_s_campaign_and_are_not_refused(folder):
    from graph_scale_dynamics.operations import push, push_ladder
    from graph_scale_dynamics.services.api import focus_route
    repo, _W, focus, camps, laws = folder
    focus.step(repo, force=True)
    focus_route.act(repo, {"do": "push_to", "law": laws["pushed"], "campaign": camps["pushed"], "n": 16384})
    camp = str(focus.load(repo)["campaigns"][push_ladder.PUSH])
    _climb_to(repo, push_ladder, camp, laws["pushed"], 16384)
    push_ladder.tick(repo, force=True)
    repo.conn.execute("UPDATE campaign_candidates SET state='DONE', state_reason='decision engine: ladder_complete' "
                      "WHERE campaign_id=? AND candidate_id=?", (camps["pushed"], laws["pushed"]))
    state = focus.load(repo)
    assert push.press_refusal(repo, state, laws["pushed"], camps["pushed"], 16384) is None, (
        "the screenshot's line: more seeds at a size the push ran are the push's, never refused for the law's home")
    assert push.press_campaign(repo, state, laws["pushed"], camps["pushed"], 16384) == camp
    assert _state_in(repo, camp, laws["pushed"]) == "EXTENDING", "and the push's campaign takes them, reopened"
    _pressed(repo, camp, laws["pushed"], 16384, 9)


def test_a_twin_the_operator_s_push_counts_makes_room_and_a_seed_the_memory_hold_waits_for_asks_no_more(folder):
    import json
    import time

    from graph_scale_dynamics.operations import modes, push_ladder
    from graph_scale_dynamics.scheduling import memory_hold, pressed
    from graph_scale_dynamics.services.api import focus_route
    repo, _W, focus, camps, laws = folder
    focus.step(repo, force=True)
    focus_route.act(repo, {"do": "push", "law": laws["pushed"], "campaign": camps["pushed"]})
    push_ladder.tick(repo, force=True)
    camp = str(focus.load(repo)["campaigns"][push_ladder.PUSH])
    _only_empty(repo, camp)
    queued = [r["job_id"] for r in repo.conn.execute(
        "SELECT job_id FROM jobs WHERE campaign_id=? AND status='queued' ORDER BY seed", (camp,)).fetchall()]
    repo.conn.execute("UPDATE jobs SET status='cancelled' WHERE job_id=?", (queued[2],))
    state = focus.load(repo)
    twin = _job(repo, camps["pushed"], laws["pushed"], 64, seed=99)
    state[push_ladder.NOW]["twins"] = [twin]
    focus.save(repo, state)
    modes.keep(repo, focus.load(repo))
    repo.conn.execute("UPDATE jobs SET created_utc='2026-12-03T10:00:00Z' WHERE candidate_id=?", (laws["pushed"],))
    asked = {row["job_id"] for row in pressed.pushed_waiting(repo, older_than=pressed.WAIT_SECONDS)}
    assert twin in asked, "a seed the push counts from its law's home campaign is asked for as its own are"
    hold = {"contract": memory_hold.MEMORY_HOLD_CONTRACT, "state": "holding", "job_id": queued[0],
            "campaign_id": camp, "n": 64, "requested_bytes": 9 * 1024 ** 3, "until_epoch": time.time() + 600}
    repo.conn.execute("INSERT INTO control(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                      (memory_hold.HOLD_KEY, json.dumps(hold)))
    assert pressed.pushed_waiting(repo, older_than=pressed.WAIT_SECONDS) == [], (
        "the memory hold waits for one of its seeds: a slot would not run it, so no run is stopped for it")
    said = push_ladder.memory_wait(repo, laws["pushed"], "its 3 seeds at N=64 are queued, none running yet")
    assert said.endswith("one waits for memory, asking 9.0 GiB, the smaller runs admitted after it")


def test_a_push_the_folder_makes_of_a_law_the_push_stopped_ends_at_once_and_queues_nothing(folder):
    from graph_scale_dynamics.domain.model import CandidateState
    from graph_scale_dynamics.operations import push, push_ladder
    repo, _W, focus, camps, laws = folder
    focus.step(repo, force=True)
    state = focus.load(repo)
    camp = str(push_ladder.campaign(repo, state))
    push_ladder._held(repo, camp, laws["pushed"], focus._spec_of(repo, camps["pushed"], laws["pushed"]))
    repo.set_candidate_state(laws["pushed"], CandidateState.STOPPED.value, "decision engine: the push: refused", camp)
    push.add(state, laws["pushed"], camps["pushed"], "pushed", by="zone Z1", first=True)
    focus.save(repo, state)
    push_ladder.tick(repo, force=True)
    state = focus.load(repo)
    assert laws["pushed"] not in push.laws(state), "a zone's push of a law the push refused ends at once"
    assert _state_in(repo, camp, laws["pushed"]) == "STOPPED", "the refusal stands"
    assert not repo.conn.execute("SELECT 1 FROM jobs WHERE campaign_id=? AND candidate_id=? AND status='queued'",
                                 (camp, laws["pushed"])).fetchall(), "no seed queued that no worker could take"
    said = state["events"][-1]["why"] if "why" in state["events"][-1] else next(
        e["why"] for e in reversed(state["events"]) if "why" in e)
    assert "only the operator's own push asks for it again" in said
