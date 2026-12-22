from __future__ import annotations

import json

import pytest

from tests.integration.test_a_chain_s_seconds_are_every_chunk_it_ran_postgres import LAW, N, WHEN, _envelope, _run

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")


class Counted:
    def __init__(self, store):
        self.store, self.read = store, []

    def get_json(self, digest, verify=False):
        self.read.append(str(digest))
        return self.store.get_json(digest, verify=verify)


def _folder(dsn, tmp_path):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.db.repo import Repo, init_db
    init_db(dsn)
    repo = Repo(dsn)
    store = BlobStore(tmp_path / "blobs")
    campaign = str(repo.create_campaign({"name": "kept"}, search_seed=3)["campaign_id"])
    repo.insert_candidate(LAW, campaign, {"terms": []}, "equilibrium", 1, "BASE_BLOCK_RUNNING")
    return repo, store, campaign


def test_a_second_write_reads_no_evidence_it_kept_and_gives_the_same_rows(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.operations import dex_kept as K
    from graph_scale_dynamics.reporting import study_tables as T
    repo, store, campaign = _folder(isolated_postgres_schema.dsn, tmp_path)
    try:
        _run(repo, store, campaign, "job-a", None)
        plain = list(T.chain_rows(repo, [campaign], store, laws={LAW}))
        first, counted = K.opened(tmp_path, build=1081, science="s"), Counted(store)
        assert list(T.chain_rows(repo, [campaign], counted, laws={LAW}, kept=first)) == plain
        assert len(counted.read) == 1 and first.made[K.EVIDENCE] == 1 and first.used[K.EVIDENCE] == 0
        assert first.save() and K.path_of(tmp_path).is_file()
        second, counted = K.opened(tmp_path, build=1081, science="s"), Counted(store)
        again = list(T.chain_rows(repo, [campaign], counted, laws={LAW}, kept=second))
        assert again == plain, "a row made from kept evidence is the row made from the evidence itself"
        assert [list(row) for row in again] == [list(row) for row in plain], "and its fields stand in the same order"
        assert counted.read == [] and second.used[K.EVIDENCE] == 1 and second.made[K.EVIDENCE] == 0, (
            "193 at 19:02Z: the evidence of 648 laws' runs read again at every write, 25.6 s of its 97.7")
        assert second.said() == {"contract": K.CONTRACT, "read": {K.PROBES: 0, K.EVIDENCE: 1, K.SECONDS: 0, K.VALUES: 0},
                                 "used": {K.PROBES: 0, K.EVIDENCE: 1, K.SECONDS: 0, K.VALUES: 0},
                                 "made": {K.PROBES: 0, K.EVIDENCE: 0, K.SECONDS: 0, K.VALUES: 0}, "dropped": {}}
    finally:
        repo.close()


def test_a_chain_s_seconds_follow_its_latest_measurement_and_are_parsed_once(isolated_postgres_schema, tmp_path,
                                                                              monkeypatch):
    from graph_scale_dynamics.operations import dex_kept as K
    from graph_scale_dynamics.reporting import study_tables as T
    repo, store, campaign = _folder(isolated_postgres_schema.dsn, tmp_path)
    try:
        _run(repo, store, campaign, "job-a", None)
        kept = K.opened(tmp_path, build=1081, science="s")
        before = {row["chain"]: row["seconds"] for row in T.chain_rows(repo, [campaign], store, kept=kept)}
        assert before == {"empty": 0.75, "square": 0.0, "cubic": None}
        repo.conn.execute("INSERT INTO measurements(campaign_id,analysis_id,candidate_id,n,seed,start,analysis_version,"
                          "input_artifact,metrics_json,created_utc) VALUES(?,?,?,?,?,'empty',?,?,?,?)",
                          (campaign, "analysis-1", LAW, N, 1, "analysis-test", "a" * 64,
                           json.dumps({"chain_mixing": {"chain_seconds": {"empty": 6.5, "square": 2.25}}}), WHEN))
        counted = Counted(store)
        after = {row["chain"]: row["seconds"] for row in T.chain_rows(repo, [campaign], counted, kept=kept)}
        assert counted.read == [] and after == {"empty": 6.5, "square": 2.25, "cubic": None}, (
            "a run's seconds summed over its chunks arrive with its measurement, after its evidence")
        assert kept.made[K.SECONDS] == 1 and kept.used[K.SECONDS] == 0 and kept.save()
        parsed = []
        real = repo.conn.execute

        class Watched:
            def __init__(self, conn):
                self.conn = conn

            def execute(self, sql, *args):
                if "chain_seconds" in str(sql):
                    parsed.append(str(sql))
                return real(sql, *args)
        later = K.opened(tmp_path, build=1081, science="s")
        watched = type("R", (), {"conn": Watched(repo.conn), "campaign": repo.campaign})()
        monkeypatch.setattr(T, "work_weights_of", lambda _repo, _cid: None)
        once = {row["chain"]: row["seconds"] for row in T.chain_rows(watched, [campaign], counted, kept=later)}
        assert once == after and parsed == [] and later.used[K.SECONDS] == 1, (
            "the next write parses no measurement it kept the seconds of: on 1,500 runs of a 59 kB measurement "
            "each, three quarters of the reader's time was that parse")
        repo.conn.execute("INSERT INTO measurements(campaign_id,analysis_id,candidate_id,n,seed,start,analysis_version,"
                          "input_artifact,metrics_json,created_utc) VALUES(?,?,?,?,?,'empty',?,?,?,?)",
                          (campaign, "analysis-2", LAW, N, 1, "analysis-test", "a" * 64,
                           json.dumps({"chain_mixing": {"chain_seconds": {"empty": 7.5, "square": 2.5}}}),
                           "2026-12-12T03:00:00Z"))
        newer = {row["chain"]: row["seconds"] for row in T.chain_rows(watched, [campaign], counted, kept=later)}
        assert newer == {"empty": 7.5, "square": 2.5, "cubic": None} and len(parsed) == 1, (
            "a run measured again is read again, once")
    finally:
        repo.close()


def test_a_run_whose_evidence_is_another_is_read_again_and_a_run_gone_is_let_go(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.artifact_store.retention import compact_payload
    from graph_scale_dynamics.operations import dex_kept as K
    from graph_scale_dynamics.reporting import study_tables as T
    repo, store, campaign = _folder(isolated_postgres_schema.dsn, tmp_path)
    try:
        _run(repo, store, campaign, "job-a", None)
        kept = K.opened(tmp_path, build=1081, science="s")
        list(T.chain_rows(repo, [campaign], store, kept=kept))
        longer = _envelope()
        longer["chains"][0]["final"]["edge_count"] = 4096
        other = store.put_json(compact_payload(longer, {}))[0]
        repo.conn.execute("INSERT INTO artifacts(artifact_hash,size_bytes,media_type,producer_job,meta_json,"
                          "created_utc) VALUES(?,?,?,?,?,?)", (other, 1, "application/json", "job-a", "{}", WHEN))
        repo.conn.execute("UPDATE artifact_retention SET compact_artifact=? WHERE artifact_hash=?", (other, "a" * 64))
        counted = Counted(store)
        rows = {row["chain"]: row for row in T.chain_rows(repo, [campaign], counted, kept=kept)}
        assert counted.read == [other] and rows["empty"]["final_edges"] == 4096
        kept.only(set())
        assert kept.evidence == {} and kept.evidence_of("job-a", f"{other}|null") is None
    finally:
        repo.close()
