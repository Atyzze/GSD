from __future__ import annotations

import copy

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.research import behaviours
from graph_scale_dynamics.research import landscape as L

N = 4096
STARTS = behaviours.order()


def _spec(i: int, *more: dict) -> dict:
    return dsl.normalize({"dsl_version": 1, "init": "empty", "terms": [
        {"op": "edge_count", "params": {}, "coeff": {"c0": 1.0 + i, "scale": "one"}}, *more],
        "dynamics": {"kind": "equilibrium", "beta": 1.0, "move_mix": {"add": 0.25, "delete": 0.25, "swap": 0.5}, "sweeps": 30}})


def _empty(degree: float = 0.0) -> dict:
    return {"mean_degree": [degree, 0.0], "giant_fraction": [1.0 / N, 0.0]}


def _dark(d_s: float = 5.0) -> dict:
    return {"mean_degree": [6.0, 0.01], "giant_fraction": [1.0, 0.0], "reach": [5.0, 0.01], "d_s": [d_s, 0.05], "d_V": [5.0, 0.05]}


def _line() -> dict:
    return {"mean_degree": [2.0, 0.001], "giant_fraction": [1.0, 0.0], "reach": [900.0, 5.0], "d_s": [1.01, 0.01], "d_V": [1.02, 0.01]}


def _row(law: str, ends: dict, *, study: str, seeds=(1, 2, 3), n: int = N, **more) -> dict:
    return {"law": law, "n": n, "source": f"study {study}'s folder", "campaign_id": "1", "folder": study, "study": study,
            "seeds": len(seeds), "seed_list": list(seeds), "per_start": ends, **more}


def _run(law: str, *, study: str, seed: int = 1, moves: int = 1920 * N, edges: int = 10, start: str = "empty", n: int = N, **more) -> dict:
    return {"law": law, "n": n, "seed": seed, "replicate": 0, "chain": start, "init": start, "moves": moves, "accepted_moves": 7,
            "final_edges": edges, "peak_edges": edges, "max_degree": 3, "work_units": 99, "termination": None, "ran": True,
            "source": f"study {study}'s folder", "campaign_id": "1", "folder": study, "study": study, **more}


def _dex(name: str, specs: dict, rows: list[dict]) -> dict:
    readings: dict = {}
    for row in rows:
        readings.setdefault(row["law"], []).append(row)
    return {"name": name, "made_utc": None, "laws": {law: {"spec": spec, "codes": []} for law, spec in specs.items()}, "readings": readings}


def _compared(before, after, runs=(), runs_after=()):
    return L.said(L.compared(before, after, list(runs), list(runs_after), rows_of=lambda part, law: part["readings"].get(law) or []))


def _world(laws: int = 40, ends=lambda i: _empty()):
    specs = {dsl.fingerprint(_spec(i)): _spec(i) for i in range(laws)}
    rows = [_row(law, {start: ends(i) for start in STARTS}, study=study, seeds=seeds)
            for i, law in enumerate(specs) for study, seeds in (("1", (1, 2, 3)), ("2", (4, 5, 6)))]
    return specs, rows


def _new_term(specs: dict, c0: float) -> dict:
    term = {"op": "twist", "params": {}, "coeff": {"c0": c0, "scale": "one"}}
    return {law: dict(spec, terms=[*spec["terms"], term]) for law, spec in specs.items()}


def _with_the_term(specs: dict, c0: float) -> tuple[dict, dict]:
    changed = {law: spec for law, spec in _new_term(specs, c0).items()}
    return {f"{law[:40]}{c0:g}".ljust(64, "t"): spec for law, spec in changed.items()}, {law: f"{law[:40]}{c0:g}".ljust(64, "t") for law in specs}


