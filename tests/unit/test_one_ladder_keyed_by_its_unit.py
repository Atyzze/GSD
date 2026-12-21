from __future__ import annotations

from types import SimpleNamespace

import pytest

from graph_scale_dynamics.decisions import every_chain as EC
from graph_scale_dynamics.decisions.engine import RUN_NEXT, STOP, Decision, Rung
from graph_scale_dynamics.observability import two_chains as T
from graph_scale_dynamics.scheduling import job_creation as J

SPEC = {"sampling_contract": {"given_starts": [{"name": "random"}, {"name": "square"}, {"name": "fcc"}]}}
BLIND = SimpleNamespace(blind_draw=True)
CLASSING = SimpleNamespace(blind_draw=False)


def _rungs(*sizes: int) -> list:
    return [Rung(n=n, mean_degree=3.0) for n in sizes]


def _decision(action=RUN_NEXT, rule="probe_unsettled", next_n=1024) -> Decision:
    return Decision(law="a" * 16, action=action, rule=rule, reason="r", at_n=256, next_n=next_n, facts={})


def test_a_run_is_asked_for_the_starts_named_and_no_other_in_the_campaign_s_order():
    assert J.starts_asked(SPEC, None) == ("empty", "given", "square", "fcc"), "no list: every start, a run each"
    assert J.starts_asked(SPEC, ["fcc"]) == ("fcc",), "no start brings another with it"
    assert J.starts_asked(SPEC, ["fcc", "random"]) == ("given", "fcc")
    with pytest.raises(ValueError, match="no start of this campaign is named honeycomb"):
        J.starts_asked(SPEC, ["honeycomb"])
    one_shot = {"work_budget": 7, "given_start": {"name": "random"}, "more_given": [{"name": "square"}, {"name": "fcc"}]}
    assert J.of_one_start(one_shot, "fcc") == {"work_budget": 7, "only": "fcc", "more_given": [{"name": "fcc"}]}
    assert J.of_one_start(one_shot, "given") == {"work_budget": 7, "only": "given", "given_start": {"name": "random"}}
    assert J.of_one_start(one_shot, "empty") == {"work_budget": 7, "only": "empty"}


def test_in_the_blind_draw_the_next_size_is_bought_for_the_starts_still_climbing():
    chains = {"empty": _rungs(64, 256), "random": _rungs(64, 256), "square": _rungs(64, 256), "fcc": _rungs(64)}
    assert EC.climbing(chains, BLIND) == ["empty", "random", "square"]
    bought = EC.with_the_starts_climbing(_decision(), chains, BLIND)
    assert bought.facts["starts"] == ["empty", "random", "square"] and bought.next_n == 1024


def test_a_start_list_is_set_only_where_a_start_has_stopped_in_the_blind_draw():
    every = {"empty": _rungs(64, 256), "random": _rungs(64, 256), "square": _rungs(64, 256), "fcc": _rungs(64, 256)}
    stopped = dict(every, fcc=_rungs(64))
    assert EC.climbing(every, BLIND) is None, "every start climbs: a whole seed"
    assert EC.climbing(stopped, CLASSING) is None, "in classing every start runs as before"
    assert EC.climbing({"empty": [], "random": [], "square": [], "fcc": []}, BLIND) is None, "the first size"
    assert "starts" not in EC.with_the_starts_climbing(_decision(rule="longer_chain"), stopped, BLIND).facts, (
        "a longer chain runs the starts its seeds ran")
    assert "starts" not in EC.with_the_starts_climbing(_decision(action=STOP, next_n=None), stopped, BLIND).facts
    assert "starts" not in EC.with_the_starts_climbing(_decision(next_n=256), stopped, BLIND).facts, (
        "more seeds at the size read are seeds of that size, as its others")
    assert EC.climbing(dict(stopped, empty=[Rung(n=64, mean_degree=3.0, refused={"refused": "AT_CEILING"})]),
                       BLIND, 256) is None, "a chain from empty read at no size buys no list"


def test_where_every_other_start_stopped_the_next_size_runs_the_start_from_empty_alone():
    chains = {"empty": _rungs(64, 256), "random": _rungs(64), "square": _rungs(64), "fcc": _rungs(64)}
    assert EC.climbing(chains, BLIND, 1024) == ["empty"]
    assert J.starts_asked(SPEC, EC.climbing(chains, BLIND, 1024)) == ("empty",), "the random start stopped and is not run"


def _seed(n: int, chains=("empty", "given", "square", "fcc")) -> dict:
    census = {"n": n, "edges": 2 * n, "largest_component": {"size": n}}
    return {"health": {"n": n, "rung_terminal": {"reason": "completed", "passes_in_a_row": 2}},
            "census": {name: dict(census) for name in chains},
            "chain_probes": {name: {"d_s": {"valid": True, "value": 2.0, "se": 0.05}} for name in chains
                             if name != "empty"}}


def test_a_start_is_read_from_the_seeds_that_ran_it():
    state = {"terminal": True, "classification": "EQUILIBRATED_ACTIVE", "history": [], "failures": []}
    rows = {1024: [_seed(1024), _seed(1024), _seed(1024, ("empty", "given", "square"))]}
    for spec in (SPEC, dict(SPEC, study_design={"kind": "blind"})):
        cells = EC.chain_cells(spec, rows, {1024: state})
        assert cells["fcc"][1024]["measurement_seed_count"] == 2, "the two seeds that ran it"
        assert cells["square"][1024]["measurement_seed_count"] == 3


def test_a_start_s_side_counts_the_seeds_that_ran_it():
    measurements = [{"n": 1024, "seed": s, "metrics": _seed(1024, ("empty", "given", "square") if s == 3 else
                                                         ("empty", "given", "square", "fcc"))} for s in (1, 2, 3)]
    rung = T.chains_per_rung(measurements, SPEC["sampling_contract"]["given_starts"])["rungs"][0]
    assert rung["more_given"]["fcc"]["d_s"]["of"] == 2 and rung["more_given"]["square"]["d_s"]["of"] == 3
