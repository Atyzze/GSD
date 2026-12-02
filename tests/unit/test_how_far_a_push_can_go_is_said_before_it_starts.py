from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.operations import push_reach as R
from graph_scale_dynamics.scheduling import memory as M

GIB = 1024 ** 3
LADDER = (65_536, 262_144, 1_048_576, 4_194_304)


def _host(available: float = 88.0, children: float = 0.0, total: float = 92.0) -> dict:
    return {"total_bytes": int(total * GIB), "available_bytes": int(available * GIB),
            "children_bytes": int(children * GIB), "movable_bytes": 0, "reserve_bytes": 10 * GIB,
            "quarter_bytes": int(total * GIB * 0.25)}


def _sizes(at_a_million: float, at_a_quarter: float = 4.5) -> list[dict]:
    return [{"n": 65_536, "peak_bytes": int(1.2 * GIB)}, {"n": 262_144, "peak_bytes": int(at_a_quarter * GIB)},
            {"n": 1_048_576, "peak_bytes": int(at_a_million * GIB)}]


def test_a_push_may_use_the_host_less_two_reserves_and_each_can_be_given_to_it():
    found = R.rooms(_host())
    assert found == {R.BOTH: 68 * GIB, R.SCOUTS_GIVEN: 78 * GIB, R.OVERRIDE: 88 * GIB}
    assert R.rooms(_host(available=58.0, children=30.0)) == found, (
        "what running children hold comes back when they end: the room is what the host could give")
    assert R.rooms(_host(available=12.0)) == {R.BOTH: 0, R.SCOUTS_GIVEN: 2 * GIB, R.OVERRIDE: 12 * GIB}
    assert R.level(None) == R.BOTH and R.level("") == R.BOTH and R.level("scouts") == R.SCOUTS_GIVEN
    with pytest.raises(ValueError):
        R.level("all of it")


def test_each_size_says_what_one_seed_needs_which_reserves_it_fits_with_and_where_the_ladder_breaks():
    reach = R.how_far(_sizes(16.0), _host(), LADDER)
    rows = {row["n"]: row for row in reach["sizes"]}
    assert rows[1_048_576]["run"] and rows[1_048_576]["needs_bytes"] == 16 * GIB and rows[1_048_576]["fits"] == R.BOTH
    top = rows[4_194_304]
    assert not top["run"] and top["needs_bytes"] == pytest.approx(16 * 4 * 1.1 * GIB, rel=1e-6), (
        "priced from its own two largest sizes, growing at least in step with N, a tenth kept over")
    assert top["fits"] == R.SCOUTS_GIVEN and top["from"] == "N=262,144 and N=1,048,576"
    assert top["at_once"] == {R.BOTH: 0, R.SCOUTS_GIVEN: 1, R.OVERRIDE: 1}
    assert rows[1_048_576]["at_once"] == {R.BOTH: 3, R.SCOUTS_GIVEN: 3, R.OVERRIDE: 3}
    assert reach["breaks"] == {"n": 4_194_304, "needs_bytes": top["needs_bytes"], "fits": R.SCOUTS_GIVEN,
                               "from": "N=262,144 and N=1,048,576"}
    beyond = rows[16_777_216]
    assert beyond["beyond"] and beyond["fits"] is None and 16_777_216 * 4 not in rows, (
        "the ladder is priced on past its top to the first size that fits nowhere")
    assert reach["largest"][R.BOTH] == int(1_048_576 * 68 / (16 * 1.1))
    assert reach["largest"][R.BOTH] < 4_194_304 < reach["largest"][R.SCOUTS_GIVEN] < reach["largest"][R.OVERRIDE]
    fits = R.how_far(_sizes(14.0), _host(), LADDER)
    assert {row["n"]: row["fits"] for row in fits["sizes"]}[4_194_304] == R.BOTH and fits["breaks"]["n"] == 16_777_216
    bare = R.how_far([], _host(), LADDER)
    assert all(row["needs_bytes"] is None and row["fits"] is None for row in bare["sizes"]) and bare["breaks"] is None
    assert bare["largest"] == {R.BOTH: None, R.SCOUTS_GIVEN: None, R.OVERRIDE: None} and len(bare["sizes"]) == 4


