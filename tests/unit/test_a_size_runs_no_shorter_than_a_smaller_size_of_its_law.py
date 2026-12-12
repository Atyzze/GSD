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


class _Repo:
    def __init__(self, most):
        self.conn, self.asked = self, []
        self.most = most

    def execute(self, sql, args):
        self.asked.append(args)
        return self

    def fetchone(self):
        return {"most": self.most}


def test_the_floor_is_armed_by_the_design_and_read_from_the_law_s_own_smaller_sizes():
    armed = {"limits": {F.KEY: 1024}}
    repo = _Repo(16)
    assert F.floor_of(repo, armed, "law", 65536) == 16 and repo.asked == [("law", 1024, 65536)]
    assert F.floor_of(_Repo(16), {"limits": {}}, "law", 65536) is None, "a design that names no size runs as before"
    assert F.floor_of(_Repo(16), armed, "law", 1024) is None, "the size it is armed from has no floor of its own"
    assert F.floor_of(_Repo(1), armed, "law", 4096) is None and F.floor_of(_Repo(None), armed, "law", 4096) is None
    assert F.armed_from({"limits": {F.KEY: True}}) is None
    floored = F.floored({"max_sweeps_multiplier": 8}, 16)
    assert floored == {"max_sweeps_multiplier": 16, "min_sweeps_multiplier": 16}, "the ceiling never stands under it"
