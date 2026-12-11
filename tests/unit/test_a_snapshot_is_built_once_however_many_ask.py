from __future__ import annotations

import threading
import time

from graph_scale_dynamics.services.api import dashboard_limit, snapshots
from tests.support import dashboard_servers as D


def _shelf(build, slots=None, clock=time.monotonic):
    return snapshots.Shelf("test", build, slots=slots or dashboard_limit.Slots(1, "test"), slot_wait=0.2,
                           clock=clock)


def test_one_build_however_many_ask_and_the_rest_wait_for_the_first_only():
    gate, built = threading.Event(), []

    def build(key):
        built.append(key)
        assert gate.wait(10)
        return {"key": key, "n": len(built)}

    shelf = _shelf(build)
    found: list = []
    askers = [threading.Thread(target=lambda: found.append(shelf.ask("k", 4.0, wait=5.0))) for _ in range(20)]
    for asker in askers:
        asker.start()
    assert D.wait_for(lambda: built == ["k"], 5.0)
    gate.set()
    for asker in askers:
        asker.join(10)
    assert built == ["k"], f"{len(built)} builds for twenty askers"
    assert all(kept == {"key": "k", "n": 1} and error is None for kept, _age, _refreshing, error in found), found


def test_a_stale_snapshot_is_served_while_one_rebuild_runs():
    now = [100.0]
    gate, built = threading.Event(), []

    def build(key):
        built.append(key)
        if len(built) > 1:
            assert gate.wait(10)
        return {"n": len(built)}

    shelf = _shelf(build, clock=lambda: now[0])
    assert shelf.ask("k", 4.0, wait=5.0)[0] == {"n": 1}
    now[0] += 10.0
    for _ in range(5):
        started = time.monotonic()
        kept, age, refreshing, _error = shelf.ask("k", 4.0, wait=5.0)
        assert time.monotonic() - started < 0.5, "an asker waited for a rebuild while a snapshot was kept"
        assert kept == {"n": 1} and age == 10.0 and refreshing
    assert D.wait_for(lambda: len(built) == 2, 5.0)
    gate.set()
    assert D.wait_for(lambda: shelf.read("k")[0] == {"n": 2}, 5.0)
    assert len(built) == 2


def test_a_failed_rebuild_keeps_the_last_snapshot_and_says_why():
    calls = []

    def build(key):
        calls.append(key)
        if len(calls) > 1:
            raise RuntimeError("the database went away")
        return {"n": 1}

    shelf = _shelf(build)
    shelf.ask("k", 4.0, wait=5.0)
    shelf.mark_stale()
    shelf.ask("k", 4.0)
    assert D.wait_for(lambda: not shelf.read("k")[2], 5.0)
    kept, _age, _refreshing, error = shelf.read("k")
    assert kept == {"n": 1} and "the database went away" in error
    assert shelf.snapshot()["failing"] == ["k"]


def test_a_rebuild_takes_a_slot_and_says_so_when_none_is_free():
    slots = dashboard_limit.Slots(1, "test")
    assert slots.acquire(timeout=1.0, route="a long read")
    try:
        shelf = _shelf(lambda key: {"n": 1}, slots=slots)
        kept, _age, _refreshing, error = shelf.ask("k", 4.0, wait=2.0)
        assert kept is None and error == snapshots.SLOTS_BUSY
    finally:
        slots.release()
    assert _shelf(lambda key: {"n": 1}, slots=slots).ask("k", 4.0, wait=2.0)[0] == {"n": 1}


def test_rebuilds_take_turns_and_leave_a_slot_for_the_pages():
    slots, turns = dashboard_limit.Slots(2, "test"), dashboard_limit.Slots(1, "turns")
    gate, building = threading.Event(), []

    def build(key):
        building.append(key)
        assert gate.wait(10)
        return {"key": key}

    shelf = snapshots.Shelf("test", build, slots=slots, turns=turns, slot_wait=0.2, turn_wait=10.0)
    for key in ("a", "b", "c"):
        shelf.schedule(key)
    assert D.wait_for(lambda: len(building) == 1 and shelf.snapshot()["waiting_turn"] == 2, 5.0)
    assert slots.in_use == 1 and slots.acquire(timeout=0.5, route="a page"), "no slot was left for a page"
    slots.release()
    gate.set()
    assert D.wait_for(lambda: all(shelf.read(key)[0] == {"key": key} for key in "abc"), 10.0)
    assert sorted(building) == ["a", "b", "c"] and shelf.snapshot()["failing"] == []


def test_a_rebuild_that_waited_its_turn_too_long_is_no_failure():
    turns = dashboard_limit.Slots(1, "turns")
    assert turns.acquire(timeout=1.0, route="a long rebuild")
    try:
        shelf = snapshots.Shelf("test", lambda key: {"n": 1}, slots=dashboard_limit.Slots(2, "test"), turns=turns,
                                turn_wait=0.2)
        shelf.schedule("k")
        assert D.wait_for(lambda: not shelf.read("k")[2], 5.0)
        assert shelf.read("k")[3] is None and shelf.snapshot()["failing"] == [], "waiting was taken for a failure"
    finally:
        turns.release()
    assert shelf.ask("k", 4.0, wait=5.0)[0] == {"n": 1}


def test_the_system_page_s_memory_ledger_is_read_once_for_every_viewer(monkeypatch, tmp_path):
    from graph_scale_dynamics.services.api import main as api_main

    built = []
    monkeypatch.setattr(api_main.memory_ledger, "build_ledger",
                        lambda pids, **_kwargs: built.append(1) or {"lines": [], "built": len(built)})
    served = D.serve(monkeypatch, tmp_path)
    try:
        answers: list = []
        askers = [threading.Thread(target=lambda: answers.append(D.ask(served.web, "/api/memory-ledger")[:2]))
                  for _ in range(10)]
        for asker in askers:
            asker.start()
        for asker in askers:
            asker.join(20)
        assert answers == [(200, {"lines": [], "built": 1})] * 10 and built == [1], (answers, built)
        assert served.slots.snapshot()["refused"] == 0
    finally:
        D.stop(served)


def test_a_steady_snapshot_is_rebuilt_when_due_however_seldom_it_is_asked():
    built = []
    steady = snapshots.Shelf("steady", lambda key: built.append(key) or {"n": len(built)},
                             slots=dashboard_limit.Slots(1, "test"), steady=True)
    steady.ask("k", 0.3, wait=2.0)
    for _ in range(50):
        steady.ask("k", 0.3)
    time.sleep(0.5)
    assert len(built) == 2, "asked once in its age, it is rebuilt when due, once, without waiting for the next ask"
    time.sleep(0.5)
    assert len(built) == 2, "asked by nobody since, it is not rebuilt again"


def test_a_snapshot_not_steady_waits_for_its_next_ask():
    built = []
    shelf = snapshots.Shelf("asked", lambda key: built.append(key) or {"n": len(built)},
                            slots=dashboard_limit.Slots(1, "test"))
    shelf.ask("k", 0.3, wait=2.0)
    shelf.ask("k", 0.3)
    time.sleep(0.5)
    assert len(built) == 1
