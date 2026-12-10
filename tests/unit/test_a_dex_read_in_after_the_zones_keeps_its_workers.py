from __future__ import annotations

from graph_scale_dynamics.operations import dex_check, modes

FIRST, SECOND = "dex_190_2026-12-09T07-20-07Z", "dex_187_2026-12-06T21-43-59Z"


class Campaigns:
    def all_campaigns(self) -> list[dict]:
        return [{"campaign_id": "1", "status": "active", "spec": {"study_design": {"kind": "blind", "group": "A"}}},
                {"campaign_id": "8", "status": "active", "spec": {"study_design": {"kind": "seed", "group": "N"}}}]


def _state(judged_second: int = 0) -> dict:
    first = {f"a{i}": {"verdict": "confirmed"} for i in range(3)}
    second = {f"b{i}": {"verdict": "read"} for i in range(judged_second)}
    return {"study": "191", "dex_first": True, "current": None, "aside": [], "events": [],
            dex_check.ZONE: {"chosen": None, "why": "no verified law left: no zone to choose", "at": "2026-12-09T13:36:18Z"},
            "seeded": [{"bundle": FIRST, "selected": True, "laws": {f"a{i}": "S190-C1-G1" for i in range(3)}},
                       {"bundle": SECOND, "selected": True, "laws": {}, "laws_only": {f"b{i}": None for i in range(4)}}],
            dex_check.STATE: {"laws": dict(first, **second)}}


def test_a_dex_read_in_after_the_zones_were_searched_keeps_the_dex_campaign_in_the_fleet_s_mode():
    state = _state()
    assert dex_check.unjudged(state) == {SECOND: 4}
    assert modes.zone_work(state) == f"4 laws of {SECOND} read in, read again here before the blind draw"
    found = modes.compute(Campaigns(), state)
    assert found["mode"] == modes.ZONE and found["campaigns"] == ["8", "1"] and found["first"] == ["8"], (
        "191 on 1026: 187 read in after 190's zones were searched, and the fleet went on with the blind draw alone, "
        "the dex campaign's runs queued and never taken")


def test_once_every_law_of_the_later_dex_is_judged_the_blind_draw_has_the_fleet_again():
    state = _state(judged_second=4)
    assert dex_check.unjudged(state) == {} and modes.zone_work(state) is None
    assert modes.compute(Campaigns(), state) == {"mode": modes.BLIND, "campaigns": ["1"], "laws": [],
                                                 "why": "no law is pushed and no zone has work"}


def test_a_law_let_go_or_that_cannot_run_here_is_owed_nothing():
    state = _state(judged_second=2)
    state[dex_check.CANNOT] = {"laws": {"b2": "its terms are not in this science"}}
    state["seeded"].append({"bundle": "dex_x", "selected": False, "laws": {"c0": None}})
    assert dex_check.unjudged(state) == {SECOND: 1}, "b2 cannot run here and dex_x is unticked: b3 alone is owed"
