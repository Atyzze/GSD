from __future__ import annotations

import pytest

from graph_scale_dynamics.db import control_documents as C
from graph_scale_dynamics.db.connection import DatabaseOperationalError


class Repo:
    def __init__(self, polls: int = 0, sqlstate: str | None = None):
        self.calls: list[str] = []
        self.polls, self.sqlstate = polls, sqlstate

    def acquire_advisory_lock(self, name):
        self.calls.append("acquire")
        if self.sqlstate:
            raise DatabaseOperationalError("the statement was cancelled", transient=True, sqlstate=self.sqlstate)

    def wait_for_advisory_lock(self, name, *, waiting=None):
        self.calls.append("wait")
        for _ in range(self.polls):
            waiting()

    def release_advisory_lock(self, name):
        self.calls.append("release")


def test_an_action_is_told_to_ask_again_when_the_state_is_held():
    repo = Repo(sqlstate=C.LOCK_TIMEOUT)
    with pytest.raises(C.StudyBusy, match="ask again"):
        with C.mutation_lock(repo, "study_focus"):
            raise AssertionError("the body runs only under the lock")
    assert repo.calls == ["acquire"], "what was never taken is not released"


def test_another_database_error_is_not_said_as_busy():
    repo = Repo(sqlstate="57P01")
    with pytest.raises(DatabaseOperationalError):
        with C.mutation_lock(repo, "study_focus"):
            raise AssertionError("the body runs only under the lock")
    assert repo.calls == ["acquire"]


def test_a_controller_pass_waits_and_says_how_long_it_waited_and_held():
    repo, beats = Repo(polls=3), []
    with C.patient_pass(lambda: beats.append(1)) as spans:
        with C.mutation_lock(repo, "study_focus", what="focus.step"):
            pass
    assert repo.calls == ["wait", "release"] and len(beats) == 3
    assert [span["what"] for span in spans] == ["focus.step"] and spans[0]["waited"] >= 0 and spans[0]["held"] >= 0
    said = C.summed(spans + [{"what": "dex_check.keep", "waited": 0.5, "held": 2.0}])
    assert said["locks"] == 2 and said["longest"] == "dex_check.keep"
    assert said["longest_held_seconds"] == 2.0 and said["longest_waited_seconds"] == 0.5
    assert C.summed([]) is None


def test_a_pass_with_nothing_to_do_while_it_waits_still_waits():
    repo = Repo()
    with C.patient_pass() as spans:
        with C.mutation_lock(repo, "study_focus"):
            pass
    assert repo.calls == ["wait", "release"] and spans[0]["what"] == "study_focus"


def test_a_call_inside_a_call_takes_the_lock_once():
    repo = Repo()
    with C.mutation_lock(repo, "study_focus"):
        with C.mutation_lock(repo, "study_focus"):
            pass
    assert repo.calls == ["acquire", "release"]


def test_a_guarded_function_is_named_in_the_pass():
    @C.guarded_mutation("study_focus")
    def step(repo):
        return "done"

    with C.patient_pass() as spans:
        assert step(Repo()) == "done"
    assert spans[0]["what"].endswith(".step")


def test_the_controller_passes_and_the_actions_are_all_guarded():
    from graph_scale_dynamics.operations import dex_check, dex_groups, focus, paper_shadow, push, push_ladder, scouts, study_seed
    guarded = [focus.step, focus.reorder, focus.lean, focus.begin, focus.skip, focus.back, focus.stop, focus.set_next,
               push.move, push.toggle, push.past, push.to, push.more_seeds, push_ladder.tick, paper_shadow.tick,
               scouts.tick, study_seed.seed, study_seed.release, study_seed.choose, dex_check.keep, dex_groups.keep]
    assert all(hasattr(function, "__wrapped__") for function in guarded)