def test_a_start_that_cannot_fit_is_refused_with_where_it_breaks_and_what_would_make_it_fit():
    reach = R.how_far(_sizes(16.0), _host(), LADDER)
    assert R.judge(reach, 1_048_576, R.BOTH) is None, "a size that has run is never refused"
    refused = R.judge(reach, 4_194_304, R.BOTH)
    assert refused["fits"] == R.SCOUTS_GIVEN and refused["room_bytes"] == 68 * GIB
    said = R.words(refused)
    assert said.startswith("N=4,194,304 is not started: one seed would need about 70.4 GiB, priced from N=262,144 "
                           "and N=1,048,576, and with both reserves kept a push may use 68.0 GiB")
    assert "It fits with the scouts' reserve given to the push (78.0 GiB)" in said
    assert f"The largest size that fits as asked is about N={reach['largest'][R.BOTH]:,}" in said
    assert R.judge(reach, 4_194_304, R.SCOUTS_GIVEN) is None and R.judge(reach, 4_194_304, R.OVERRIDE) is None
    tight = R.how_far(_sizes(18.0), _host(), LADDER)
    assert R.judge(tight, 4_194_304, R.SCOUTS_GIVEN)["fits"] == R.OVERRIDE
    said = R.words(R.judge(tight, 4_194_304, R.BOTH))
    assert "It fits only with no reserve kept (88.0 GiB): no memory is kept free for the system" in said
    assert R.judge(tight, 4_194_304, R.OVERRIDE) is None
    never = R.how_far(_sizes(21.0), _host(), LADDER)
    refused = R.judge(never, 4_194_304, R.OVERRIDE)
    assert refused["fits"] is None and "It does not fit this host as it stands" in R.words(refused)
    assert R.judge(R.how_far([], _host(), LADDER), 4_194_304, R.BOTH) is None, (
        "a law with no run to price from is not refused: its own ladder prices it as it climbs")
    with pytest.raises(ValueError):
        R.judge(reach, 4_194_304, "most")


def test_a_pushed_seed_may_hold_what_it_asked_within_the_push_s_room_and_never_less_than_any_seed():
    quarter = 23 * GIB
    assert R.seed_ceiling(68 * GIB, quarter, 5 * GIB) == quarter, "a small seed keeps the ceiling every seed has"
    assert R.seed_ceiling(68 * GIB, quarter, 30 * GIB) == 30 * GIB, "a seed asking more may hold what it asked"
    assert R.seed_ceiling(68 * GIB, quarter, 80 * GIB) == 68 * GIB, "and no more than the push may use"
    assert R.seed_ceiling(15 * GIB, quarter, 30 * GIB) == quarter, "never less than the ceiling it had"
    assert M.process_stop_bytes({}, 1_048_576, 30 * GIB, snapshot=M.MemorySnapshot(total=92 * GIB, available=88 * GIB),
                                ceiling_bytes=30 * GIB) == (30 * GIB, "ceiling")
    assert M.process_stop_bytes({}, 1_048_576, 30 * GIB,
                                snapshot=M.MemorySnapshot(total=92 * GIB, available=88 * GIB)) == (23 * GIB, "ceiling"), (
        "without a push's ceiling a child is stopped at a quarter of the host, as it was")
    assert M.process_stop_bytes({}, 4096, 1 * GIB, snapshot=M.MemorySnapshot(total=92 * GIB, available=88 * GIB),
                                ceiling_bytes=40 * GIB) == (4 * GIB, M.RUNAWAY)


class _Control:
    def __init__(self, value):
        self.value = value
        self.asked = []

    def execute(self, sql, args=()):
        self.asked.append((sql, args))
        return self

    def fetchone(self):
        return None if self.value is None else {"value": self.value}


def test_the_floor_is_given_only_while_a_push_with_no_reserve_kept_leads(monkeypatch):
    monkeypatch.delenv("GSD_HOST_MEMORY_FLOOR_BYTES", raising=False)
    monkeypatch.setattr(M, "memory_pressure_snapshot", lambda: {"available": False})
    leads = lambda room: json.dumps({"mode": "push", "campaigns": ["9"], "laws": ["a"], "room": room})
    assert M.floor_given(_Control(leads("none"))) is True
    assert M.floor_given(_Control(leads("scouts"))) is False and M.floor_given(_Control(leads("both"))) is False
    assert M.floor_given(_Control(json.dumps({"mode": "zone", "room": "none"}))) is False
    assert M.floor_given(_Control(None)) is False and M.floor_given(_Control("not json")) is False
    assert M.floor_given(None) is False
    asked = _Control(leads("none"))
    M.floor_given(asked)
    assert asked.asked == [("SELECT value FROM control WHERE key=?", ("fleet_mode",))]
    total = 92 * GIB
    assert M.host_available_floor_bytes(total) == 10 * GIB and M.host_available_floor_bytes(total, given=True) == 0
    full = M.MemorySnapshot(total=total, available=int(9.5 * GIB))
    kept = M.host_memory_launch_guard(snapshot=full)
    assert not kept["allowed"] and kept["reasons"] == ["host_available_floor"]
    given = M.host_memory_launch_guard(snapshot=full, floor_given=True)
    assert given["allowed"] and given["min_available_bytes"] == 0
    brim = M.host_memory_launch_guard(snapshot=M.MemorySnapshot(total=total, available=5 * GIB), floor_given=True)
    assert brim["reasons"] == ["host_emergency_fraction"], "nine tenths full, no run is started, reserve or none"
    room = M.MemorySnapshot(total=total, available=40 * GIB)
    assert M.admission_headroom(None, snapshot=room, observations=[], quantiles={})["headroom_bytes"] == 30 * GIB
    assert M.admission_headroom(None, snapshot=room, observations=[], quantiles={},
                                no_floor=True)["headroom_bytes"] == 40 * GIB
    monkeypatch.setenv("GSD_HOST_MEMORY_FLOOR_BYTES", str(4 * GIB))
    assert M.host_available_floor_bytes(total, given=True) == 4 * GIB, "the host's own setting stands first"
