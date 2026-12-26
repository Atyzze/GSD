from __future__ import annotations

import json
import shutil
import subprocess
from copy import deepcopy
from pathlib import Path

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.operations import hand_fed, law_names

ROOT = Path(__file__).resolve().parents[2]
BABE = "a283415b10db0ffe8669e64a137ad31828519a342b2750888fdd4fca3b77babe"
CARD = {"terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 5.0, "scale": "one"}}, {"op": "induced_square_count", "params": {}, "coeff": {"c0": -6.0, "scale": "one"}},
                  {"op": "square_edge_overlap", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}],
        "dynamics": {"beta": 4.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}}


def changed(change, spec=CARD) -> dict:
    out = dict(deepcopy(spec), dsl_version=2)
    change(out)
    return out


def named(change=lambda law: None, spec=CARD) -> str:
    found = changed(change, spec)
    assert dsl.validate(found, complexity_budget=99) == []
    return dsl.fingerprint(found)


def runs(**given):
    return lambda law: law["dynamics"].update(given)


def weighs(at: int, **coeff):
    return lambda law: law["terms"][at].update(coeff=coeff)


def term(op: str, c0: float):
    return lambda law: law["terms"].append({"op": op, "params": {}, "coeff": {"c0": c0, "scale": "one"}})


def test_what_the_card_does_not_show_is_no_part_of_the_name():
    for same in (runs(sweeps=30), runs(sweeps=500), runs(kind="equilibrium"), lambda law: law.update(init="empty"), lambda law: law["terms"].reverse(), term("triangle_count", 0),
                 runs(local_move="toggle"), runs(beta=4)):
        assert named(same) == named() == BABE


@pytest.mark.parametrize("one, other", [
    (weighs(0, c0=5, scale="power", p=0), weighs(0, c0=5, scale="one")), (weighs(0, c0=5, scale="power", p=-1), weighs(0, c0=5, scale="inv_N")),
    (weighs(0, c0=5, scale="power", p=-0.5), weighs(0, c0=5, scale="inv_sqrt_N")), (runs(move_mix={"add": 0.5, "delete": 0.5, "swap": 0}), runs(move_mix={"add": 0.5, "delete": 0.5})),
    (runs(zero_temperature=True, beta=4), runs(zero_temperature=True, beta=0.2)),
    (runs(beta_scale={"scale": "power", "p": -1}), runs(beta_scale={"scale": "inv_N"})), (runs(beta_scale={"scale": "power", "p": -0.5}), runs(beta_scale={"scale": "inv_sqrt_N"})),
    (runs(beta_scale={"scale": "plus_log_N", "r": 0}), runs(beta_scale={"scale": "one"}))])
def test_one_law_written_in_two_ways_has_one_name(one, other):
    assert named(one) == named(other)


def test_what_the_card_shows_is_all_part_of_the_name():
    names = [named(change) for change in (
        lambda law: None, weighs(0, c0=5.5, scale="one"), weighs(0, c0=5, scale="inv_N"), lambda law: law["terms"][0]["params"].update(k=6), term("triangle_count", 1), runs(beta=4.5),
        runs(zero_temperature=True), runs(beta_scale={"scale": "log_N"}), runs(beta_scale={"scale": "plus_log_N", "r": 0.5}), runs(locality=0.25), runs(move_mix={"add": 0.4, "delete": 0.45, "swap": 0.15}), runs(move_mix={"add": 0.5, "delete": 0.5}))]
    assert len(set(names)) == len(names)


def test_every_law_that_was_named_with_its_run_keeps_its_name():
    old = dict(deepcopy(CARD), dsl_version=1, init="empty", dynamics=dict(CARD["dynamics"], kind="equilibrium", sweeps=250))
    assert dsl.fingerprint(old) == named(), "at the sweeps every law is now looked at from, the two rules give one name"
    longer = dict(old, dynamics=dict(old["dynamics"], sweeps=30))
    assert dsl.fingerprint(longer) != named() == law_names.today(longer)
    assert dsl.normalize(longer)["dsl_version"] == 1 and dsl.fingerprint(dsl.normalize(longer)) == dsl.fingerprint(longer)
    held = json.loads((ROOT / "graph_scale_dynamics/resources/hand_fed/known_answers.json").read_text())["laws"]
    assert all(dsl.fingerprint(row["spec"]) == dsl.fingerprint(dsl.normalize(row["spec"])) for row in held if "spec" in row)


