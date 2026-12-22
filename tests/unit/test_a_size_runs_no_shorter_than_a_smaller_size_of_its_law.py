from __future__ import annotations

import json
from pathlib import Path

import pytest

from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
from graph_scale_dynamics.scheduling import run_length_floor as F
from graph_scale_dynamics.scheduling.job_creation import one_shot_policy

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = ROOT / "graph_scale_dynamics" / "resources" / "configs"


@pytest.fixture(scope="module")
def law():
    return json.loads((CONFIGS / "candidate_sparse_anchor.json").read_text())


@pytest.fixture(scope="module")
def policy():
    campaign = json.loads((ROOT / "tests/fixtures/campaign_5rung_sparse_survey.json").read_text())
    return dict(one_shot_policy(campaign), mean_degree_cap=16.0)


def test_a_run_the_certificate_passes_below_its_floor_doubles_until_it_reaches_it(law, policy):
    free = run_one_shot(law, 64, 1, one_shot=policy, initial_multiplier=4, record_points=120)
    assert free["rung_terminal"]["reason"] == "completed" and "floor" not in free["rung_terminal"]
    ended = int(free["rung_terminal"]["final_multiplier"])
    floored = run_one_shot(law, 64, 1, one_shot=F.floored(policy, 4 * ended), initial_multiplier=4, record_points=120)
    terminal = floored["rung_terminal"]
    assert terminal["reason"] in ("completed", "frozen") and terminal["floor"] == 4 * ended
    if terminal["reason"] == "completed":
        assert int(terminal["final_multiplier"]) >= 4 * ended and terminal["under_its_floor"] is False, (
            "a run its certificate passed runs on until its multiplier reaches the most a smaller size reached")
    assert len(floored["sampling_checkpoints"]) > len(free["sampling_checkpoints"])


def test_with_no_floor_the_run_is_the_run_it_was(law, policy):
    a = run_one_shot(law, 64, 1, one_shot=policy, initial_multiplier=4, record_points=120)
    b = run_one_shot(law, 64, 1, one_shot=F.floored(policy, None), initial_multiplier=4, record_points=120)
    assert a["rung_terminal"]["final_multiplier"] == b["rung_terminal"]["final_multiplier"]
    shape = lambda run: [(row["multiplier"], row["cumulative_sweeps"], row["passed"], row["effective_samples"])
                         for row in run["sampling_checkpoints"]]
    assert shape(a) == shape(b), "every chunk the same, but for its clock"


def test_a_run_asks_its_floor_where_its_certificate_passes_and_doubles_until_it_reaches_it(law, policy):
    free = run_one_shot(law, 64, 1, one_shot=policy, initial_multiplier=4, record_points=120)
    ended = int(free["rung_terminal"]["final_multiplier"])
    asked = []

    def floor_now():
        asked.append(1)
        return {"floor": 4 * ended, "waiting": 0}
    read = run_one_shot(law, 64, 1, one_shot=policy, initial_multiplier=4, record_points=120, floor_now=floor_now)
    terminal = read["rung_terminal"]
    assert asked, "the floor is asked where the run would end, not when its job was made"
    assert terminal["floor"] == 4 * ended and terminal["floor_read"]["last"]["floor"] == 4 * ended
    if terminal["reason"] == "completed":
        assert int(terminal["final_multiplier"]) >= 4 * ended and terminal["under_its_floor"] is False


def test_a_run_that_reaches_its_ceiling_on_a_pass_asks_its_floor_and_runs_on_to_it(law, policy):
    capped = dict(policy, required_consecutive_passes=99)
    free = run_one_shot(law, 64, 1, one_shot=capped, initial_multiplier=4, record_points=120)
    ceiling = int(free["rung_terminal"]["final_multiplier"])
    assert free["rung_terminal"]["reason"] == "completed" and free["rung_terminal"]["passes_in_a_row"] < 99, (
        "a run whose last chunk passes at its ceiling ends there, short of the passes it would need")
    asked = []

    def floor_now():
        asked.append(1)
        return {"floor": 2 * ceiling, "waiting": 0}
    read = run_one_shot(law, 64, 1, one_shot=capped, initial_multiplier=4, record_points=120, floor_now=floor_now)
    terminal = read["rung_terminal"]
    assert asked and terminal["floor"] == 2 * ceiling, "193's sandbox at 1069: a 4,096 run ended so, its floor unread"
    assert int(terminal["final_multiplier"]) >= 2 * ceiling and terminal["under_its_floor"] is False, (
        "the ceiling rises to the floor and the run runs on to it")


