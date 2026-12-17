from __future__ import annotations

import sys
from pathlib import Path

from graph_scale_dynamics.reporting import study_tables as T

ROOT = Path(__file__).resolve().parents[2]


def reader():
    sys.path.insert(0, str(ROOT))
    from tools import study_193_reading as R
    return R


def chain(law: str, start: str, n: int, a_node: float, *, campaign: str = "1", at: str = "2026-12-13T01:00:00Z",
          certified: bool = True, ended: str = "completed") -> dict:
    return {"candidate_id": law * 8, "chain": start, "n": n, "seed": 0, "moves": int(a_node * n), "ran": True,
            "ended_at_cap": False, "seed_ended": ended, "certified": certified, "campaign_id": campaign,
            "recorded_utc": at}


def test_r1_counts_as_committed_and_says_why_each_chain_ran_under_its_floor():
    R = reader()
    chains = [chain("a", "bcc", 1024, 128.0, at="2026-12-13T01:00:00Z"),
              chain("a", "bcc", 4096, 32.0, certified=False, ended="ceiling", at="2026-12-13T02:00:00Z"),
              chain("b", "fcc", 1024, 128.0, campaign="6", at="2026-12-13T05:00:00Z"),
              chain("b", "fcc", 4096, 64.0, campaign="4", at="2026-12-13T02:00:00Z"),
              chain("c", "square", 1024, 128.0, campaign="5", at="2026-12-13T05:00:00Z"),
              chain("c", "square", 4096, 64.0, campaign="5", at="2026-12-13T02:00:00Z"),
              chain("d", "empty", 1024, 128.0, at="2026-12-13T01:00:00Z"),
              chain("d", "empty", 4096, 32.0, at="2026-12-13T03:00:00Z"),
              chain("e", "given", 1024, 128.0, at="2026-12-13T01:00:00Z"),
              chain("e", "given", 4096, 16.0, ended="budget", at="2026-12-13T03:00:00Z"),
              chain("f", "cubic", 1024, 64.0), chain("f", "cubic", 4096, 64.0)]
    found = R.r1(chains)
    assert found["holds"] is False and found["read"].startswith("4 of 5 sizes")
    assert found["split"] == {"never passed": 1, "later elsewhere": 1, "later in its campaign": 1, "missed": 1}
    assert found["split_said"].startswith("of the 4 chains under the floor: 1 never passed its certificate")


def test_r1_with_every_size_at_its_floor_holds_and_says_no_chain_is_under_it():
    R = reader()
    found = R.r1([chain("a", "bcc", 1024, 64.0), chain("a", "bcc", 4096, 64.0), chain("a", "bcc", 16384, 128.0)])
    assert found["holds"] is True and found["split_said"] == "no chain under its floor"


def test_the_bundle_keeps_the_floor_each_run_read_beside_its_verdict():
    assert {"floor", "under_its_floor", "floor_asked", "floor_waited"} <= set(T.CHAIN_FIELDS)
    terminal = {"reason": "completed", "floor": 64, "under_its_floor": False,
                "floor_read": {"asked": 3, "waited": 1, "last": {"floor": 64, "waiting": 0}}}
    assert T.floor_of(terminal) == {"floor": 64, "under_its_floor": False, "floor_asked": 3, "floor_waited": 1}
    assert T.floor_of({"reason": "completed"}) == {"floor": None, "under_its_floor": None, "floor_asked": None,
                                                   "floor_waited": None}, "a design that arms no floor says nothing"
    assert T.floor_of(None)["floor"] is None
