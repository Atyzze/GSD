from __future__ import annotations

import pytest

from tests.integration.test_the_fleet_takes_its_work_in_one_order_postgres import _job, _law, folder

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")
__all__ = ["folder"]
BASE = 100_000_000


def test_a_law_whose_chains_run_for_hours_leaves_the_other_workers_to_the_rest_of_the_dex(folder, monkeypatch):
    from graph_scale_dynamics.operations import push_ladder, study_map
    from graph_scale_dynamics.scheduling import longer_runs, pressed, work_groups
    repo, W, _focus, camps, laws = folder
    monkeypatch.setattr(push_ladder, "workers", lambda _repo: 8)
    assert longer_runs.most(repo) == 2, "a quarter of the workers"
    slow = [study_map._insert(repo, camps["seeded"], _law(0.31 + 0.01 * at)) for at in range(4)]
    long_runs = [_job(repo, camps["seeded"], law, 256, priority=2) for law in slow]
    repo.conn.execute(f"UPDATE jobs SET stage='longer_n256_x2048', created_utc='2026-12-23T20:21:00Z' WHERE job_id IN ({','.join('?' for _ in long_runs)})", tuple(long_runs))
    rest = [_job(repo, camps["seeded"], study_map._insert(repo, camps["seeded"], _law(0.41 + 0.01 * at)), 1024, priority=BASE + 1024) for at in range(3)]
    blind = _job(repo, camps["blind"], laws["blind"], 64, priority=BASE + 64)
    repo.set_flag(work_groups.VERIFYING_FLAG, "256")
    taken = [W.claim_simulation_for_owner(repo, f"executor-{i}")["job_id"] for i in range(6)]
    assert set(taken[:2]) <= set(long_runs) and set(taken[2:5]) == set(rest) and taken[5] == blind, (
        "198, 2026-12-23 20:21: sixteen workers of sixteen ran one law at N=256 for hours while 3,432 runs of the rest of the dex waited")
    assert not [row for row in pressed.waiting(repo, campaigns=(camps["seeded"],)) if row["job_id"] in long_runs], "and no run is stopped for one that may not start"
    assert W.claim_simulation_for_owner(repo, "executor-7")["job_id"] in long_runs, "with nothing else to take no worker stands idle"