def test_the_same_rules_run_again_change_nothing():
    specs, rows = _world()
    runs = [_run(law, study="1") for law in specs]
    again = [dict(run, again=[{"source": "study 3's folder", "campaign_id": "1", "folder": "3"}]) for run in runs]
    after = _dex("after", specs, rows + [_row(law, {start: _empty() for start in STARTS}, study="3") for law in specs])
    made = _compared(_dex("before", specs, rows), after, runs, again)
    assert made["zero"]["ok"] is True and made["zero"]["runs"] == 40 and made["run_after"] == 40
    at = made["by_n"][N]["words"]
    assert (at["laws"], at["laws_moved"], at["starts"], at["chance"]["laws"]) == (40, 0, 320, 40)
    assert made["verdict"] == {"state": L.NOTHING, "why": []}
    assert made["headline"].startswith("Nothing changed. All 320 starts of the 40 laws read both ways at N=4,096 end as before")
    assert made["lines"][0] == "Both dexes ran the same rules." and "40 runs of 40 laws made again" in made["lines"][1]


def test_a_new_term_at_zero_that_does_not_repeat_the_old_runs_stops_the_page():
    specs, rows = _world()
    at_zero, name = _with_the_term(specs, 0.0)
    runs = [_run(law, study="1") for law in specs]
    mine = [_run(name[law], study="3", edges=11 if i == 5 else 10) for i, law in enumerate(specs)]
    after = _dex("after", {**specs, **at_zero}, rows + [_row(name[law], {start: _line() for start in STARTS}, study="3") for law in specs])
    made = _compared(_dex("before", specs, rows), after, runs, mine)
    assert made["zero"]["runs"] == 40 and made["zero"]["same"] == 39 and made["zero"]["with_the_term_at_zero"] == ["twist"]
    assert made["zero"]["differ"][0]["what"] == {"final_edges": ["10", "11"], "peak_edges": ["10", "11"]}
    assert made["verdict"]["state"] == L.BROKEN and made["by_n"] == {} and made["headline"].startswith("Stop here: 1 of 40 runs")


def test_a_term_that_moves_laws_is_found_and_says_which_moved_to_what():
    specs, rows = _world()
    at_zero, _names = _with_the_term(specs, 0.0)
    strong, name = _with_the_term(specs, 0.7)
    rows_after = [_row(name[law], {start: _line() if i < 12 else _empty() for start in STARTS}, study="3") for i, law in enumerate(specs)]
    below = [_row(law, {start: _line() for start in STARTS}, study="3", n=1024) for law in strong]
    made = _compared(_dex("before", specs, rows), _dex("after", {**specs, **at_zero, **strong}, rows + rows_after + below),
                     [_run(law, study="1") for law in specs], [_run(law, study="3") for law in strong])
    assert made["new_terms"] == {"twist": 80} and made["zero"]["ok"] is None
    at = made["by_n"][N]["words"]
    assert (at["laws"], at["laws_moved"], at["starts_moved"], at["chance"]["laws_moved"]) == (40, 12, 96, 0) and at["p"] < 0.01
    assert made["verdict"]["state"] == L.CHANGED and {"new_words", "words"} <= set(made["verdict"]["why"])
    assert made["new_words"] and made["ways"][0]["from"] == "empty" and made["ways"][0]["laws"] == 12
    assert made["moved_count"] == 12 and made["moved"][0]["base"] in specs and made["moved"][0]["added"] == [{"op": "twist", "c0": 0.7}]
    assert made["combinations"]["found"] == 12 and made["combinations"]["gone"] == []
    assert made["headline"].startswith("The landscape changed: starts end in a way no law showed before")
    assert "it is not shown that the code still gives the old runs" in made["lines"][1]


def test_as_many_laws_as_new_seeds_alone_move_is_no_change():
    specs, rows = _world()
    for row in rows[1::2][:8]:
        row["per_start"] = {start: _dark() for start in STARTS}
    after_rows = [_row(law, {start: _dark() if i < 6 else _empty() for start in STARTS}, study="3") for i, law in enumerate(specs)]
    made = _compared(_dex("before", specs, rows), _dex("after", specs, rows + after_rows))
    assert made["by_n"][N]["words"]["laws_moved"] in range(1, 9) and made["by_n"][N]["words"]["chance"]["laws_moved"] == 8
    assert made["verdict"]["state"] == L.NOTHING and made["headline"].startswith("Nothing changed beyond chance")


