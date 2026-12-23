from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


def _law(weight: float) -> dict:
    return {"dsl_version": 1, "init": "empty",
            "dynamics": {"beta": 1.0, "kind": "equilibrium", "locality": 0.5, "sweeps": 30, "zero_temperature": True, "move_mix": {"add": 0.35, "delete": 0.35, "swap": 0.3}},
            "terms": [{"coeff": {"c0": weight, "scale": "one"}, "op": "degree_anchor_abs", "params": {"k": 32}}, {"coeff": {"c0": 0.09606, "scale": "one"}, "op": "degree_fourth_sum", "params": {}}]}


@pytest.fixture
def folder(isolated_postgres_schema, monkeypatch):
    from graph_scale_dynamics.classes import pages
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import limit_sweeps, names, study_map
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.research import class_limits as CL
    from graph_scale_dynamics.research import limit_sweep as LS
    init_db(isolated_postgres_schema.dsn)
    monkeypatch.setattr(limit_sweeps, "_SEEN", {})
    monkeypatch.setattr(LS, "on_engine", lambda law, run: lambda spec, start, seed: CL.ends_at(CL.least_degree(spec, LS.AT_N)))
    with Repo(isolated_postgres_schema.dsn) as repo:
        design = SD.design_for(ROOT, "196")
        SD.start(repo, design, json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        blind = next(str(c["campaign_id"]) for c in repo.all_campaigns() if c["spec"]["study_design"]["kind"] == "blind")
        one, two = (study_map._insert(repo, blind, _law(weight)) for weight in (3.809, 4.0))
        monkeypatch.setattr(names, "law_numbers", lambda repo: {one: 7, two: 7})

        def dex(**more):
            repo.put_study_state(pages.LIST, "{}")
            repo.put_study_state(f"{pages.PAGE}:7", json.dumps({"centre": two}))
        yield repo, blind, one, two, dex


def _armed(repo, blind, monkeypatch, share=0.5):
    from graph_scale_dynamics.operations import limit_sweeps
    held = repo.all_campaigns

    def campaigns():
        return [dict(row, status="active", spec=dict(row["spec"], limits=dict(row["spec"]["limits"], limit_sweeps_share=share))) if str(row["campaign_id"]) == blind else row for row in held()]
    monkeypatch.setattr(repo, "all_campaigns", campaigns)
    assert limit_sweeps.share_of(repo) == share


def test_no_design_asks_so_nothing_is_swept_and_none_before_the_folder_s_first_dex(folder, monkeypatch):
    from graph_scale_dynamics.operations import limit_sweeps
    repo, blind, _one, _two, dex = folder
    dex()
    assert limit_sweeps.share_of(repo) == 0.0 and limit_sweeps.one_if_owed(repo, "w", slots=8) is None
    monkeypatch.setattr(limit_sweeps, "_SEEN", {})
    repo.conn.execute("DELETE FROM study_state")
    _armed(repo, blind, monkeypatch)
    assert limit_sweeps.owed(repo) == [] and limit_sweeps.one_if_owed(repo, "w", slots=8) is None


def test_the_centre_of_a_class_is_swept_first_then_the_rest_each_once(folder, monkeypatch):
    from graph_scale_dynamics.operations import limit_sweeps
    repo, blind, one, two, dex = folder
    dex()
    _armed(repo, blind, monkeypatch)
    assert limit_sweeps.owed(repo) == [two, one]
    assert limit_sweeps.one_if_owed(repo, "w1", slots=8, build=1138)["status"] == "done"
    found = limit_sweeps.readings(repo)
    assert list(found) == [two] and found[two]["weights"][0]["up"]["other_at"] == pytest.approx(65 * 0.09606, rel=0.02)
    assert limit_sweeps.shown(repo, two, _law(4.0))["run"] == found[two] and "run" not in limit_sweeps.shown(repo, one, _law(3.809))
    assert limit_sweeps.one_if_owed(repo, "w1", slots=8)["status"] == "done" and limit_sweeps.owed(repo) == [] and limit_sweeps.one_if_owed(repo, "w1", slots=8) is None
    said = limit_sweeps.standing(repo)
    assert (said["done"], said["owed"], said["running"], said["share"]) == (2, 0, 0, 0.5)
    from graph_scale_dynamics.reporting.study_tables import row_tables
    rows = list(row_tables()["limits.ndjson.gz"][0](repo, []))
    assert {row["law"] for row in rows} == {one, two} and all(row["reading"]["weights"] and row["status"] == "done" and not row["carried"] for row in rows)


def test_no_more_workers_than_the_share_and_one_that_died_is_taken_up(folder, monkeypatch):
    from graph_scale_dynamics.operations import limit_sweeps
    repo, blind, one, two, dex = folder
    dex()
    _armed(repo, blind, monkeypatch, share=0.25)
    first = limit_sweeps.claim(repo, "w1", slots=4)
    assert first["candidate_id"] == two and limit_sweeps.claim(repo, "w2", slots=4) is None, "a quarter of four workers is one"
    assert repo.slots_at_work()["limits"] == 1 and [one["law"] for one in limit_sweeps.making(repo)] == [two]
    assert limit_sweeps.claim(repo, "w2", slots=8)["candidate_id"] == one
    assert limit_sweeps.recover(repo, alive=lambda pid: False) == 2
    monkeypatch.setattr(limit_sweeps, "_SEEN", {})
    assert limit_sweeps.claim(repo, "w3", slots=4)["candidate_id"] == two


def test_a_sweep_that_is_stopped_goes_on_from_the_words_it_has(folder, monkeypatch):
    from graph_scale_dynamics.operations import limit_sweeps
    from graph_scale_dynamics.research import limit_sweep as LS
    repo, blind, one, two, dex = folder
    dex()
    _armed(repo, blind, monkeypatch)
    row, asked = limit_sweeps.claim(repo, "w1", slots=8), [0]

    def stop():
        asked[0] += 1
        return asked[0] > 40
    assert limit_sweeps.make(repo, "w1", row, stop_requested=stop)["status"] == "submitted"
    assert limit_sweeps.readings(repo) == {} and limit_sweeps.owed(repo)[0] == two
    ran, word = [], LS.on_engine(two, None)
    monkeypatch.setattr(LS, "on_engine", lambda law, run: lambda spec, start, seed: (ran.append(start), word(spec, start, seed))[1])
    monkeypatch.setattr(limit_sweeps, "_SEEN", {})
    row = limit_sweeps.claim(repo, "w2", slots=8)
    kept = len(json.loads(row["metadata_json"])["words"])
    assert limit_sweeps.make(repo, "w2", row)["status"] == "done" and kept >= 40
    whole = LS.Sweep(_law(4.0), word)
    whole.reading()
    assert len(ran) < whole.runs and limit_sweeps.readings(repo)[two] == json.loads(json.dumps(whole.reading()))


def test_the_limits_travel_with_the_dex_and_a_folder_that_reads_them_in_runs_none_again(folder, monkeypatch):
    from graph_scale_dynamics.operations import limit_sweeps
    repo, blind, one, two, dex = folder
    dex()
    _armed(repo, blind, monkeypatch)
    limit_sweeps.one_if_owed(repo, "w1", slots=8)
    written = limit_sweeps.put(repo, {"laws": [{"law": one}, {"law": two}]}, [])
    assert "limits" not in written["laws"][0] and written["laws"][1]["limits"]["weights"]
    repo.conn.execute("DELETE FROM auxiliary_attempts")
    carried = limit_sweeps.put(repo, {"laws": [{"law": one}, {"law": two}]}, [{"laws": {two: written["laws"][1]}}])
    assert limit_sweeps.take_in(repo, carried) == 1 and limit_sweeps.owed(repo) == [one] and limit_sweeps.take_in(repo, carried) == 0
    assert limit_sweeps.standing(repo)["done"] == 1 and limit_sweeps.standing(repo)["seconds_a_law"] is None, "a law that came with a dex took no time here"


def test_a_share_that_is_no_share_is_refused():
    from graph_scale_dynamics.operations import limit_sweeps
    assert limit_sweeps.problems({}) == [] and limit_sweeps.problems({"limit_sweeps_share": 0.25}) == []
    assert all(limit_sweeps.problems({"limit_sweeps_share": bad}) for bad in (0, 1.5, True, "a quarter"))
