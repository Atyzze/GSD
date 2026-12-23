from __future__ import annotations

import json
import math
from pathlib import Path
from types import SimpleNamespace

from graph_scale_dynamics.operations import campaign_control as control
from graph_scale_dynamics.operations import study_design as SD
from graph_scale_dynamics.scheduling import spent_budgets as B
from graph_scale_dynamics.scheduling.limits import work_budget, work_unit

ROOT = Path(__file__).resolve().parents[2]
PARTS = {"moves": 1000, "evaluations": 500, "changes": 10, "lists": 300, "entries": 900, "tests": 400}


def _law(zero: bool = False) -> dict:
    return {"dynamics": {"sweeps": 30, "beta": 1.0, **({"zero_temperature": True} if zero else {})}}


def _spec() -> dict:
    now = SD.design_for(ROOT, "197")
    return SD.campaign_spec(now, control.shipped_spec(), SD.entry_of(now, 0), 0)


def _repo(rows: dict[int, list[tuple[str, bool]]]):
    held = [{"n": n, "chains_json": json.dumps([{"run_ended": ended, "certified": rested, "parts": PARTS}])}
            for n, seeds in sorted(rows.items(), reverse=True) for ended, rested in seeds]
    return SimpleNamespace(conn=SimpleNamespace(execute=lambda _sql, asked: SimpleNamespace(fetchall=lambda: [row for row in held if row["n"] < asked[2]])))


SPENT, RESTED, CAPPED = ("budget", False), ("completed", True), ("mean_degree_cap", False)


def test_a_start_none_of_whose_seeds_rested_runs_about_as_long_as_named_at_the_next_size():
    from graph_scale_dynamics.scaleflow.one_shot import units_of
    spec = _spec()
    assert B.asked(spec) == 64
    a_move = units_of(PARTS, work_unit(spec)["weights"]) / PARTS["moves"]
    found = B.kept(_repo({64: [SPENT] * 3}), spec, _law(), "law", "empty", 4096)
    assert found["still_moving_at"] == 64 and found["work_budget"] == math.ceil(1.5 * a_move * 64 * 30 * 4096) < work_budget(spec, 4096)
    dear = B.kept(_repo({64: [SPENT] * 3}), spec, dict(_law(), dynamics={"sweeps": 10**6}), "law", "empty", 4096)
    assert dear["work_budget"] == work_budget(spec, 4096), "never more than the size's own"


def test_a_start_with_a_seed_at_rest_a_law_at_zero_temperature_and_a_design_that_does_not_ask_keep_the_size_s_own():
    spec = _spec()
    assert B.kept(_repo({64: [SPENT, SPENT, RESTED]}), spec, _law(), "law", "empty", 256) == {}
    assert B.kept(_repo({64: [SPENT] * 3, 256: [RESTED] * 3}), spec, _law(), "law", "empty", 1024) == {}, "the size directly below says it"
    assert B.kept(_repo({64: [CAPPED] * 3}), spec, _law(), "law", "empty", 256) == {} and B.kept(_repo({}), spec, _law(), "law", "empty", 64) == {}
    assert B.kept(_repo({64: [SPENT] * 3}), spec, _law(zero=True), "law", "empty", 256) == {}
    was = SD.design_for(ROOT, "196")
    before = SD.campaign_spec(was, control.shipped_spec(), SD.entry_of(was, 0), 0)
    assert B.asked(before) == 0 and B.kept(_repo({64: [SPENT] * 3}), before, _law(), "law", "empty", 256) == {}
    assert B.problems({B.KEY: 0}) and B.problems({B.KEY: True}) and not B.problems({B.KEY: 64}) and not B.problems({})
