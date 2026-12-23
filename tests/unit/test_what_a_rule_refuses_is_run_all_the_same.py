from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from tools import rule_check as R

READINGS = Path(__file__).resolve().parents[2] / "graph_scale_dynamics/resources/readings"


@pytest.mark.parametrize("rule", ["no_sparse_phase", "unbounded_below", R.SIGN, R.KEPT])
def test_a_law_is_drawn_for_the_rule_that_refuses_it(rule):
    from graph_scale_dynamics.services.proposer import blind
    laws = R.drawn(3, rule, True, 5)
    assert [law["refused_by"] for law in laws] == [rule] * 5
    for law in laws:
        problem = blind.validity_problem(R.bare(law), complexity_budget=7, sampler=blind.SAMPLER_631)
        assert problem == (None if rule in (R.SIGN, R.KEPT) else rule)
        assert R.zero_temperature(law)


def test_the_engine_ends_a_law_of_one_term_where_the_formula_says():
    law = R.normalize({"dsl_version": 1, "init": "empty", "terms": [{"op": "degree_anchor_abs", "params": {"k": 5},
                       "coeff": {"c0": 1.0, "scale": "one"}}], "dynamics": {"kind": "equilibrium", "beta": 1.0, "sweeps": 30,
                       "zero_temperature": True, "move_mix": {"add": 0.35, "delete": 0.35, "swap": 0.3}}})
    found = R.of_known(law, {"n": 256, "sweeps": 120, "starts": ["empty", "square"]})
    assert found["told"] == {"degree": 5.0, "cap": False, "one_hill": True} and all(found["right"].values())


def test_a_share_is_judged_by_its_interval():
    assert R.share(0, 300)["high"] < 0.0125 and R.share(12, 100)["low"] > 0.05 and R.share(0, 0) == {"of": 0}


def test_the_reading_is_judged_by_the_criterion_that_was_committed_before_it():
    criterion = json.loads((READINGS / "rule_check_criterion.json").read_text(encoding="utf-8"))
    sha = hashlib.sha256((READINGS / "rule_check_criterion.json").read_bytes()).hexdigest()
    names = [cell["name"] for cell in criterion["cells"]]
    for held in READINGS.glob("rule_check_judged*.json"):
        found = json.loads(held.read_text(encoding="utf-8"))
        assert found["criterion_sha256"] == sha and found["judged"] == R.judged(criterion, found["cells"])
        assert sorted([*found["cells"], *found["not_run"]]) == sorted(names), "a cell not run is named"
