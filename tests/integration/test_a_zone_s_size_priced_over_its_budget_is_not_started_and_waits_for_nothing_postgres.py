from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from tests.integration import test_a_dex_s_keepers_are_parked_and_what_changes_a_lattice_is_searched_postgres as T
from tests.integration import test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres as RT

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema"),
              pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")]

ROOT = Path(__file__).resolve().parents[2]


def test_the_zone_search_starts_no_size_whose_first_chunk_is_priced_over_its_budget_and_reads_the_point_without_it(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import first_chunks, focus, register, study, zone_search
    from graph_scale_dynamics.reporting import study_bundle
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "185" / "main" / "var"
    k1, c1, c2, classed, dropped = RT._three(tmp_path, var, [register.host_here()])
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(T.SURVEY)), var=var, tree=ROOT, study="185", log=lambda *_a: None)
        state = focus.load(repo)
        edges = str(zone_search.edges_campaign(repo, state))
        spec = json.loads(json.dumps(T._law(T.CHANGES, 0.2)[1]))
        monkeypatch.setattr(first_chunks, "priced", lambda _repo, campaign, law, n: None if int(n) < 16384 else {
            "from_n": 4096, "seeds": 3, "units_a_move": 2.0, "multiplier": 1, "predicted": 9_000_000_000_000,
            "budget": 8_000_000_000_000, "fits": False})
        law = zone_search.bought(repo, edges, spec, 16384, seeds=1)
        sizes = sorted({int(row["n"]) for row in repo.conn.execute(
            "SELECT n FROM jobs WHERE campaign_id=? AND candidate_id=?", (edges, law)).fetchall()})
        assert sizes == [64, 256, 1024, 4096], "every size is started but the one priced over its budget"
        assert first_chunks.refused_sizes(repo, edges, law) == {16384}
        assert zone_search.run_whole(repo, edges, law, 16384) is None, "its smaller sizes are still queued"
        repo.conn.execute("UPDATE jobs SET status='done' WHERE campaign_id=? AND candidate_id=?", (edges, law))
        assert zone_search.run_whole(repo, edges, law, 16384) is not None, (
            "the point is read without the size refused: nothing waits for a run that was never started")
        assert zone_search.why_not_whole(repo, edges, law, 16384) is None
        zone_search.bought(repo, edges, spec, 16384, seeds=1)
        assert int(repo.conn.execute("SELECT COUNT(*) AS c FROM jobs WHERE campaign_id=? AND candidate_id=? AND n=16384",
                                     (edges, law)).fetchone()["c"]) == 0, "bought again, the refused size stays unstarted"
        carried = study_bundle._focus(repo)["first_chunks"]
        assert carried["count"] == 1 and carried["refused"][0]["n"] == 16384 and carried["refused"][0]["by"] == "the zone search"
