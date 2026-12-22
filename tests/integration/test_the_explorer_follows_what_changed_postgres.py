from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


def _spec(c0: float) -> dict:
    return {"dsl_version": 1, "init": "empty",
            "dynamics": {"beta": 5.0, "kind": "equilibrium", "locality": 0.8, "sweeps": 30, "zero_temperature": True,
                         "move_mix": {"add": 0.1, "delete": 0.1, "swap": 0.8}},
            "terms": [{"coeff": {"c0": c0, "scale": "one"}, "op": "degree_cube_sum", "params": {}}]}


@pytest.fixture
def folder(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.operations import study_map
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    SD.start(repo, SD.design_for(ROOT, "177"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    campaigns = sorted((str(c["campaign_id"]) for c in repo.all_campaigns() if c["spec"]["study_design"]["kind"] == "blind"), key=int)[:2]
    laws = {cid: [study_map._insert(repo, cid, _spec(0.35 + 0.01 * at + 0.001 * int(cid))) for at in range(4)] for cid in campaigns}
    yield repo, campaigns, laws
    repo.close()


def _whole(repo, campaign: str) -> dict:
    from graph_scale_dynamics.services.api.overview import build_overview
    return build_overview(repo, campaign, include_exploration=True)["exploration_map"]


def _rows(nodes) -> dict:
    return {row["candidate_id"]: {key: value for key, value in row.items() if key != "campaign_id"} for row in nodes}


def test_the_rows_said_to_have_changed_are_the_rows_of_the_whole_list(folder):
    from graph_scale_dynamics.services.api import explorer_rows
    repo, (first, second), laws = folder
    before = _whole(repo, first)
    assert len(before["nodes"]) >= 4 and before["since"] == explorer_rows.newest_event(repo)
    assert explorer_rows.changes(repo, before["since"], first)["since"] == before["since"]
    law, proposed, gone = laws[first][:3]
    repo.insert_job(job_id="one", campaign_id=first, candidate_id=law, kind="simulate", stage="base", n=256, seed=9, spec={}, priority=0)
    repo.set_candidate_state(law, "BASE_BLOCK_RUNNING", "admitted", campaign_id=first)
    repo.set_candidate_state(gone, "STOPPED", "the size said no", campaign_id=first)
    repo.set_candidate_state(laws[second][0], "BASE_BLOCK_RUNNING", "admitted", campaign_id=second)
    news = explorer_rows.changes(repo, before["since"], first)
    after = _whole(repo, first)
    assert {law, gone} <= set(_rows(news["nodes"])) and laws[second][0] not in _rows(news["nodes"])
    assert before["since"] < news["since"] <= after["since"] and not news["more"]
    assert {**_rows(before["nodes"]), **_rows(news["nodes"])} == _rows(after["nodes"]), "the list kept by its changes is the list read whole"
    assert _rows(news["nodes"])[law]["largest_n"] == 256 and _rows(news["nodes"])[gone]["status_group"] == "past"
    everywhere = explorer_rows.changes(repo, before["since"])
    assert {row["campaign_id"] for row in everywhere["nodes"]} == {first, second}
    assert proposed not in _rows(explorer_rows.changes(repo, news["since"] + explorer_rows.LATE_EVENTS, first)["nodes"])


def test_a_change_filed_late_under_an_earlier_number_is_not_missed(folder):
    from graph_scale_dynamics.services.api import explorer_rows
    repo, (first, _second), laws = folder
    since = explorer_rows.newest_event(repo)
    assert laws[first][0] in _rows(explorer_rows.changes(repo, since, first)["nodes"]), (
        "two transactions may take their numbers in one order and end in the other: the last seconds are said again")
    repo.conn.execute("UPDATE candidate_state_history SET created_utc='2026-01-01T00:00:00Z'")
    assert explorer_rows.changes(repo, since, first)["nodes"] == []


def test_many_changes_come_in_parts_and_the_cursor_reaches_the_end(folder, monkeypatch):
    from graph_scale_dynamics.services.api import explorer_rows
    repo, (first, _second), laws = folder
    repo.conn.execute("UPDATE candidate_state_history SET created_utc='2026-01-01T00:00:00Z'")
    monkeypatch.setattr(explorer_rows, "MOST_LAWS", 2)
    since, seen, parts = 0, set(), 0
    while True:
        news = explorer_rows.changes(repo, since, first)
        assert len(news["nodes"]) <= 2
        seen, since, parts = seen | set(_rows(news["nodes"])), news["since"], parts + 1
        if not news["more"]:
            break
    assert set(laws[first]) <= seen and parts >= 3


def _file(repo, campaign: str, law: str, n: int, at: str, summary: dict) -> None:
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    version = repo.campaign(campaign)["spec"].get("analysis_version") or ANALYSIS_VERSION
    repo.conn.execute("INSERT INTO rung_summaries(campaign_id,candidate_id,n,analysis_version,summary_json,created_utc) VALUES(?,?,?,?,?,?)",
                      (campaign, law, n, version, json.dumps(summary), at))


def test_a_law_read_at_a_new_size_is_said_though_its_state_stands_and_says_what_the_filters_ask(folder):
    from graph_scale_dynamics.services.api import explorer_rows
    repo, (first, _second), laws = folder
    read, refused, limited = laws[first][:3]
    for law in (read, refused, limited):
        repo.set_candidate_state(law, "BASE_BLOCK_RUNNING", "admitted", campaign_id=first)
    repo.conn.execute("UPDATE candidate_state_history SET created_utc='2026-01-01T00:00:00Z'")
    repo.conn.execute("UPDATE campaign_candidates SET unfiltered=TRUE WHERE candidate_id=?", (refused,))
    before = _whole(repo, first)
    since, moment = before["since"] + explorer_rows.LATE_EVENTS, before["read_utc"]
    assert moment == explorer_rows.NO_READING_YET and explorer_rows.changes(repo, since, first, moment)["nodes"] == []
    _file(repo, first, read, 64, "2026-02-01T00:00:00Z", {"d_s": {"mean": 2.0, "se": 0.1, "n_seeds": 3}, "d_V": {"mean": 2.1, "se": 0.1, "n_seeds": 3}})
    _file(repo, first, refused, 64, "2026-02-01T00:00:01Z", {})
    _file(repo, first, limited, 256, "2026-02-01T00:00:02Z", {"rung_terminal_classification": "REFUSED_COMPUTE_BUDGET"})
    news = explorer_rows.changes(repo, since, first, moment)
    rows, after = _rows(news["nodes"]), _whole(repo, first)
    assert {law: (row["probes_valid"] > 0, row["measured_rungs"], row["limit_hits"], row["unfiltered"]) for law, row in rows.items()} == {
        read: (True, 1, [], False), refused: (False, 1, [], True), limited: (False, 1, [256], False)}
    assert news["read_utc"] == after["read_utc"] == "2026-02-01T00:00:02Z" and {**_rows(before["nodes"]), **rows} == _rows(after["nodes"])
    assert explorer_rows.changes(repo, since, first, news["read_utc"])["nodes"] == [], "a reading is said once"
    assert explorer_rows.changes(repo, since, first)["nodes"] == [], "a page that does not follow the readings is told of states alone"


def test_the_question_says_since_which_event():
    from graph_scale_dynamics.services.api import explorer_rows
    assert explorer_rows.asked({"since": ["12"]}) == (12, None, None)
    assert explorer_rows.asked({"since": ["12"], "campaign": ["3"]}) == (12, "3", None)
    assert explorer_rows.asked({"since": ["12"], "campaign": ["study"], "read": ["2026-12-22T21:57:05Z"]}) == (12, None, "2026-12-22T21:57:05Z")
    for given in ({}, {"since": ["-1"]}, {"since": ["now"]}, {"since": ["12"], "read": ["yesterday"]}):
        with pytest.raises(ValueError):
            explorer_rows.asked(given)