def test_a_run_doubles_while_a_smaller_size_of_its_law_still_runs_then_ends(law, policy):
    free = run_one_shot(law, 64, 1, one_shot=policy, initial_multiplier=4, record_points=120)
    answers = [{"floor": None, "waiting": 3}, {"floor": None, "waiting": 1}]

    def floor_now():
        return answers.pop(0) if answers else {"floor": 1, "waiting": 0}
    waited = run_one_shot(law, 64, 1, one_shot=policy, initial_multiplier=4, record_points=120, floor_now=floor_now)
    terminal = waited["rung_terminal"]
    if terminal["reason"] == "completed":
        assert terminal["floor_read"]["waited"] == 2 and terminal["floor_read"]["asked"] >= 3
        assert len(waited["sampling_checkpoints"]) > len(free["sampling_checkpoints"]), (
            "a 4,096 run whose 1,024 still runs is not read at rest before the 1,024 ends")


def test_a_run_that_passed_its_checks_and_only_waits_is_at_rest_when_its_budget_ends(law, policy):
    free = run_one_shot(law, 64, 1, one_shot=policy, initial_multiplier=4, record_points=120)
    assert free["rung_terminal"]["reason"] == "completed"
    room = 6 * int(free["rung_terminal"]["work"]["units"])
    waited = run_one_shot(law, 64, 1, one_shot=dict(policy, work_budget=room), initial_multiplier=4, record_points=120,
                          floor_now=lambda: {"floor": 1, "waiting": 3})["rung_terminal"]
    assert waited["chunks"] > free["rung_terminal"]["chunks"] and waited["work"]["units"] <= room, "it went on while it waited, inside its budget"
    assert waited["reason"] == "completed" and waited["passes_in_a_row"] >= waited["passes_required"]
    below = run_one_shot(law, 64, 1, one_shot=dict(policy, work_budget=room), initial_multiplier=4, record_points=120,
                         floor_now=lambda: {"floor": 10**6, "waiting": 3})["rung_terminal"]
    assert below["reason"] == "budget" and below["under_its_floor"] is True, "under its floor the budget still ends it, and says so"
    asked = run_one_shot(law, 64, 1, one_shot=dict(policy, work_budget=room, run_length_floor_of="rested"), initial_multiplier=4, record_points=120,
                         floor_now=lambda: {"floor": 10**6, "waiting": 0})["rung_terminal"]
    assert asked["reason"] == "completed" and asked["under_its_floor"] is True, "where a design asks (1135), it passed its checks and is at rest, its floor unmet and said"


def test_a_floor_of_nothing_and_no_size_waiting_leaves_the_run_as_it_was(law, policy):
    a = run_one_shot(law, 64, 1, one_shot=policy, initial_multiplier=4, record_points=120)
    b = run_one_shot(law, 64, 1, one_shot=policy, initial_multiplier=4, record_points=120,
                     floor_now=lambda: {"floor": None, "waiting": 0})
    shape = lambda run: [(row["multiplier"], row["cumulative_sweeps"], row["passed"]) for row in run["sampling_checkpoints"]]
    assert shape(a) == shape(b)


def test_the_floor_is_armed_by_the_design_carried_in_a_job_s_policy_and_read_from_a_file(tmp_path):
    armed = {"limits": {F.KEY: 1024}}
    assert F.of_policy(armed, 4096) == {F.KEY: 1024} and F.of_policy(armed, 1024) == {}
    assert F.of_policy({"limits": {}}, 65536) == {}, "a design that names no size runs as before"
    assert F.armed_from({"limits": {F.KEY: True}}) is None and F.asked_from({F.KEY: 1024}) == 1024
    job_file = tmp_path / "job.json"
    ask = F.asker(F.file_for(job_file))
    assert ask() == {"floor": None, "waiting": 1, "unread": True}, "a floor that cannot be read is unknown: the run waits"
    F.write(F.file_for(job_file), {"floor": 32, "waiting": 0, "moves_a_node": 960.0})
    assert ask() == {"floor": 32, "waiting": 0}
    assert F.moves_a_node(json.dumps([{"parts": {"moves": 1920 * 1024}}, {"parts": {"moves": 960 * 1024}}]), 1024) == 1920
    floored = F.floored({"max_sweeps_multiplier": 8}, 16)
    assert floored == {"max_sweeps_multiplier": 16, "min_sweeps_multiplier": 16}, "the ceiling never stands under it"