def test_a_run_twice_as_long_is_left_out_and_counted():
    specs, rows = _world()
    after_rows = [_row(law, {start: _dark() for start in STARTS}, study="3") for law in specs]
    runs = [_run(law, study=study, moves=1920 * N) for law in specs for study in ("1", "2")]
    made = _compared(_dex("before", specs, rows), _dex("after", specs, rows + after_rows), runs,
                     runs + [_run(law, study="3", moves=7680 * N) for law in specs])
    assert made["by_n"][N]["words"]["laws"] == 0 and made["by_n"][N]["longer"] == {"laws": 40, "laws_moved": 40, "starts": 320, "starts_moved": 320}
    assert len(made["longer"]) == 40 and made["longer"][0]["ran"] == [1920, 7680] and made["longer"][0]["starts"][0][1] == "empty"
    assert made["verdict"]["state"] == L.FEW
    assert any("at least twice as long: 40 laws at N=4,096 (40 moved)" in line for line in made["lines"])


def test_a_start_that_no_longer_comes_to_rest_is_told_apart_from_one_that_ends_otherwise():
    specs, rows = _world()
    restless = {"bcc": {"refused": "NOT_AT_REST", "seeds": "0 of 3"}}
    after_rows = [_row(law, {start: _empty() for start in STARTS if start != "bcc" or i >= 15}, study="3",
                       **({"refused_starts": restless} if i < 15 else {})) for i, law in enumerate(specs)]
    made = _compared(_dex("before", specs, rows), _dex("after", specs, rows + after_rows))
    at = made["by_n"][N]
    assert at["words"]["laws_moved"] == 0 and at["rest"]["laws_moved"] == 15
    assert made["verdict"]["why"] == ["new_words", "rest"] and "no longer come to rest" in made["headline"]


def test_two_readings_both_ways_are_too_few():
    specs, rows = _world(laws=3)
    made = _compared(_dex("before", specs, rows), _dex("after", specs, rows + [
        _row(law, {start: _empty() for start in STARTS}, study="3") for law in specs]))
    assert made["verdict"]["state"] == L.FEW and "3 laws read both ways so far at N=4,096" in made["headline"]
    none = _compared(_dex("before", specs, rows), _dex("after", specs, rows))
    assert none["verdict"]["state"] == L.FEW and none["headline"].startswith("Too early to say: 0 laws read both ways so far, and")


def test_a_dimension_far_from_every_earlier_one_is_named():
    specs, rows = _world(ends=lambda i: _dark(5.0 + 0.01 * i))
    after_rows = [_row(law, {start: _dark(3.0 if i < 10 else 5.0) for start in STARTS}, study="3") for i, law in enumerate(specs)]
    made = _compared(_dex("before", specs, rows), _dex("after", specs, rows + after_rows))
    assert made["dimensions"]["laws_found"] == 10 and made["dimensions"]["chance"]["laws_found"] == 0
    assert "dimensions" in made["verdict"]["why"] and made["dimensions"]["found"][0]["d_s"] == 3.0


def test_the_new_parts_of_a_recipe_are_taken_off_to_find_the_law_it_was():
    specs, _rows = _world(laws=2)
    known = L.known_of({law: {"spec": spec} for law, spec in specs.items()})
    spec = copy.deepcopy(next(iter(specs.values())))
    spec["space"], spec["dynamics"]["phase_moves"] = "directed", 0.2
    plain, added, keys = L.without_the_new(spec, known)
    assert (added, keys) == ([], ["dynamics.phase_moves", "space"]) and dsl.fingerprint(plain) in specs


def test_chance_is_counted_exactly():
    assert L.fisher(0, 10, 0, 10) == pytest.approx(1.0)
    assert L.fisher(5, 5, 0, 5) == pytest.approx(1 / 252)
    assert L.fisher(1, 10, 1, 0) is None
    assert L.fisher(1, 40, 0, 40) == pytest.approx(0.5), "one law found where chance found none is no certainty"
    assert L.fisher(12, 40, 0, 80) < 1e-4