def test_a_cooling_is_not_taken_for_a_part_of_a_law():
    law = changed(runs(cooling={"from_beta": 1.0, "over_sweeps": 100}))
    assert dsl.validate(law, complexity_budget=99) == ["dynamics.cooling is how a law is run, not a part of it: give it to its runs"]
    old = dict(law, dsl_version=1, init="empty", dynamics=dict(law["dynamics"], kind="equilibrium", sweeps=250))
    assert dsl.validate(old, complexity_budget=99) == [] and dsl.normalize(old)["dynamics"]["cooling"] == {"from_beta": 1.0, "over_sweeps": 100}


def test_a_file_that_says_only_what_the_card_shows_is_read_in_under_that_name():
    assert hand_fed.law_of(CARD)["law"] == named()
    old = dict(CARD, dsl_version=1, init="empty", dynamics=dict(CARD["dynamics"], kind="equilibrium", sweeps=30))
    assert hand_fed.law_of(old)["law"] == dsl.fingerprint(old) != named(), "a file from before the rule still gives the name it was saved under"


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_the_file_a_card_saves_says_no_more_than_the_card_and_gives_the_same_name_back(tmp_path):
    from graph_scale_dynamics.research import heat_bath_beside
    old = dict(CARD, dsl_version=1, init="empty", dynamics=dict(CARD["dynamics"], kind="equilibrium", sweeps=250))
    laws = [old, *(changed(change) for change in (runs(sweeps=30), runs(sweeps=250, zero_temperature=True, beta=4), term("triangle_count", 0), weighs(0, c0=5, scale="power", p=-1))),
            *heat_bath_beside.drawn(60, 5, zero_temperature=False), *heat_bath_beside.drawn(20, 6, zero_temperature=True),
            *(dict(old, **change) for change in ({"dynamics": dict(old["dynamics"], sweeps=30)}, {"dynamics": dict(old["dynamics"], zero_temperature=True)}, {"dynamics": dict(old["dynamics"], move_mix={"add": 0.5, "delete": 0.5, "swap": 0})},
                                               {"terms": changed(term("triangle_count", 0))["terms"]}, {"terms": changed(weighs(0, c0=5, scale="power", p=-1))["terms"]}, {"dynamics": dict(old["dynamics"], beta_scale={"scale": "power", "p": -1.0})})),
            dict(old, dynamics=dict(old["dynamics"], beta_scale={"scale": "log_N"}))]
    given = tmp_path / "laws.json"
    given.write_text(json.dumps(laws))
    ui = ROOT / "graph_scale_dynamics" / "resources" / "ui"
    done = subprocess.run([shutil.which("node"), str(ROOT / "tests" / "ui" / "law_file_check.js"), str(ui), str(given)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-2000:]
    files = json.loads(done.stdout)
    assert [hand_fed.law_of(spec)["law"] for spec in files] == [dsl.fingerprint(spec) for spec in laws]
    assert files[0] == CARD, "babe's file: its terms, its temperature and its moves"
    assert all("sweeps" not in spec["dynamics"] and "init" not in spec for spec in files[:5]) and all(spec["dsl_version"] == 1 and "sweeps" in spec["dynamics"] for spec in files[-7:-1])
    assert files[-1]["dynamics"]["beta_scale"] == {"scale": "log_N"} and "sweeps" not in files[-1]["dynamics"]


def test_a_blind_search_names_its_laws_by_the_rule_its_grid_asks_for():
    import random
    from graph_scale_dynamics.services.proposer import blind
    whitelist = ["degree_anchor", "square_count", "triangle_count"]
    before, now = (blind.blind_law(random.Random(7), whitelist, grid) for grid in ({}, {"dsl_version": 2}))
    assert before["dsl_version"] == 1 and now == dict(before, dsl_version=2), "the draws are the same, a campaign that says nothing goes on as it began"
    assert blind.validate_grid(dict(blind.DEFAULT_GRID, dsl_version=2)) == [] and blind.validate_grid(dict(blind.DEFAULT_GRID, dsl_version=3)) != []
