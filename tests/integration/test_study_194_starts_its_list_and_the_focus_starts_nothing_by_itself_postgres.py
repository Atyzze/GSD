from __future__ import annotations

import json
from pathlib import Path

import pytest

from tests.support.drawn_laws import LAWS, listed_design
from tests.support.starts import EVERY

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


@pytest.fixture(autouse=True)
def a_list_drawn_for_this_test(monkeypatch, tmp_path_factory):
    from graph_scale_dynamics.operations import study_design as SD
    committed, folder = SD.design_for, tmp_path_factory.mktemp("list")

    def design_for(tree, study):
        found = committed(tree, study)
        return listed_design(found, folder) if str(study) == "194" else found
    monkeypatch.setattr(SD, "design_for", design_for)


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


def test_194_holds_its_listed_laws_and_the_focus_takes_pushes_and_asks_for_nothing(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.operations import behaviour_list, central_work, focus, modes, push, scouts
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.services.api import focus_route
    repo, kinds = _started(isolated_postgres_schema.dsn, SD.design_for(ROOT, "194"))
    try:
        listed = [cid for cid, kind in kinds.items() if kind == SD.LISTED]
        assert len(listed) == 1 and SD.BLIND not in kinds.values()
        assert repo.conn.execute("SELECT COUNT(*) AS c FROM campaign_candidates WHERE campaign_id=?",
                                 (listed[0],)).fetchone()["c"] == LAWS
        for _ in range(2):
            focus.step(repo, force=True)
        state = focus.load(repo)
        assert state["current"] is None and push.entries(state) == [] and not state.get("campaigns", {}).get("P")
        assert scouts.tick(repo, force=True) is None and central_work.tick(repo, tmp_path, force=True) is None
        assert modes.here(repo)["mode"] == modes.BLIND and listed[0] in modes.here(repo)["campaigns"]
        assert focus.reading(repo) is not None
        found = behaviour_list.tick(repo, force=True)
        assert found["laws"] == LAWS and [s["of"] for s in found["steps"]] == [LAWS] * 6
        assert {s["state"] for s in found["steps"]} == {"not begun"} and found["main"]["starts"] == 0
        page = focus_route.answer(repo)
        assert [(s["step"], s["of"], s["state"]) for s in page["strip"]["steps"]] == [("the listed laws", LAWS, "not begun")] and page["behaviours"]["laws"] == LAWS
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
        assert [(part["part"], part["laws"]) for part in found["parts"]] == [("the list", LAWS), ("the dex", 3)]
        assert found["laws"] == LAWS + 3 and found["judged_on"] == LAWS, "a law of another dex is in no committed list: not judged"
        page = focus_route.answer(repo)
        assert [step["step"] for step in page["strip"]["steps"]] == ["re-run", "the listed laws"]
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
        assert [(step["step"], step["state"]) for step in page["strip"]["steps"]][:1] == [("re-run", "done")]
        assert page["sync"]["phases"][0]["matched_to"] == {"64": 2}


def test_194_runs_the_dex_one_size_at_a_time_and_opens_the_next_once_every_law_is_compared(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import bottom_up, dex_check, dex_groups, eta, focus, register, study, study_seed
    from graph_scale_dynamics.scheduling import work_groups
    from graph_scale_dynamics.services.worker.main import offers
    from tests.integration import test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres as R
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "194" / "main" / "var"
    laws = list(R._three(tmp_path, var, [register.host_here()])[:3])
    with Repo(isolated_postgres_schema.dsn) as repo:
        assert bottom_up.keep(repo) is None and work_groups.verifying(repo) is None, "no study, no order"
        study.start_study(repo, dict(json.loads(json.dumps(SURVEY)), max_active_candidates=1), var=var, tree=ROOT, study="194", log=lambda *_a: None)
        home = study_seed.campaign_of(focus.load(repo))
        first = bottom_up.keep(repo)
        assert (first["n"], first["opened"], first["held"]) == (64, 64, 3) and work_groups.verifying(repo) == 64
        assert first["sizes"]["64"]["expected_seconds"] is None, "with nothing timed here there is nothing to be late against"
        assert bottom_up.keep(repo)["opened"] is None
        R._controller_pass(repo, home)
        assert {state for state, _why in R._states(repo, home).values()} == {"BASE_BLOCK_RUNNING"}, "all of them, past the usual window"
        assert R._jobs(repo, home) == 9 * len(EVERY) and work_groups.verifying(repo) == 64

        def end(n, names):
            for law in names:
                repo.conn.execute("UPDATE jobs SET status='done' WHERE campaign_id=? AND candidate_id=? AND n=?", (home, law, n))

        def next_size(n, names):
            for law in names:
                for start in EVERY:
                    for seed in range(3):
                        repo.insert_job(job_id=f"t-{law[:8]}-{n}-{start}-{seed}", campaign_id=home, candidate_id=law, kind="simulate",
                                        stage="base", n=n, seed=seed, start=start, spec={}, priority=100_000_000 + n)

        def compare(names):
            state = focus.load(repo)
            state["dex_check"].setdefault(dex_check.SO_FAR, {}).update(
                {law: {"n": n, "to": n, "differ": 0} for law, n in dex_check.reached_of(repo, home).items() if law in names})
            focus.save(repo, state)

        assert dex_check.keep(repo, var.parent, blobs=None, force=True)["owed"] == 3
        end(64, laws[:2])
        next_size(256, laws[:2])
        compare(laws[:2])
        assert (bottom_up.keep(repo)["n"], bottom_up.keep(repo)["by"]) == (64, bottom_up.RUNS), "one law still runs N=64"
        offered = offers(repo.worker_allocation(claimable=True), {}, work_groups.verifying(repo))
        assert offered[0][0] == (home,) and offered[0][2]["max_n"] == 64
        claimed = repo.claim_job("w", ("simulate",), campaigns=offered[0][0], under=offered[0][1], **offered[0][2])
        assert claimed["n"] == 64 and claimed["candidate_id"] == laws[2]
        end(64, laws[2:])
        next_size(256, laws[2:])
        held = bottom_up.keep(repo)
        assert (held["n"], held["by"], held["held"]) == (64, bottom_up.COMPARING, 1), "run, and not compared yet"
        assert repo.claim_job("w", ("simulate",), campaigns=(home,), max_n=64) is None
        compare(laws)
        opened = bottom_up.keep(repo)
        assert (opened["n"], opened["opened"]) == (256, 256) and work_groups.verifying(repo) == 256
        assert opened["sizes"]["64"]["ended"] and opened["sizes"]["256"]["seeds"] == 9 * len(EVERY)

        monkeypatch.setattr(dex_check, "seconds_recorded", lambda _repo: {law: {"256": 100.0, "1024": 400.0} for law in laws})
        shown = dex_groups.sync(repo, focus.load(repo))["in_turn"]
        assert [(row["n"], row["state"], row["laws"]) for row in shown["sizes"]][:3] == [(64, "done", 3), (256, "now", 0), (1024, "ahead", 0)]
        assert shown["sizes"][0]["took_seconds"] is not None and shown["sizes"][1]["ends_utc"] < shown["sizes"][2]["ends_utc"]

        assert eta.timed(repo, home) == {}
        for job in [row["job_id"] for row in repo.conn.execute("SELECT job_id FROM jobs WHERE campaign_id=? AND n=64 AND candidate_id=?",
                                                              (home, laws[0])).fetchall()]:
            repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,started_utc,wall_seconds) VALUES(?,?,1,'2026-12-16T20:00:00Z',4.0)",
                              (f"t-{job}", job))
            repo.conn.execute("INSERT INTO artifacts(artifact_hash,size_bytes,media_type,producer_job,meta_json,created_utc) VALUES(?,1,'x',?,'{}','x')",
                              (f"a-{job}", job))
            repo.conn.execute("INSERT INTO analysis_queue(campaign_id,input_artifact,analysis_version,candidate_id,n,seed,start,producer_job,status,"
                              "wall_seconds,created_utc,updated_utc) VALUES(?,?,'t',?,64,0,'empty',?,'done',2.5,'x','x')", (home, f"a-{job}", laws[0], job))
        assert eta.timed(repo, home) == {64: (6.5, 3 * len(EVERY))}, "a seed holds a worker for its run and then for its probes"
        repo.set_candidate_state(laws[0], "STOPPED", "its starts are frozen", campaign_id=home)
        end(256, laws[1:])
        next_size(1024, laws[1:])
        compare(laws[1:])
        assert bottom_up.keep(repo)["n"] == 1024, "a law that ended holds nothing back"
        state = focus.load(repo)
        state[dex_check.ZONE] = {"chosen": None}
        focus.save(repo, state)
        assert bottom_up.keep(repo) is None and work_groups.verifying(repo) is None and bottom_up.kept(repo) == {}