def test_a_run_reads_its_floor_before_its_first_chunk_and_holds_to_it_when_a_later_read_fails(law, policy):
    free = run_one_shot(law, 64, 1, one_shot=policy, initial_multiplier=4, record_points=120)
    ended = int(free["rung_terminal"]["final_multiplier"])
    answers = [{"floor": 4 * ended, "waiting": 0}]

    def floor_now():
        return answers.pop(0) if answers else {"floor": None, "waiting": 0, "unread": True}
    read = run_one_shot(law, 64, 1, one_shot=policy, initial_multiplier=4, record_points=120, floor_now=floor_now)
    terminal = read["rung_terminal"]
    assert terminal["floor"] == 4 * ended, "the floor read before the first chunk stands though every later read fails"
    if terminal["reason"] == "completed":
        assert int(terminal["final_multiplier"]) >= 4 * ended and terminal["under_its_floor"] is False
    assert terminal["floor_read"]["asked"] >= 2


@pytest.mark.parametrize("older", [False, True])
def test_a_run_stopped_past_its_usual_ceiling_goes_on_from_where_it_was_and_ends_the_same(law, policy, older):
    capped = dict(policy, max_sweeps_multiplier=8, min_sweeps_multiplier=1)

    def floor_now():
        return {"floor": 32, "waiting": 0}
    kept = []
    whole = run_one_shot(law, 64, 1, one_shot=capped, initial_multiplier=4, record_points=120, floor_now=floor_now,
                         on_chunk=lambda state: kept.append(json.loads(json.dumps(state))))
    assert int(whole["rung_terminal"]["final_multiplier"]) == 32
    past = [state for state in kept if int(state["multiplier"]) > 8]
    assert past and all(state["cap"] == 32 for state in past)
    for state in past:
        state = {key: value for key, value in state.items() if not older or key != "cap"}
        again = run_one_shot(law, 64, 1, one_shot=capped, initial_multiplier=4, record_points=120, floor_now=floor_now, resume=state)
        assert again["rung_terminal"]["final_multiplier"] == 32 and again["rung_terminal"]["reason"] == whole["rung_terminal"]["reason"]
        assert [row["work_units"] for row in again["sampling_checkpoints"]] == [row["work_units"] for row in whole["sampling_checkpoints"]]


def test_a_run_that_passes_at_its_ceiling_while_a_smaller_size_still_runs_doubles_past_it(law, policy):
    capped = dict(policy, required_consecutive_passes=99)
    free = run_one_shot(law, 64, 1, one_shot=capped, initial_multiplier=4, record_points=120)
    ceiling = int(free["rung_terminal"]["final_multiplier"])
    assert free["rung_terminal"]["reason"] == "completed"
    answers = [{"floor": None, "waiting": 1}, {"floor": None, "waiting": 1}]
    read = run_one_shot(law, 64, 1, one_shot=capped, initial_multiplier=4, record_points=120,
                        floor_now=lambda: answers.pop(0) if answers else {"floor": None, "waiting": 0})
    terminal = read["rung_terminal"]
    assert terminal["floor_read"]["waited"] == 2 and int(terminal["final_multiplier"]) > ceiling, (
        "the outside review's check 15: at 1098 a run ended completed at its ceiling while its floor still said wait")
    assert terminal["reason"] == "completed"


def test_a_run_whose_smaller_size_never_ends_ends_at_its_budget_and_never_completed(law, policy):
    capped = dict(policy, required_consecutive_passes=99)
    free = run_one_shot(law, 64, 1, one_shot=capped, initial_multiplier=4, record_points=120)
    budget = 4 * int(free["sampling_checkpoints"][-1]["work_units"])
    read = run_one_shot(law, 64, 1, one_shot=dict(capped, work_budget=budget), initial_multiplier=4, record_points=120,
                        floor_now=lambda: {"floor": None, "waiting": 1})
    terminal = read["rung_terminal"]
    assert terminal["reason"] in ("budget", "frozen") and terminal["floor_read"]["waited"] == terminal["floor_read"]["asked"]


