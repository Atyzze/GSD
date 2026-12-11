from __future__ import annotations

import threading
import time
from contextlib import contextmanager

from graph_scale_dynamics.services.api.answer_cache import AnswerCache
from tests.support import dashboard_servers as D


@contextmanager
def _free():
    yield


def test_a_law_page_is_answered_at_once_from_its_last_answer_while_one_rebuild_runs():
    now = [0.0]
    cache = AnswerCache(seconds=30, clock=lambda: now[0])
    gate, computed = threading.Event(), []

    def compute():
        computed.append(threading.current_thread().name)
        if len(computed) > 1:
            assert gate.wait(10)
        return {"n": len(computed)}

    assert cache.answer("law", compute, behind=_free) == {"n": 1}
    now[0] = 31.0
    for _ in range(5):
        started = time.monotonic()
        assert cache.answer("law", compute, behind=_free) == {"n": 1}
        assert time.monotonic() - started < 0.5, "a page waited for the rebuild"
    assert D.wait_for(lambda: len(computed) == 2, 5.0) and computed[1] == "gsd-answer-rebuild"
    gate.set()
    assert D.wait_for(lambda: cache.snapshot()["being_computed"] == 0, 5.0)
    assert cache.answer("law", compute, behind=_free) == {"n": 2} and len(computed) == 2
    assert cache.snapshot()["served_stale"] == 5


def test_a_failed_rebuild_keeps_the_last_answer():
    now = [0.0]
    cache = AnswerCache(seconds=30, clock=lambda: now[0])
    calls = []

    def compute():
        calls.append(1)
        if len(calls) > 1:
            raise RuntimeError("the database went away")
        return {"n": 1}

    cache.answer("law", compute, behind=_free)
    now[0] = 31.0
    assert cache.answer("law", compute, behind=_free) == {"n": 1}
    assert D.wait_for(lambda: cache.snapshot()["rebuilds_failed"] == 1, 5.0)
    assert cache.answer("law", compute, behind=_free) == {"n": 1}


def test_a_reading_marks_the_answer_old_and_the_next_page_rebuilds_it_behind_itself():
    now = [0.0]
    cache = AnswerCache(seconds=30, clock=lambda: now[0])
    computed = []
    key = ("structure", "db", "c1", "law")
    cache.answer(key, lambda: computed.append(1) or {"n": len(computed)}, behind=_free)
    cache.forget("structure", "db")
    assert cache.answer(key, lambda: computed.append(1) or {"n": len(computed)}, behind=_free) == {"n": 1}
    assert D.wait_for(lambda: len(computed) == 2, 5.0)
    assert D.wait_for(lambda: cache.answer(key, lambda: {"n": -1}, behind=_free) == {"n": 2}, 5.0)


def test_an_answer_too_old_to_show_is_computed_while_the_page_waits():
    now = [0.0]
    cache = AnswerCache(seconds=30, stale_seconds=600, clock=lambda: now[0])
    cache.answer("law", lambda: {"n": 1}, behind=_free)
    now[0] = 601.0
    assert cache.answer("law", lambda: {"n": 2}, behind=_free) == {"n": 2}