def test_a_start_whose_runs_ended_at_the_degree_cap_is_full_and_no_dark_one():
    specs, rows = _world(ends=lambda i: dict(_dark(), mean_degree=[32.0, 0.0]))
    runs = [_run(law, study=study, seed=seed, start=start, ended_at_cap=start == "bcc") for law in specs for start in STARTS
            for study, seeds in (("1", (1, 2, 3)), ("2", (4, 5, 6))) for seed in seeds]
    made = _compared(_dex("before", specs, rows), _dex("after", specs, rows), runs, runs)
    assert made["words"]["before"]["full"] == 40 and len(made["words"]["before"]) == 2
    longer = runs + [_run(next(iter(specs)), study="1", seed=seed, start="bcc", moves=7680 * N, ended_at_cap=False) for seed in (1, 2)]
    assert len(L.filled_of(longer)) == 79, "read from each seed's longest run"


def test_laws_read_for_the_first_time_add_to_the_list_and_are_no_change_of_the_landscape():
    specs, rows = _world()
    more = {dsl.fingerprint(_spec(i)): _spec(i) for i in range(100, 140)}
    odd = [_row(law, {start: _dark(2.0 + 0.05 * i) if k % 2 else _empty() for k, start in enumerate(STARTS)}, study="3") for i, law in enumerate(more)]
    made = _compared(_dex("before", specs, rows), _dex("after", {**specs, **more}, rows + odd + [
        _row(law, {start: _empty() for start in STARTS}, study="3") for law in specs]))
    found = made["combinations"]
    assert (found["laws"], found["found"]) == (40, 0) and found["first"]["laws"] == 40 and found["first"]["new_kinds"] >= 1
    assert found["fresh"][0]["first"] is True and made["dimensions"]["laws_found"] == 0
    assert made["new_words"] and not any(one["judged"] for one in made["new_words"])
    assert made["verdict"] == {"state": L.NOTHING, "why": []} and any("more laws seen, which says nothing of the rules" in line for line in made["lines"])


def test_every_difference_between_two_dexes_is_listed_law_by_law_none_cut():
    specs, rows = _world(laws=70)
    laws = list(specs)
    gone, came = laws[0], dsl.fingerprint(_spec(99))
    before_specs = {law: spec for law, spec in specs.items()}
    after_specs = {law: spec for law, spec in specs.items() if law != gone} | {came: _spec(99)}
    deeper = [_row(law, {start: _empty() for start in STARTS}, study="3", n=16384) for law in laws[1:66]]
    words = [_row(laws[66], {**{start: _empty() for start in STARTS}, "bcc": _line()}, study="3", seeds=(7, 8, 9, 10))]
    rows = rows + [_row(laws[67], {**{start: _empty() for start in STARTS}, "bcc": _dark(5.0)}, study="2", seeds=(7, 8, 9, 10))]
    numbers = [_row(laws[67], {**{start: _empty() for start in STARTS}, "bcc": _dark(6.0)}, study="3", seeds=(7, 8, 9, 10, 11))]
    after_rows = [row for row in rows if row["law"] != gone] + deeper + words + numbers + [
        _row(came, {start: _empty() for start in STARTS}, study="3")]
    after = _dex("after", after_specs, after_rows)
    after["laws"][came]["codes"] = ["S195-C1-G1"]
    after["archived"] = {gone: {"why": "no space probe reads it at N=4,096 or above"}}
    made = _compared(_dex("before", before_specs, rows), after)
    found = made["difference"]
    assert [one["law"] for one in found["laws_in"]] == [came] and found["laws_in"][0]["from"] == "S195-C1-G1"
    assert [(one["law"], one["why"]) for one in found["laws_out"]] == [(gone, "no space probe reads it at N=4,096 or above")]
    assert len(found["deeper"]) == 65 and {one["to"] for one in found["deeper"]} == {16384}, "no list is cut"
    moved = [(one["law"], one["n"], one["start"], one["was"], one["now"]) for one in found["words"]]
    assert (laws[66], N, "bcc", behaviours.EMPTY, behaviours.LINE) in moved
    assert [(one["law"], one["start"], one["probe"]) for one in found["numbers"]] == [(laws[67], "bcc", "d_s")]
    assert found["counts"] == {"laws_in": 1, "laws_out": 1, "deeper": 65, "classes": 0, "words": len(found["words"]), "numbers": 1}
    assert made["lines"][-1].startswith("Between the two: 1 law in the later dex alone, 1 law in the earlier alone, 65 laws read to")
    assert {came, gone, laws[66], laws[67]} <= L.shown(made), "every law listed is named on the page"


