from __future__ import annotations

import collections
import json
from pathlib import Path

import pytest

from tests.support.starts import EVERY
from tests.unit.test_study_202_is_one_law_on_many_seeds import BABE, _law

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


def _start(dsn, var: Path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import study
    init_db(dsn)
    repo = Repo(dsn)
    study.start_study(repo, json.loads(json.dumps(SURVEY)), var=var, tree=ROOT, study="202", log=lambda *_a: None)
    return repo


def test_an_empty_folder_with_the_law_s_own_file_starts_that_law_alone_in_batches_and_as_the_dex(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.operations import behaviour_list, focus, study_seed
    from graph_scale_dynamics.services.worker import quiet_phase as P
    from tests.integration import test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres as R
    folder = tmp_path / "202" / "main"
    (folder / "import").mkdir(parents=True)
    (folder / "import" / "law_a283415b.json").write_text(json.dumps(_law()["spec"]))
    repo = _start(isolated_postgres_schema.dsn, folder / "var")
    try:
        kinds = {str(c["campaign_id"]): c["spec"]["study_design"]["kind"] for c in repo.all_campaigns()}
        by_kind = {kind: sorted((cid for cid, own in kinds.items() if own == kind), key=int) for kind in set(kinds.values())}
        assert len(by_kind[SD.LISTED]) == 8 and len(by_kind[SD.SEED]) == 1 == len(by_kind[SD.BLIND])
        assert control.derived_state(repo.campaign(by_kind[SD.BLIND][0])) == control.PAUSED
        assert study_seed.campaign_of(focus.load(repo)) == by_kind[SD.SEED][0]
        held = [(str(row["campaign_id"]), str(row["candidate_id"])) for row in repo.conn.execute("SELECT campaign_id, candidate_id FROM campaign_candidates").fetchall()]
        assert sorted(held) == sorted((cid, BABE) for cid in [*by_kind[SD.LISTED], *by_kind[SD.SEED]]), "no campaign holds another law"
        assert behaviour_list.tick(repo, force=True) is None, "a list read to N=1,024 is not told as steps to 65,536"
        for cid in (by_kind[SD.SEED][0], by_kind[SD.LISTED][0], by_kind[SD.LISTED][7]):
            R._controller_pass(repo, cid)
        jobs = repo.conn.execute("SELECT campaign_id, n, seed, start, spec_json FROM jobs WHERE kind='simulate'").fetchall()
        first = SD.design_for(ROOT, "202")["dex"]["ladder"]["first_seed"]
        asked = {cid: {int(row["seed"]) for row in jobs if str(row["campaign_id"]) == cid} for cid in kinds}
        assert asked[by_kind[SD.SEED][0]] == set(range(first, first + 3)) and asked[by_kind[SD.LISTED][7]] == set(range(first + 56, first + 64))
        assert {int(row["n"]) for row in jobs} == {64} and collections.Counter(str(row["campaign_id"]) for row in jobs)[by_kind[SD.LISTED][7]] == 8 * len(EVERY)
        assert all(json.loads(row["spec_json"])["execution"]["one_shot"][P.REPORT_KEY] == P.REPORT_CONTRACT for row in jobs)
    finally:
        repo.close()


def test_without_the_law_s_file_nothing_is_made_and_the_same_start_goes_on_once_it_is_there(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo
    folder = tmp_path / "202" / "main"
    with pytest.raises(ValueError, match="holds no file of a283415b"):
        _start(isolated_postgres_schema.dsn, folder / "var")
    with Repo(isolated_postgres_schema.dsn) as repo:
        assert repo.all_campaigns() == []
    (folder / "import").mkdir(parents=True, exist_ok=True)
    (folder / "import" / "law_a283415b.json").write_text(json.dumps(_law()["spec"]))
    repo = _start(isolated_postgres_schema.dsn, folder / "var")
    try:
        assert len(repo.all_campaigns()) > 9
    finally:
        repo.close()