def test_the_audit_holds_a_seed_to_the_most_its_own_start_ran_smaller():
    row = lambda n, seed, chain, moves, at, **more: dict({"candidate_id": "a" * 64, "campaign_id": "1", "n": n, "seed": seed,
                                                           "chain": chain, "moves": moves * n, "ran": True, "certified": True,
                                                           "seed_ended": "completed", "recorded_utc": at}, **more)
    rows = [row(1024, 1, "empty", 100, "2026-12-17T10:00:00Z"), row(1024, 1, "bcc", 40, "2026-12-17T10:00:00Z"),
            row(4096, 1, "empty", 100, "2026-12-17T11:00:00Z"), row(4096, 1, "bcc", 60, "2026-12-17T11:00:00Z")]
    found = F.audit(rows, 1024)
    assert found["seeds"] == 2 and sum(found["under"].values()) == 0, "each start is held to its own longest run, not to empty's"
    whole = [*rows, row(4096, 3, "bcc", 60, "2026-12-17T12:00:00Z")]
    assert F.audit(whole, 1024)["seeds"] == 3 and F.audit(whole, 1024)["under"][F.AUDIT[3]] == 0
    assert F.audit(whole, 1024, by_start=False)["seeds"] == 2 and F.audit(whole, 1024, by_start=False)["under"][F.AUDIT[3]] == 1, (
        "a study run before 1123 is read by its own rule: a seed on its longest chain, whichever start, against its whole law's")
    rows.append(row(4096, 2, "empty", 80, "2026-12-17T12:00:00Z"))
    assert F.audit(rows, 1024)["under"][F.AUDIT[3]] == 1 and F.audit(rows, 1024)["missed"][0]["seed"] == "2"
    rows[-1]["seed_ended"] = "budget"
    assert F.audit(rows, 1024)["under"] == {F.AUDIT[0]: 1, F.AUDIT[1]: 0, F.AUDIT[2]: 0, F.AUDIT[3]: 0}
    rows[-1].update(seed_ended="completed", recorded_utc="2026-12-17T09:00:00Z")
    assert F.audit(rows, 1024)["under"][F.AUDIT[2]] == 1, "a seed that ended before the longer run was recorded could not ask it"
    rows[-1]["certified"] = False
    assert F.audit(rows, 1024)["under"][F.AUDIT[1]] == 1
    assert F.audit(rows, 4096)["seeds"] == 0, "from the size the design names"


def test_the_audit_tool_says_each_kind_and_names_every_miss():
    from tools import floor_audit
    found = {"from": 1024, "seeds": 9, "under": {why: 1 for why in F.AUDIT},
             "missed": [{"law": "b" * 64, "n": 4096, "campaign_id": "1", "seed": "2", "moves_a_node": 80.0, "floor": 100.0}]}
    said = floor_audit.said(found)
    assert said[0].startswith("4 of 9 seeds of a law from N=1,024") and len(said) == 1 + len(F.AUDIT) + 1
    assert "bbbbbbbbbbbb at N=4,096, campaign 1, seed 2: 80.0 moves a node against 100.0" in said[-1]


def test_the_audit_reads_each_seed_against_the_floor_its_run_could_ask_when_it_ended():
    row = lambda n, seed, chain, moves, at, **more: dict({"candidate_id": "b" * 64, "campaign_id": "4", "n": n, "seed": seed,
                                                           "chain": chain, "moves": moves * n, "ran": True, "certified": True,
                                                           "seed_ended": "completed", "recorded_utc": at}, **more)
    smaller = [row(1024, 9, "empty", 960, "2026-12-19T19:21:03Z"), row(1024, 9, "empty", 7680, "2026-12-19T20:44:24Z",
                                                                       certified=False, seed_ended="ceiling"),
               row(1024, 10, "empty", 7680, "2026-12-19T20:44:31Z", certified=False, seed_ended="ceiling"),
               row(1024, 10, "empty", 960, "2026-12-19T19:21:03Z")]
    larger = [row(4096, 9, "empty", 1920, "2026-12-19T20:44:03Z"), row(4096, 10, "empty", 1920, "2026-12-19T20:43:59Z")]
    found = F.audit(smaller + larger, 256)
    assert found["under"][F.AUDIT[3]] == 0 and found["under"][F.AUDIT[2]] == 2, (
        "a seed that ended before its law's longer runs at a smaller size were recorded ran before its floor, whichever "
        "of a seed's rows comes first")
    late = [row(4096, 11, "empty", 1920, "2026-12-19T20:45:00Z")]
    found = F.audit(smaller + larger + late, 256)
    assert found["under"][F.AUDIT[3]] == 1 and found["missed"] == [
        {"law": "b" * 64, "n": 4096, "start": "empty", "campaign_id": "4", "seed": "11", "moves_a_node": 1920.0, "floor": 7680.0}], (
        "one that ended after them, below them, missed the floor it could have asked")
    assert F.audit(smaller + [row(4096, 11, "bcc", 1920, "2026-12-19T20:45:00Z")], 256)["seeds"] == 0, (
        "a start is held to its own runs, never to another start's")
    same = [row(4096, 12, "empty", 1920, "2026-12-19T20:44:24Z")]
    assert F.audit(smaller + same, 256)["under"][F.AUDIT[3]] == 0, "a run recorded in the same second was not there to ask"
