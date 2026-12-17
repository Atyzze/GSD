from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


def _started(dsn, design):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import study_design as SD
    init_db(dsn)
    repo = Repo(dsn)
    SD.start(repo, design, json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    return repo, {str(c["campaign_id"]): c["spec"]["study_design"]["kind"] for c in repo.all_campaigns()}


def test_a_design_that_draws_no_law_blind_starts_its_blind_campaign_paused(isolated_postgres_schema):
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study
    from graph_scale_dynamics.operations import study_design as SD
    design = dict(SD.design_for(ROOT, "193"), law_budget=0)
    repo, kinds = _started(isolated_postgres_schema.dsn, design)
    try:
        blind = [cid for cid, kind in kinds.items() if kind == SD.BLIND]
        assert len(blind) == 1 and control.derived_state(repo.campaign(blind[0])) == control.PAUSED, (
            "1088: a law budget of 0 is no budget at all to the proposer; in the sandbox 80 laws were drawn blind")
        assert study.law_budget(repo, blind[0]) is None
        events = [e for e in repo.campaign_events(blind[0]) if e.get("event_type") == "campaign_paused"]
        assert events and "draws no law blind" in json.dumps(events[0])
    finally:
        repo.close()


def test_194_holds_its_429_laws_and_the_focus_takes_pushes_and_asks_for_nothing(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.operations import behaviour_list, central_work, focus, modes, push, scouts
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.services.api import focus_route
    repo, kinds = _started(isolated_postgres_schema.dsn, SD.design_for(ROOT, "194"))
    try:
        listed = [cid for cid, kind in kinds.items() if kind == SD.LISTED]
        assert len(listed) == 1 and SD.BLIND not in kinds.values()
        assert repo.conn.execute("SELECT COUNT(*) AS c FROM campaign_candidates WHERE campaign_id=?",
                                 (listed[0],)).fetchone()["c"] == 429
        for _ in range(2):
            focus.step(repo, force=True)
        state = focus.load(repo)
        assert state["current"] is None and push.entries(state) == [] and not state.get("campaigns", {}).get("P")
        assert scouts.tick(repo, force=True) is None and central_work.tick(repo, tmp_path, force=True) is None
        assert modes.here(repo)["mode"] == modes.BLIND and listed[0] in modes.here(repo)["campaigns"]
        assert focus.reading(repo) is not None
        found = behaviour_list.tick(repo, force=True)
        assert found["laws"] == 429 and [s["of"] for s in found["steps"]] == [429] * 6
        assert {s["state"] for s in found["steps"]} == {"not begun"} and found["main"]["starts"] == 0
        page = focus_route.answer(repo)
        assert page["strip"]["steps"][-1]["step"] == "N=65,536" and page["behaviours"]["laws"] == 429
    finally:
        repo.close()


def test_a_study_with_no_list_asks_nothing_of_the_list_of_behaviours(isolated_postgres_schema):
    from graph_scale_dynamics.operations import behaviour_list
    from graph_scale_dynamics.operations import study_design as SD
    repo, _kinds = _started(isolated_postgres_schema.dsn, SD.design_for(ROOT, "193"))
    try:
        assert behaviour_list.campaigns(repo) == {} and behaviour_list.tick(repo, force=True) is None
        assert behaviour_list.said(repo) is None
    finally:
        repo.close()


def test_the_list_counts_each_size_read_the_laws_ended_below_it_and_names_the_rule_s_wrong_calls(
        isolated_postgres_schema, monkeypatch):
    from graph_scale_dynamics.operations import behaviour_list
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.reporting import study_tables as T
    from graph_scale_dynamics.research import behaviours as B
    repo, kinds = _started(isolated_postgres_schema.dsn, SD.design_for(ROOT, "194"))
    try:
        home = next(cid for cid, kind in kinds.items() if kind == SD.LISTED)
        laws = [law["candidate_id"] for law in SD.listed_laws(SD.design_for(ROOT, "194"), ROOT)][:2]
        cells = lambda reach: {"empty": {"reach": [reach, 0.1], "mean_degree": [2.0, 0.0]}}
        rows = [{"campaign_id": home, "candidate_id": laws[0], "n": n, "seeds": 3, "per_start": cells(reach)}
                for n, reach in ((1024, 100), (4096, 400), (65536, 500))]
        rows.append({"campaign_id": home, "candidate_id": laws[1], "n": 1024, "seeds": 3, "per_start": cells(100)})
        words = {laws[0]: {1024: "a line", 4096: "a line", 65536: "dark"}, laws[1]: {1024: "empty"}}
        monkeypatch.setattr(T, "rung_rows", lambda *_a, **_k: iter(rows))
        monkeypatch.setattr(B, "read", lambda by_law, _specs: {
            law: {n: {"empty": words[law][n]} for n in by_n} for law, by_n in by_law.items()})
        repo.set_candidate_state(laws[1], "PARKED", "decision engine: refused", campaign_id=home)
        found = behaviour_list.tick(repo, force=True)
        at = {step["n"]: step for step in found["steps"]}
        assert (at[1024]["read"], at[1024]["ended"], at[4096]["read"], at[4096]["ended"]) == (2, 0, 1, 1)
        assert found["main"]["wrong"] == 1 and found["main"]["exceptions"][0]["end"] == "dark"
        assert found["main"]["exceptions"][0]["label"] and found["main"]["exceptions"][0]["campaign"] == home
        assert behaviour_list.said(repo)["words"]["65536"] == {"dark": 1}
    finally:
        repo.close()
