from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.db import lane_yield
from graph_scale_dynamics.domain.model import LANE_YIELD_REASON, MODE_YIELD_REASON
from graph_scale_dynamics.operations import modes
from graph_scale_dynamics.services.worker import main as worker

LADDER = (64, 256, 1024, 4096, 16384, 65536, 262144, 1048576)
FIRST, BESIDE, OFF = "z7", "z8", "z9"


class _Rows:
    def __init__(self, row):
        self.row = row

    def fetchone(self):
        return self.row

    def fetchall(self):
        return [] if self.row is None else [self.row]


class _Queue:
    def __init__(self, repo):
        self.repo = repo

    def execute(self, sql, args=()):
        if not sql.startswith("SELECT job_id, n FROM jobs WHERE campaign_id=? AND candidate_id=?"):
            return _Rows(None)
        campaign, law = str(args[0]), str(args[1])
        queued = self.repo.queued
        if queued is None or campaign != "11" or queued["candidate_id"] != law:
            return _Rows(None)
        return _Rows({"job_id": queued["job_id"], "n": queued["n"]})


class _Fleet:
    def __init__(self, side_to):
        self.flag = json.dumps({"mode": "push", "campaigns": ["11", "5", "10"], "laws": [FIRST, BESIDE],
                                "beside": "zone", **({"side_to": side_to} if side_to else {})})
        self.queued, self.conn = None, _Queue(self)

    def get_flag(self, name, default=None):
        return self.flag if name == modes.FLAG else default

    def claim_job(self, owner, kinds, **found):
        return dict(self.queued, lease_generation=1) if self.queued and found.get("job_id") == self.queued["job_id"] else None


def _claimed(repo, law, n) -> bool:
    repo.queued = {"job_id": f"{law}-{n}", "campaign_id": "11", "candidate_id": law, "n": n, "kind": "simulate"}
    return worker.claim_depth_for_owner(repo, "executor-5") is not None


@pytest.mark.parametrize("side_to", [65536, 262144, None])
def test_a_run_the_claim_takes_is_never_one_the_stop_sends_back(monkeypatch, side_to):
    monkeypatch.setattr(worker, "_admitted", lambda *_a, **_k: True)
    repo = _Fleet(side_to)
    taken = {}
    for law in (FIRST, BESIDE, OFF):
        for n in LADDER:
            claimed = _claimed(repo, law, n)
            stays = lane_yield.mode_yield_reason(repo, dict(repo.queued)) is None
            assert claimed == stays, (
                f"{law} at N={n:,} with side_to {side_to}: claimed {claimed}, left running {stays}. On study 183 the "
                f"claim took S183-Z8-G0 at 16,384 and the stop sent it back two seconds later, for 68 minutes")
            taken[(law, n)] = claimed
    most = side_to or 4096
    assert all(taken[(FIRST, n)] for n in LADDER), "the first law of the list runs at every size"
    assert [n for n in LADDER if taken[(BESIDE, n)]] == [n for n in LADDER if n <= most], (
        "a law beside it runs to the size the study's design gives, and below 16,384 where it gives none")
    assert not any(taken[(OFF, n)] for n in LADDER), "a law that is not on the list is not the push's to run"


def test_the_rule_in_words():
    order = {"laws": [FIRST, BESIDE], "side_to": 65536}
    assert modes.pushed_may_run(order, FIRST, 4194304) and modes.pushed_may_run(order, BESIDE, 65536)
    assert not modes.pushed_may_run(order, BESIDE, 262144) and not modes.pushed_may_run(order, OFF, 64)
    assert modes.pushed_may_run({"laws": []}, OFF, 64), "no list: nothing of the push is held back"
    assert modes.side_to({"side_to": None}) == 16383 == modes.side_to(None)


def test_a_seed_that_gave_its_slot_to_the_mode_rests_before_it_is_claimed_again():
    assert lane_yield.release_defer_seconds(MODE_YIELD_REASON) == lane_yield.MODE_YIELD_REST_SECONDS == 60, (
        "it was claimed again at once: nothing broke a claim and a stop that disagreed")
    assert lane_yield.release_defer_seconds(LANE_YIELD_REASON) == lane_yield.park_seconds()
    assert lane_yield.release_defer_seconds(None) is None and lane_yield.release_defer_seconds("fleet stopped") is None
