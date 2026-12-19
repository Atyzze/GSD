from __future__ import annotations

from graph_scale_dynamics.observability import rung_starts
from graph_scale_dynamics.operations import register
from graph_scale_dynamics.reporting import study_tables
from graph_scale_dynamics.research import behaviours

N = 1024


def _cell(mean: float, se: float = 0.01) -> dict:
    return {"mean": mean, "se": se, "seeds": 3, "of": 3}


def _rung(**sides) -> dict:
    return {"n": N, "seeds": 3, **sides}


def _at_cap(seeds: int = 3) -> dict:
    return {"ended_at_cap": {"seeds": seeds, "of": 3}, "moved": {"mean": 0.4, "se": 0.01, "seeds": 3, "of": 3}}


def test_a_start_refused_at_the_cap_keeps_its_end_beside_the_cells_it_has_none_of():
    refused = dict(_at_cap(), refused_rung={"refused": "MEAN_DEGREE_CAP", "seeds": 0, "why": "every seed at the cap"})
    kept = dict(_at_cap(1), mean_degree=_cell(2.0), giant_fraction=_cell(1.0), reach=_cell(30.0))
    summary = rung_starts.block(_rung(empty=refused, given=kept))
    ends = rung_starts.start_ends_of(summary)
    assert ends == {"empty": {"at_cap": [3, 3], "refused": "MEAN_DEGREE_CAP"},
                    "given": {"at_cap": [1, 3], "moved": [0.4, 0.01]}}
    per_start = rung_starts.per_start_of(summary)
    assert set(per_start) == {"given"} and "ends" not in per_start["given"], "the record of now is as it was"
    row = study_tables.rung_row("1", "a" * 64, N, "analysis-5.3.0", summary)
    assert row["per_start"] == per_start and row[study_tables.START_ENDS] == ends


def test_a_rung_whose_starts_say_nothing_of_their_ends_gives_no_record():
    summary = rung_starts.block(_rung(empty={"mean_degree": _cell(2.0)}))
    assert rung_starts.start_ends_of(summary) is None and rung_starts.start_ends_of({"starts_contract": "other"}) is None
    assert study_tables.START_ENDS not in study_tables.rung_row("1", "a" * 64, N, "analysis-5.3.0", summary)


def test_the_shadow_reads_full_where_every_seed_ended_at_the_cap_and_leaves_the_rest_as_916_reads_it():
    cells = {"mean_degree": [32.0, 0.0], "giant_fraction": [1.0, 0.0], "reach": [2.0, 0.0]}
    by_n = {N: {"empty": cells, "given": cells, "square": {"mean_degree": [4.0, 0.0], "giant_fraction": [1.0, 0.0]}}}
    ends = {N: {"empty": {"at_cap": [3, 3]}, "given": {"at_cap": [2, 3]}, "bcc": {"at_cap": [3, 3], "refused": "MEAN_DEGREE_CAP"}}}
    now = behaviours.words(by_n, None)[N]
    shadow = behaviours.shadow_words(by_n, ends, None)[N]
    assert now["empty"] == now["given"] == behaviours.DARK, "916 calls a graph at the cap dark"
    assert shadow["empty"] == shadow["bcc"] == behaviours.FULL and shadow["given"] == now["given"]
    assert shadow["square"] == now["square"] and "bcc" not in now
    assert behaviours.capped({"empty": {"at_cap": [0, 0]}, "x": {}}) == set()


def test_a_reading_read_in_takes_the_ends_of_its_twin_and_the_ends_never_split_two_alike():
    base = {"law": "a" * 64, "n": N, "seed_list": [1, 2, 3], "mean_degree": 2.0, "per_start": {"empty": {"mean_degree": [2.0, 0.0]}}}
    here = dict(base, here=True, start_ends={"empty": {"at_cap": [3, 3]}})
    read_in = dict(base)
    assert register.same_reading(read_in, here), "a reading of now and its shadow are the same reading"
    assert register.shared([here, read_in]) == 1 and read_in["start_ends"] == here["start_ends"]
