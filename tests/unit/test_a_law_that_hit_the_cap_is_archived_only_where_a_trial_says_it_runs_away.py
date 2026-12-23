from __future__ import annotations

from graph_scale_dynamics.operations import cap_trials as C
from graph_scale_dynamics.operations import retired
from tests.unit.test_a_law_with_nothing_left_to_read_is_kept_as_a_record_and_not_run_again import DARK, EMPTY, LAW, LAW_SPEC, N, STARTS, _all, _row, _run


def _apart(monkeypatch, trial: dict | None) -> dict:
    monkeypatch.setattr(C, "trials", lambda: {} if trial is None else {LAW: trial})
    rows = [_row(_all(EMPTY, given=DARK))]
    runs = [_run(start, capped=start == "given", seed=seed) for start in STARTS for seed in (1, 2, 3)]
    return retired.kept_apart({LAW: {"law": LAW, "spec": LAW_SPEC}}, rows, runs)


def test_with_no_trial_nobody_knows_and_the_law_stays(monkeypatch):
    assert _apart(monkeypatch, None) == {}
    assert C.keeps(LAW, ["given"], N) == "not in the archive: given hit the degree cap at N=4,096, and no trial with the cap lifted says yet how it ends"


def test_a_trial_that_ends_the_same_sends_it_to_the_archive_and_one_that_does_not_keeps_it(monkeypatch):
    away = {"same": True, "starts": {"given": {"at_96": True, "mean_degree": 96.0, "largest_degree": 120}}}
    found = _apart(monkeypatch, away)[LAW]
    assert retired.archived({retired.KEY: found}) and found["starts"]["given"] == "full"
    settles = {"same": False, "starts": {"given": {"at_96": False, "mean_degree": 34.0, "largest_degree": 90}}}
    assert _apart(monkeypatch, settles) == {} and "given ended otherwise" in C.keeps(LAW, ["given"], N)


def test_a_start_that_gathers_on_one_node_has_not_shown_its_end():
    hub = {"bcc": {"at_96": True, "mean_degree": 96.0, "largest_degree": 464}}
    assert not C.same(hub) and C.same({"bcc": dict(hub["bcc"], largest_degree=200)}) and not C.same({"bcc": dict(hub["bcc"], at_96=False, largest_degree=200)})


def test_a_start_is_at_the_cap_where_half_of_its_seeds_are():
    runs = [_run("given", capped=seed < 3, seed=seed) for seed in (1, 2, 3)] + [_run("bcc", capped=seed < 2, seed=seed) for seed in (1, 2, 3)] + [_run("fcc", n=1024, capped=True)]
    assert C.at_the_cap(runs, N) == {LAW: ["given"]}


def test_the_trials_of_the_tree_say_which_laws_of_dex_195_come_back():
    found = C.trials()
    assert len(found) == 174 and all(trial["same"] == C.same(trial["starts"]) for trial in found.values())
    back = {law[:4] for law, trial in found.items() if not trial["same"]}
    assert {"7f84", "ce72", "4b7c", "6d0a", "ceed", "1d94", "58cf", "5d62", "7ed4"} <= back, "the nine the operator was told of"
    assert "323f" in back, "and one the engine tried here: from random it thins out to a star"
