from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from tests.integration import test_a_dex_is_read_again_law_by_law_to_its_level_postgres as J
from tests.integration import test_a_dex_s_keepers_are_parked_and_what_changes_a_lattice_is_searched_postgres as T

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema"),
              pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")]

ROOT = Path(__file__).resolve().parents[2]


def _probe(repo, campaign: str, law: str, job_id: str, status: str) -> None:
    from graph_scale_dynamics.domain.model import utc_now
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    now, artifact = utc_now(), f"artifact-{job_id}"
    repo.conn.execute("INSERT INTO artifacts(artifact_hash,size_bytes,media_type,producer_job,meta_json,created_utc) "
                      "VALUES(?,?,?,?,?,?)", (artifact, 1, "application/json", job_id, "{}", now))
    repo.conn.execute("INSERT INTO analysis_queue(campaign_id,input_artifact,analysis_version,candidate_id,n,seed,start,"
                      "producer_job,status,created_utc,updated_utc) VALUES(?,?,?,?,?,?,'empty',?,?,?,?)",
                      (str(campaign), artifact, ANALYSIS_VERSION, law, 4096, 2, job_id, status, now, now))


def test_a_law_whose_last_seed_is_still_being_probed_is_neither_judged_nor_read_and_one_read_before_is_read_again(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, dex_groups, focus, study, study_seed, zone_choice
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "182" / "main" / "var"
    a, a_spec = T._law(T.CHANGES, 0.2)
    b, b_spec = T._law(T.CHANGES, 0.21)
    dropped = T._dex(tmp_path / "work", study.make_import_folder(var),
                     [("S176-C11-G7", a, a_spec, 1), ("S176-C11-G8", b, b_spec, 1)])
    one_seed = T._conditions(empty="empty", bcc="dark", tesseract="another")
    whole = T._conditions(empty="empty", bcc="kept", tesseract="another")
    read = {"now": one_seed}
    monkeypatch.setattr(dex_groups, "print_of", lambda _repo, _campaign, law, at_n=4096: T._print())
    monkeypatch.setattr(dex_groups, "conditions_of",
                        lambda _repo, _campaign, law, at_n=4096, chains=None: json.loads(json.dumps(read["now"])))
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(T.SURVEY)), var=var, tree=ROOT, study="178", log=lambda *_a: None)
        home = study_seed.seeded_campaign(repo, "178")
        recorded = D.read_part(dropped)["chains"]
        monkeypatch.setattr(dex_check, "decided", lambda *_a: True)
        monkeypatch.setattr(zone_choice, "KNOWN_FIRST", ())
        monkeypatch.setattr(dex_check, "chains_here", lambda repo, campaign_id, blobs, wanted, **_k: [
            dict(row, source="study 178's folder") for row in recorded if row["law"] in wanted])
        job = J._job(repo, home, b, 4096, 2, status="done")
        _probe(repo, home, b, job, "queued")
        assert dex_groups.busy(repo, home) == {b} and dex_groups.busy(repo, home, [a]) == set()
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        assert checked["checked"] == 1 and checked["owed"] == 1 and checked["chosen"] is None, (
            "the law whose probes are queued is not judged: no zone is chosen on a reading of the seeds read so far")
        assert sorted(state["dex_check"]["laws"]) == [a] and dex_check.owed(repo, state) == [b]
        assert dex_groups.keep(repo, var.parent, force=True)["laws"] == 1, "the law whose readings are whole is grouped"
        repo.conn.execute("UPDATE analysis_queue SET status='leased' WHERE candidate_id=?", (b,))
        assert dex_check.keep(repo, var.parent, blobs=None, force=True)["checked"] == 0, "nor while they are being read"
        repo.conn.execute("UPDATE analysis_queue SET status='done' WHERE candidate_id=?", (b,))
        read["now"] = whole
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        assert checked["checked"] == 1 and checked["owed"] == 0
        held = dex_groups.conditions(repo)
        assert held[b][dex_groups.WHOLE] and held[b]["starts"]["bcc"]["state"] == "kept"
        assert held[a][dex_groups.WHOLE] and held[a]["starts"]["bcc"]["state"] == "dark"

        earlier = {law: {key: value for key, value in found.items() if key != dex_groups.WHOLE}
                   for law, found in held.items()}
        earlier[a]["above"] = {"n": 16384, "read": True, "states": {"empty": "empty", "bcc": "kept", "tesseract": "another"}}
        repo.set_flag(dex_groups.CONDITIONS_FLAG, json.dumps(earlier))
        _probe(repo, home, a, J._job(repo, home, a, 4096, 2, status="done"), "queued")
        dex_groups.group(repo, focus.load(repo), var.parent)
        assert dex_groups.WHOLE not in dex_groups.conditions(repo)[a], "not read again while a probe of it is queued"
        repo.conn.execute("UPDATE analysis_queue SET status='done' WHERE candidate_id=?", (a,))
        state = focus.load(repo)
        found = dex_groups.group(repo, state, var.parent)
        again = dex_groups.conditions(repo)
        assert found is not None and again[a][dex_groups.WHOLE] and again[a]["starts"]["bcc"]["state"] == "kept", (
            "a reading a build before this one took, perhaps from one seed of three, is taken again from the whole")
        assert again[a]["above"]["n"] == 16384, "and keeps what was read of it one size up"
        assert state["dex_groups"]["awaiting_probes"] == 0 and state["dex_groups"]["contract"] == dex_groups.CONTRACT
        assert dex_groups.group(repo, state, var.parent) is None, "read whole once, it is not read again"

        from graph_scale_dynamics.operations import study_map
        c, c_spec = T._law(T.CHANGES, 0.22)
        study_map._insert(repo, home, c_spec)
        state = focus.load(repo)
        state["dex_check"]["laws"][c] = {"verdict": zone_choice.CONFIRMED, "code": "S176-C11-G9"}
        focus.save(repo, state)
        _probe(repo, home, c, J._job(repo, home, c, 4096, 2, status="done"), "queued")

        def grouped(state) -> int:
            return sum(1 for event in state.get("events") or [] if "dex_grouped" in event)

        state = focus.load(repo)
        assert dex_groups.group(repo, state, var.parent) is not None, "a law judged and still probed is said waiting"
        assert state["dex_groups"]["awaiting_probes"] == 1 and state["dex_groups"]["unread"] == []
        focus.save(repo, state)
        state = focus.load(repo)
        events = grouped(state)
        assert dex_groups.group(repo, state, var.parent) is None and grouped(state) == events, (
            "while it waits nothing changes, so no grouping is written again every minute")
        repo.conn.execute("UPDATE analysis_queue SET status='done' WHERE candidate_id=?", (c,))
        state = focus.load(repo)
        assert dex_groups.group(repo, state, var.parent)["laws"] == 3 and state["dex_groups"]["awaiting_probes"] == 0
