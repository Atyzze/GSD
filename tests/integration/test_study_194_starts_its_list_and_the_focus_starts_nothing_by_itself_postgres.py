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


def test_194_holds_its_350_laws_and_the_focus_takes_pushes_and_asks_for_nothing(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.operations import behaviour_list, central_work, focus, modes, push, scouts
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.services.api import focus_route
    repo, kinds = _started(isolated_postgres_schema.dsn, SD.design_for(ROOT, "194"))
    try:
        listed = [cid for cid, kind in kinds.items() if kind == SD.LISTED]
        assert len(listed) == 1 and SD.BLIND not in kinds.values()
        assert repo.conn.execute("SELECT COUNT(*) AS c FROM campaign_candidates WHERE campaign_id=?",
                                 (listed[0],)).fetchone()["c"] == 350
        for _ in range(2):
            focus.step(repo, force=True)
        state = focus.load(repo)
        assert state["current"] is None and push.entries(state) == [] and not state.get("campaigns", {}).get("P")
        assert scouts.tick(repo, force=True) is None and central_work.tick(repo, tmp_path, force=True) is None
        assert modes.here(repo)["mode"] == modes.BLIND and listed[0] in modes.here(repo)["campaigns"]
        assert focus.reading(repo) is not None
        found = behaviour_list.tick(repo, force=True)
        assert found["laws"] == 350 and [s["of"] for s in found["steps"]] == [350] * 6
        assert {s["state"] for s in found["steps"]} == {"not begun"} and found["main"]["starts"] == 0
        page = focus_route.answer(repo)
        assert page["strip"]["steps"][-1]["step"] == "N=65,536" and page["behaviours"]["laws"] == 350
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


def test_194_runs_every_law_of_the_dex_again_compares_it_and_takes_no_zone_from_it(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import behaviour_list, dex_check, dex_groups, focus, modes, register, study, study_seed
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.services.api import focus_route
    from tests.integration import test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres as R
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "194" / "main" / "var"
    one, two, three, classed, dropped = R._three(tmp_path, var, [register.host_here()])
    monkeypatch.setattr(dex_groups, "print_of", lambda _repo, _campaign, law, at_n=4096: R.T._print())
    monkeypatch.setattr(dex_groups, "conditions_of",
                        lambda _repo, _campaign, law, at_n=4096, chains=None: json.loads(json.dumps(classed.get(law))))
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(SURVEY)), var=var, tree=ROOT, study="194", log=lambda *_a: None)
        state = focus.load(repo)
        home, listed = study_seed.campaign_of(state), next(iter(behaviour_list.campaigns(repo)))
        taken = register.latest(state)
        assert taken["mode"] == register.EVERY_LAW and not taken["held"], "this host's own science, and still no law taken as recorded"
        assert {found[0] for found in R._states(repo, home).values()} == {"PROPOSED"}
        spec = repo.campaign(home)["spec"]
        assert spec["study_design"]["verify_to"] == 65536 and spec["ladder"][-1] == 65536 and spec["study_design"]["group"] == "A"
        focus.step(repo, force=True)
        mode = modes.here(repo)
        assert mode["mode"] == modes.ZONE and home in mode["first"] and listed not in mode["first"] \
            and listed in mode["campaigns"], "the dex first, the list beside it"
        found = behaviour_list.tick(repo, force=True)
        assert [(part["part"], part["laws"]) for part in found["parts"]] == [("the list", 350), ("the dex", 3)]
        assert found["laws"] == 353 and found["judged_on"] == 350, "a law of another dex is in no committed list: not judged"
        page = focus_route.answer(repo)
        assert [step["step"] for step in page["strip"]["steps"]][:3] == ["import", "re-run", "N=64"]
        assert [phase["key"] for phase in page["sync"]["timeline"]] == ["read", "verify"] and len(page["sync"]["phases"]) == 1
        assert "the laws of the design's list run on every worker it leaves free" in focus.doing_of(focus.load(repo))

        assert dex_check.keep(repo, var.parent, blobs=None, force=True)["owed"] == 3
        recorded = D.read_part(dropped)["chains"]
        own = [dict(row, source="study 194's folder", moves=row["moves"] * (2 if row["law"] == three else 1)) for row in recorded]
        monkeypatch.setattr(dex_check, "read_to_level", lambda _repo, _campaign, laws=None: set(laws or ()))
        monkeypatch.setattr(dex_groups, "busy", lambda *_a: set())
        monkeypatch.setattr(dex_check, "chains_here", lambda _r, _c, _b, wanted, **_k: [row for row in own if row["law"] in wanted])
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        assert checked == {"checked": 3, "owed": 0, "chosen": None, "none": True}
        assert {law: entry["verdict"] for law, entry in state["dex_check"]["laws"].items()} == {
            one: "confirmed", two: "confirmed", three: "unmatched"}, "a run of another length is compared with nothing"
        assert state["dex_check"]["matched_to"] == {"64": 2} and state["dex_check"]["done_utc"]
        dex_groups.keep(repo, var.parent, force=True)
        for _ in range(2):
            focus.step(repo, force=True)
        state = focus.load(repo)
        assert not (state.get("dex_groups") or {}).get("second") and not register.verifying(state) and state["current"] is None
        assert not state["campaigns"].get("E"), "no zone, no reading one size up and none a zone is bought"
        assert modes.here(repo)["mode"] == modes.BLIND and "takes no zone from it" in dex_check.words(state)
        page = focus_route.answer(repo)
        assert [step["state"] for step in page["strip"]["steps"]][:2] == ["done", "done"]
        assert page["sync"]["phases"][0]["matched_to"] == {"64": 2}
