from __future__ import annotations

import json

from graph_scale_dynamics.operations import modes, zone_live


class _Repo:
    def __init__(self, rows, mode):
        self.rows, self.mode = rows, mode

    def worker_allocation(self):
        return self.rows

    def get_flag(self, key, default=""):
        return json.dumps(self.mode) if key == modes.FLAG and self.mode else default


def _row(campaign, kind, part, leased, queued, behind=0):
    return {"campaign_id": campaign, "work_group": "N", "design_kind": kind, "focus_part": part, "leased": leased,
            "queued": queued, "behind": behind, "workers_target": None}


def test_the_blind_draw_next_in_line_is_said_held_while_the_fleet_is_in_the_zone_search():
    rows = [_row("1", "blind", None, 0, 591), _row("6", "focus", "S", 6, 0)]
    zone = {"mode": modes.ZONE, "campaigns": ["6"], "laws": [], "why": "S180-C6-G1 is in focus"}
    found = zone_live.order(_Repo(rows, zone))
    assert found["name"] == "the blind draw" and found["queued"] == {"the blind draw": 591}
    assert found["held"] == ("the fleet is in the zone search (S180-C6-G1 is in focus), and the blind draw runs only "
                             "when no zone has work"), "180: \"now on: the blind draw\", 591 queued and not one run of it"
    blind = {"mode": modes.BLIND, "campaigns": ["1"], "laws": [], "why": "no law is pushed and no zone has work"}
    assert "held" not in zone_live.order(_Repo(rows, blind))
    beside = {"mode": modes.PUSH, "campaigns": ["9", "1"], "laws": ["x"], "beside": modes.BLIND, "why": "pushed"}
    assert "held" not in zone_live.order(_Repo(rows, beside)), "beside the N-push the blind ladder does run"
    assert "held" not in zone_live.order(_Repo([_row("10", "focus", "E", 3, 9)], zone))
