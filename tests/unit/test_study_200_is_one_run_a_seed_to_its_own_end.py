from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from graph_scale_dynamics.operations import study_design as SD
from graph_scale_dynamics.scheduling import one_run

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
BABE = "a283415b" + "0" * 56


def _specs(study: str) -> list[dict]:
    from graph_scale_dynamics.operations import campaign_control as control
    now = SD.design_for(ROOT, study)
    return [SD.campaign_spec(now, control.shipped_spec(), SD.entry_of(now, 0), 0), SD.ladder_to(SD.campaign_spec(now, control.shipped_spec(), SD.dex_entry(now), 1), now, SD.verify_level(now))]


def test_200_is_199_with_every_seed_one_run():
    from graph_scale_dynamics.scheduling.campaign import validate_campaign
    was, now = SD.design_for(ROOT, "199"), SD.design_for(ROOT, "200")
    assert {key for key in set(was) | set(now) if was.get(key) != now.get(key)} == {"study", "name", "question", "decided", "ladder", "limits", "search_seeds", "path", "sha256"}
    assert {key: value for key, value in now["ladder"].items() if was["ladder"].get(key) != value} == {"passes": 3}
    assert {key for key in set(was["limits"]) | set(now["limits"]) if was["limits"].get(key) != now["limits"].get(key)} == {one_run.KEY}
    assert not set(now["search_seeds"]) & {seed for study in SD.designed_studies(ROOT) if study != "200" for seed in SD.design_for(ROOT, study).get("search_seeds") or []}
    assert all(validate_campaign(spec) == [] for spec in _specs("200"))


@pytest.mark.parametrize("at", [0, 1], ids=["blind", "dex"])
def test_no_length_and_no_work_ends_a_run_of_200_and_both_end_one_of_199(at):
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    from graph_scale_dynamics.scheduling.rung_eta import job_budget_seconds
    was, now = (one_shot_policy(_specs(study)[at], 64, BABE, {"dynamics": {}}) for study in ("199", "200"))
    assert now["work_budget"] == one_run.NO_LIMIT and now["max_sweeps_multiplier"] == one_run.NO_LENGTH
    assert was["work_budget"] < 10 ** 12 and {key for key in now if now[key] != was.get(key)} == {"work_budget", "max_sweeps_multiplier", "required_consecutive_passes"}
    assert (was["required_consecutive_passes"], now["required_consecutive_passes"]) == (2, 3), "it looks once more, at twice the sweeps, before it calls a graph settled"
    assert job_budget_seconds({"spec": {"execution": {"one_shot": now}}}) is None and job_budget_seconds({"spec": {"execution": {"one_shot": was}}}) > 1


def test_a_run_with_no_limit_needs_the_rule_that_ends_it():
    from graph_scale_dynamics.scaleflow import settled
    assert one_run.problems({}) == [] and one_run.problems({one_run.KEY: one_run.CONTRACT, settled.KEY: settled.CONTRACT}) == []
    assert "ends only where its graph has settled" in one_run.problems({one_run.KEY: one_run.CONTRACT})[0]
    assert one_run.problems({one_run.KEY: True})


def test_its_criterion_stands_on_its_design_and_names_its_reader():
    from graph_scale_dynamics.domain.science_identity import READER_FILES
    from tools import study_200_reading as T
    criterion = json.loads((READINGS / "study_200_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((ROOT / criterion["design"]).read_bytes()).hexdigest()
    assert set(criterion["predictions"]) == set(T.BARS) and "tools/study_200_reading.py" in READER_FILES


def test_one_run_recorded_before_its_end_fails_the_first_bar():
    from tools import study_200_reading as T

    def row(**more) -> dict:
        return dict({"candidate_id": BABE, "n": 64, "chain": "empty", "seed": 1, "ran": True, "moves": 640, "seconds": 2.0, "engine": "vector", "random_source": "mt19937"}, **more)
    assert T.y1([])["holds"] is None and T.y1([row(certified=True), row(seed=2, ended_at_cap=True)])["holds"] is True
    found = T.y1([row(certified=True), row(seed=2, seed_ended="budget")])
    assert found["holds"] is False and found["early"] == [[BABE, 64, "empty", 2, "budget"]]
    told = T.reported([row(certified=True)], [{"job_id": "a"}, {"job_id": "a"}, {"job_id": "b"}])
    assert told["runs_by_turns"] == {"1": 1, "2": 1} and told["sources"] == {"mt19937": 1}


def test_what_is_said_at_the_start_names_no_budget_that_ends_a_run():
    from graph_scale_dynamics.scheduling import limits, one_run, reach
    for spec in _specs("200"):
        assert one_run.SAID in limits.describe(spec) and "budget" not in limits.describe(spec)
        assert "priced at first (no run ends for it)" in reach.describe(spec) and "budget in work" not in reach.describe(spec)
    assert "budget in work" in reach.describe(_specs("199")[0]) and "would not fit its rung's budget" in limits.describe(_specs("199")[0])
