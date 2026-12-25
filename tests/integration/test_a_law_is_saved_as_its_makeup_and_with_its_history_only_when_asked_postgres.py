from __future__ import annotations

import json
import threading
from http.server import ThreadingHTTPServer
from types import SimpleNamespace

import pytest

from graph_scale_dynamics.operations import study_design as SD
from tests.support.dashboard_servers import TOKEN, ask, stop
from tests.unit.test_study_202_is_one_law_on_many_seeds import BABE, ROOT, _law, _spec

pytestmark = [pytest.mark.integration, pytest.mark.postgres]

STUDY, SIZE, SEEDS = "204", 64, [4, 5, 6]
SEED = SD.dex_search_seed(STUDY)


class Log:
    def write(self, *args, **kwargs):
        pass


def _campaign_spec() -> dict:
    return _spec(STUDY, len(SD.design_for(ROOT, STUDY)["campaigns"]))


@pytest.fixture
def served(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.scheduling.job_creation import enqueue_simulation_rung
    from graph_scale_dynamics.services.api import main as api_main
    from graph_scale_dynamics.services.web import main as web_main
    dsn = isolated_postgres_schema.dsn
    init_db(dsn)
    with Repo(dsn) as repo:
        campaign = str(control.create_campaign(repo, _campaign_spec(), search_seed=SEED, reason="a test")["campaign_id"])
        repo.insert_candidate(BABE, campaign, _law()["spec"], "equilibrium", 7, "BASE_BLOCK_RUNNING")
        made = enqueue_simulation_rung(repo, Log(), repo.campaign(campaign), repo.candidate(BABE, campaign), SIZE, SEEDS, "test")
        jobs = [dict(row) for row in repo.conn.execute(
            "SELECT start, spec_json FROM jobs WHERE campaign_id=? AND candidate_id=?", (campaign, BABE)).fetchall()]
    assert made == len(jobs) == 24
    api = ThreadingHTTPServer(("127.0.0.1", 0), api_main.build_handler(
        dsn, str(tmp_path / "blobs"), TOKEN, 0, snapshot_tmp=tmp_path / "tmp", calibration_root=tmp_path / "calibration",
        repository_root=tmp_path))
    web = ThreadingHTTPServer(("127.0.0.1", 0), web_main.build_handler(
        api_host="127.0.0.1", api_port=api.server_address[1], bind_host="127.0.0.1", allowed_hosts=(), base_path="", reports=None))
    for server in (api, web):
        threading.Thread(target=server.serve_forever, daemon=True).start()
    out = SimpleNamespace(servers=(api, web), web=web.server_address[1], campaign=campaign, jobs=jobs)
    yield out
    stop(out)


def test_a_law_s_page_holds_its_makeup_and_nothing_of_its_runs(served, tmp_path):
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import hand_fed
    status, page, _ = ask(served.web, f"/candidate-data/{served.campaign}/{BABE}")
    assert status == 200 and page["reproduction"]["execution_history"], "the law has runs the file could tell of"
    text = page["law_file"]
    file = json.loads(text)
    assert list(file) == ["law", "label", "formula", "said", "spec", "dynamics_in_full", "made_with", "contract"]
    assert text.split("\n")[1] == f'  "law": "{BABE}",', "who opens the file reads the law's whole hash first"
    assert file["spec"] == _law()["spec"] and dsl.fingerprint(file["spec"]) == BABE and file["contract"] == hand_fed.CONTRACT
    assert file["dynamics_in_full"]["temperature"] == 0.25 and file["made_with"]["study"] == STUDY
    assert all(file["made_with"].values()), file["made_with"]
    assert "job_id" not in text and "attempt" not in text and len(text) < 4096 and text.count("\n") > 40, (
        "short enough to read, one thing a line")
    assert ask(served.web, f"/candidate-data/{served.campaign}/{BABE}")[1]["law_file"] == text, (
        "the same law read twice is the same file, so a page left open is told that nothing changed")


def test_the_makeup_is_the_file_a_study_starts_from_and_makes_the_same_runs(served, tmp_path):
    from graph_scale_dynamics.operations import hand_fed, kept_runs
    folder = tmp_path / "import"
    folder.mkdir()
    (folder / "babe.json").write_text(ask(served.web, f"/candidate-data/{served.campaign}/{BABE}")[1]["law_file"], encoding="utf-8")
    read = json.loads(hand_fed.document((folder / "babe.json").read_bytes()))["laws"]
    assert [one["law"] for one in read] == [BABE]
    put_in = SD.laws_put_in(SD.design_for(ROOT, STUDY), folder)["laws"]
    assert put_in[0]["candidate_id"] == BABE and len(put_in) == 6, "204 starts from this file"
    spec = _campaign_spec()
    assert {row["start"] for row in served.jobs} == {"empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract"}
    for row in served.jobs:
        assert kept_runs.wanted_key(spec, BABE, read[0]["spec"], SIZE, row["start"]) == kept_runs.chains_key(row["spec_json"]), row["start"]


def test_the_history_is_the_old_file_whole_and_its_numbers_are_the_folder_s_own(served):
    from graph_scale_dynamics.operations import hand_fed
    from graph_scale_dynamics.scheduling.provenance import provenance_mismatches
    status, found, _ = ask(served.web, f"/api/campaign/{served.campaign}/candidate/{BABE}?file=history")
    assert status == 200 and list(found)[:3] == ["law", "label", "formula"] and found["law"] == BABE, "its hash first here too"
    assert sorted(list(found)[3:]) == sorted([
        "capsule_contract", "exported_utc", "reproduction", "candidate", "law_dynamics", "campaign", "four_rung_phenotype",
        "locality_audit", "rungs", "equilibration", "transitions", "engine_decisions", "proposal_assessments", "measurements",
        "provenance", "compute", "active_work"]), "every part the page's one file had before there were two"
    held = found["reproduction"]
    assert len(held["execution_history"]) == 24 and found["active_work"]["count"] == 24
    assert held["campaign"]["search_seed"] == SEED and float(SEED) != SEED, "a browser would have rounded this seed"
    assert provenance_mismatches(held["campaign"]) == [], "the hashes in the file are those of what the file holds"
    assert [one["law"] for one in json.loads(hand_fed.document(json.dumps(found).encode()))["laws"]] == [BABE]
