from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
SMALL = {"walk": {"seeds": 6, "more": 8, "few": 3, "steps": 3, "halvings": 1}, "profiles": {"rungs": [[5, 4]]}, "sure": {"seeds": 20}}


def _made_up(spec, n, profile, seed, *, longest):
    from graph_scale_dynamics.research import temperature_profile as T
    draw = np.random.default_rng([T.key_of(n, "empty", T.name_of(profile), seed) % 2 ** 32, 5])
    first = 1e6 * n / 64 * math.exp(4.0 * (profile["to_beta"] - 3.4) ** 2 + 0.3 * draw.standard_normal())
    there = first <= longest
    return {"contract": T.ROW, "n": n, "start": "empty", "arm": T.name_of(profile), "profile": profile, "seed": seed, "first": first if there else None, "longest": longest, "ran": min(first, longest), "ended": "held" if there else "target",
            "held": 0.99 if there else None, "changes": 1, "seconds": 5.0}


@pytest.fixture
def folder(isolated_postgres_schema, monkeypatch):
    from graph_scale_dynamics.classes import pages
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import limit_sweeps, names, study_map, temperature_profiles
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.research import race
    from graph_scale_dynamics.research import temperature_profile as T
    from graph_scale_dynamics.research import temperature_search as S
    init_db(isolated_postgres_schema.dsn)
    for held in (limit_sweeps, temperature_profiles):
        monkeypatch.setattr(held, "_SEEN", {})
    monkeypatch.setattr(temperature_profiles, "LOOKED_EVERY_SECONDS", 0.0)
    monkeypatch.setattr(T, "AT_LEAST", 6)
    plan = S.plan_of
    monkeypatch.setattr(S, "plan_of", lambda n, more=None: plan(n, S.merged(SMALL, more or {})))
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "196"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        blind = next(str(c["campaign_id"]) for c in repo.all_campaigns() if c["spec"]["study_design"]["kind"] == "blind")
        babe = race.law("a283415b")
        cold = dict(babe, dynamics=dict(babe["dynamics"], zero_temperature=True))
        one, two = (study_map._insert(repo, blind, law) for law in (babe, cold))
        monkeypatch.setattr(names, "law_numbers", lambda repo: {one: 7, two: 7})
        repo.put_study_state(pages.LIST, "{}")
        repo.put_study_state(f"{pages.PAGE}:7", json.dumps({"centre": one}))
        held = repo.all_campaigns

        def armed(share):
            monkeypatch.setattr(repo, "all_campaigns", lambda: [dict(row, status="active", spec=dict(row["spec"], limits=dict(row["spec"]["limits"], temperature_share=share))) if str(row["campaign_id"]) == blind else row for row in held()])
        yield repo, one, two, armed


def _until_done(repo, slots=8, **given) -> int:
    from graph_scale_dynamics.operations import temperature_profiles as TP
    runs = 0
    for _ in range(4000):
        made = TP.one_if_owed(repo, "w1", slots=slots, run_one=_made_up, **given)
        if made is None:
            return runs
        assert made["status"] == "done", made
        runs += made["runs"]
    raise AssertionError("it does not end")


def test_nothing_is_looked_for_where_no_design_asks(folder):
    from graph_scale_dynamics.operations import temperature_profiles as TP
    repo, _one, _two, _armed = folder
    assert TP.share_of(repo) == 0.0 and TP.one_if_owed(repo, "w", slots=8, run_one=_made_up) is None
    assert TP.problems({"temperature_share": 0.25}) == [] and all(TP.problems({"temperature_share": bad}) for bad in (0, 1.5, True, "half"))


def test_a_law_goes_from_nothing_to_its_profile_at_both_sizes_and_a_law_with_none_says_why(folder):
    from graph_scale_dynamics.operations import temperature_profiles as TP
    from graph_scale_dynamics.research import temperature_profile as T
    repo, one, two, armed = folder
    armed(0.5)
    assert TP.owed(repo)[0] == one, "the centre of a class goes first"
    assert _until_done(repo) > 60 and TP.owed(repo) == []
    found = TP.readings(repo)
    assert [card["n"] for card in found[one]["sizes"]] == [64, 256] and all(card["phase"] == T.DONE and abs(card["steady"]["to_beta"] - 3.4) <= 0.26 for card in found[one]["sizes"])
    assert abs(found[one]["with_size"]["slow"]["plus_log_N"]["rate"]) < 0.3 and found[two]["with_size"] is None, "the same temperature is best at both sizes here"
    assert found[two]["sizes"][0]["phase"] == "refused" and "zero temperature" in found[two]["sizes"][0]["why"]
    shown = TP.shown(repo, one)
    assert "none of which was run" in shown["with_size_words"]
    assert shown["status"] == "done" and all("times sooner than at beta 4 as drawn" in size["words"] for size in shown["sizes"])
    rows = [json.loads(row["metadata_json"]).get("rows") or [] for row in repo.conn.execute("SELECT metadata_json FROM auxiliary_attempts WHERE work_kind='temperature'").fetchall()]
    named = [(row["n"], row["arm"], row["seed"], row["longest"]) for held in rows for row in held]
    assert len(named) == len(set(named)), "no run is made twice"