def test_a_value_moves_by_its_errors_and_an_exact_one_by_any_change():
    assert L.moved_by((5.0, 0.1), (5.5, 0.1)) and not L.moved_by((5.0, 0.1), (5.2, 0.1))
    assert L.moved_by((4.0, 0.0), (4.001, 0.0)) and not L.moved_by((4.0, 0.0), (4.0, 0.0))
    assert not L.moved_by(None, (4.0, 0.0))
    assert L.why_out({}, None) == L.NOT_IN_THE_LATER and L.why_out({"archived": {"why": "x"}}, None) == "x"


def test_a_law_the_later_dex_archived_is_out_with_its_reason_and_one_it_took_back_is_in():
    from graph_scale_dynamics.operations import retired
    specs, rows = _world(laws=40)
    laws = list(specs)
    before, after = _dex("before", specs, rows), _dex("after", specs, rows)
    before["laws"][laws[1]][retired.KEY] = {"kind": retired.ARCHIVE, "why": "kept apart before"}
    after["laws"][laws[0]][retired.KEY] = {"kind": retired.ARCHIVE, "why": retired.UNREAD.format(n=retired.AT_N)}
    found = _compared(before, after)["difference"]
    assert [(one["law"], one["why"]) for one in found["laws_out"]] == [(laws[0], retired.UNREAD.format(n=retired.AT_N))]
    assert [one["law"] for one in found["laws_in"]] == [laws[1]], "a law the earlier dex kept apart and the later one holds is in"


def test_a_combination_no_chance_pair_showed_is_weighed_against_the_pairs_drawn_and_never_given_a_p_of_zero():
    specs, rows = _world()
    odd = [_row(law, {start: _dark(2.0 + 0.05 * i) if k % 2 and i == 0 else _empty() for k, start in enumerate(STARTS)}, study="3")
           for i, law in enumerate(specs)]
    made = _compared(_dex("before", specs, rows), _dex("after", specs, rows + odd))
    found = made["combinations"]
    assert found["found"] == 1 and found["chance"]["laws_found"] == 0 and found["expected"] == 0.0
    assert found["p"] == pytest.approx(L.fisher(1, found["laws"], 0, found["chance"]["laws"])) and found["p"] > L.SURE, (
        "a p of zero came from an expectation of zero")
    assert "combinations" not in made["verdict"]["why"]


def test_laws_that_moved_with_no_seed_read_twice_are_too_few_to_judge_and_none_moved_is_nothing():
    specs, rows = _world(ends=lambda i: _dark() if i >= 35 else _empty())
    once = [row for row in rows if row["study"] == "1"]
    moved = [_row(law, {start: _dark() if i < 5 or i >= 35 else _empty() for start in STARTS}, study="3") for i, law in enumerate(specs)]
    made = _compared(_dex("before", specs, once), _dex("after", specs, once + moved))
    words = made["by_n"][N]["words"]
    assert words["laws_moved"] == 5 and words["chance"]["laws"] < L.ENOUGH
    assert made["verdict"] == {"state": L.FEW, "why": [L.CHANCE]}, "nothing beyond chance cannot be said where chance was not measured"
    assert made["headline"].startswith("Too early to say: 5 of 40 laws read both ways at N=4,096 moved, and new seeds were read twice")
    still = _compared(_dex("before", specs, once), _dex("after", specs, once + [
        _row(law, {start: _dark() if i >= 35 else _empty() for start in STARTS}, study="3") for i, law in enumerate(specs)]))
    assert still["verdict"]["state"] == L.NOTHING, "nothing moved: a change would have shown, chance or not"
