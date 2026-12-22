from __future__ import annotations

import threading
import time
from contextlib import nullcontext

import pytest

from graph_scale_dynamics.services.api import dashboard_limit, freshness, kept_parts


class _Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def _keeper(clock, note=lambda _where, _exc: None, open_repo=lambda: nullcontext("behind")):
    return kept_parts.KeptParts(open_repo, slots=dashboard_limit.Slots(4, "test"), clock=clock, note=note)


def _counted(clock, takes: float):
    said = []

    def compute(repo):
        said.append(repo)
        clock.now += takes
        return {"laws": [len(said)]}
    return said, compute


def _settled(keeper):
    deadline = time.monotonic() + 10
    while keeper._behind is not None and time.monotonic() < deadline:
        time.sleep(0.005)
    assert keeper._behind is None


def _read(keeper, key, compute):
    with keeper.in_force() as reading:
        return kept_parts.part("asked", key, compute), reading.once_seconds


def test_a_costly_part_is_read_once_for_every_snapshot_and_again_behind_when_it_has_rested():
    clock = _Clock()
    keeper = _keeper(clock)
    said, compute = _counted(clock, takes=2.0)
    assert _read(keeper, ("counts",), compute) == ({"laws": [1]}, 2.0), "the first reading is waited for and said as read once"
    clock.now += 1.0
    assert _read(keeper, ("counts",), compute) == ({"laws": [1]}, 0.0) and said == ["asked"]
    clock.now += freshness.REST_SHARE * 2.0
    assert _read(keeper, ("counts",), compute) == ({"laws": [1]}, 0.0), "it is served as it stands while it is read behind"
    _settled(keeper)
    assert said == ["asked", "behind"]
    assert _read(keeper, ("counts",), compute)[0] == {"laws": [2]}


def test_a_quick_part_is_read_with_every_snapshot():
    clock = _Clock()
    keeper = _keeper(clock)
    said, compute = _counted(clock, takes=0.01)
    assert [_read(keeper, ("supply",), compute) for _ in range(3)] == [({"laws": [n]}, 0.0) for n in (1, 2, 3)]
    assert keeper.snapshot()["parts"] == []


def test_a_part_too_old_is_waited_for_and_one_whose_reading_failed_is_read_anew():
    clock, noted = _Clock(), []

    def refused():
        raise RuntimeError("the database is away")
    keeper = _keeper(clock, note=lambda where, exc: noted.append((where, str(exc))), open_repo=refused)
    said, compute = _counted(clock, takes=1.0)
    _read(keeper, ("ladder", "7"), compute)
    clock.now += kept_parts.OLDEST_SECONDS + 1.0
    assert _read(keeper, ("ladder", "7"), compute) == ({"laws": [2]}, 1.0), "nobody looked for a while: old numbers are not drawn"
    clock.now += freshness.REST_SHARE + 0.5
    assert _read(keeper, ("ladder", "7"), compute)[0] == {"laws": [2]}
    _settled(keeper)
    assert noted == [("kept part ladder", "the database is away")]
    assert _read(keeper, ("ladder", "7"), compute) == ({"laws": [3]}, 1.0)


def test_the_most_overdue_part_is_read_first_so_none_waits_for_ever():
    clock, order, gate = _Clock(), [], threading.Event()
    keeper = _keeper(clock)

    def costing(name, takes):
        def compute(repo):
            if repo == "behind":
                gate.wait(10)
                order.append(name)
            clock.now += takes
            return name
        return compute
    parts = {"short": costing("short", 0.5), "long": costing("long", 4.0), "middle": costing("middle", 1.0)}
    for name, compute in parts.items():
        _read(keeper, (name,), compute)
    clock.now += 17.0
    for name, compute in parts.items():
        _read(keeper, (name,), compute)
    gate.set()
    _settled(keeper)
    assert order == ["short", "middle", "long"]


def test_a_page_may_change_what_it_was_given_and_the_kept_part_stays_as_read():
    clock = _Clock()
    keeper = _keeper(clock)
    _said, compute = _counted(clock, takes=1.0)
    _read(keeper, ("counts",), compute)[0]["laws"].append("edited")
    assert _read(keeper, ("counts",), compute)[0] == {"laws": [1]}


def test_outside_a_snapshot_a_part_is_simply_read():
    assert kept_parts.part("repo", ("counts",), lambda repo: repo) == "repo"
    with pytest.raises(ZeroDivisionError):
        kept_parts.part("repo", ("counts",), lambda _repo: 1 / 0)