def test_two_workers_take_different_runs_of_one_law_and_no_more_than_the_share(folder, monkeypatch):
    from graph_scale_dynamics.operations import temperature_profiles as TP
    from graph_scale_dynamics.research import temperature_profile as T
    monkeypatch.setattr(TP, "FIRST_BATCH", 1)
    repo, one, _two, armed = folder
    armed(0.25)
    first, second = TP.claim(repo, "w1", slots=8), TP.claim(repo, "w2", slots=8)
    asked = [{(T.name_of(ask["profile"]), ask["seed"]) for ask in json.loads(row["metadata_json"])["asks"]} for row in (first, second)]
    assert first["candidate_id"] == second["candidate_id"] == one and all(asked) and not asked[0] & asked[1]
    assert TP.claim(repo, "w3", slots=8) is None and repo.slots_at_work()["limits"] == 2, "a quarter of eight workers is two"
    assert TP.recover(repo, alive=lambda pid: False) == 2 and repo.slots_at_work()["limits"] == 0


def test_a_stop_keeps_the_runs_that_ended_and_the_rest_are_asked_for_again(folder):
    from graph_scale_dynamics.operations import temperature_profiles as TP
    repo, one, _two, armed = folder
    armed(1.0)
    row, looked = TP.claim(repo, "w1", slots=8), [0]

    def stop():
        looked[0] += 1
        return looked[0] > 2
    made = TP.make(repo, "w1", row, stop_requested=stop, run_one=_made_up)
    assert (made["status"], made["runs"]) == ("done", 2)
    asks = json.loads(row["metadata_json"])["asks"]
    again = TP.claim(repo, "w1", slots=8)
    named = [(ask["profile"]["to_beta"], ask["seed"]) for ask in json.loads(again["metadata_json"])["asks"]]
    assert (asks[2]["profile"]["to_beta"], asks[2]["seed"]) in named and (asks[0]["profile"]["to_beta"], asks[0]["seed"]) not in named


def test_a_law_asked_for_goes_first_and_what_was_found_travels_with_the_dex(folder):
    from graph_scale_dynamics.operations import temperature_profiles as TP
    repo, one, two, armed = folder
    armed(0.5)
    assert TP.ask(repo, two) == [two] and TP.owed(repo)[0] == two and TP.ask(repo, one) == [one, two] and TP.owed(repo)[0] == one
    _until_done(repo)
    dex = TP.put(repo, {"laws": [{"law": one}, {"law": two}]}, [])
    assert dex["laws"][0]["temperature"]["sizes"][0]["profile"]
    repo.conn.execute("DELETE FROM auxiliary_attempts")
    carried = TP.put(repo, {"laws": [{"law": one}, {"law": two}]}, [{"laws": dex["laws"]}])
    assert TP.take_in(repo, carried) == 2 and TP.owed(repo) == [] and TP.take_in(repo, carried) == 0


def test_a_run_that_fails_is_said_to_have_failed_and_holds_nothing_up(folder):
    from graph_scale_dynamics.operations import temperature_profiles as TP
    repo, one, _two, armed = folder
    armed(1.0)

    def broken(*_given, **_more):
        raise RuntimeError("no compiler")
    made = TP.one_if_owed(repo, "w1", slots=8, run_one=broken)
    [row] = repo.conn.execute("SELECT status, metadata_json FROM auxiliary_attempts WHERE auxiliary_attempt_id=?", (made["attempt"],)).fetchall()
    assert row["status"] == "failed" and "no compiler" in row["metadata_json"] and TP.claim(repo, "w1", slots=8)["candidate_id"] == one


def test_with_the_engine_itself_a_small_graph_goes_from_nothing_to_its_profile(folder, monkeypatch):
    from graph_scale_dynamics.operations import temperature_profiles as TP
    from graph_scale_dynamics.research import cooled_moves, race
    from graph_scale_dynamics.research import temperature_search as S
    if not cooled_moves.covers(race.law("a283415b"), 25):
        pytest.skip("no quick engine here")
    repo, one, _two, armed = folder
    armed(1.0)
    monkeypatch.setattr(S, "SIZES", (25,))
    TP.ask(repo, one)
    for _ in range(400):
        made = TP.one_if_owed(repo, "w1", slots=2)
        if TP.reading_of(repo, one) is not None or made is None:
            break
        assert made["status"] == "done", made
    [card] = TP.reading_of(repo, one)["sizes"]
    assert card["phase"] == "done" and card["n"] == 25 and card["sure"]["steady"]["there"] >= 18
