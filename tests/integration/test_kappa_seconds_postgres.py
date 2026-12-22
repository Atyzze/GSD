from __future__ import annotations

import json

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

SPEC = {"terms": [{"op": "edge_count", "params": {}, "coeff": {"c0": 0.1, "scale": "one"}}],
        "dynamics": {"kind": "metropolis", "beta": 1.0}}


def _measure(repo, campaign_id: str, version: str, i: int, n: int, kappa, now: str, d_s: float = 0.5,
             work: int | None = None) -> None:
    artifact = f"kappa-{campaign_id}-{i:05d}".ljust(64, "0")
    repo.conn.execute("INSERT INTO artifacts(artifact_hash,size_bytes,media_type,producer_job,meta_json,"
                      "created_utc) VALUES(?,?,?,?,?,?)", (artifact, 1, "application/json", None, "{}", now))
    seconds = {"d_s": d_s} if kappa is None else {"d_s": d_s, "kappa": kappa}
    repo.conn.execute(
        "INSERT INTO measurements(campaign_id,analysis_id,candidate_id,n,seed,start,analysis_version,input_artifact,"
        "metrics_json,curves_artifact,created_utc,probe_seconds_d_s) VALUES(?,?,?,?,?,'empty',?,?,?,?,?,?)",
        (campaign_id, f"an-{i:05d}", "law".ljust(64, "0"), n, i, version, artifact,
         json.dumps({"probe_seconds": seconds, "curvature": {"empty": {"measured": True, "mean": -0.5}},
                     **({"health": {"rung_terminal": {"work": {"units": work, "budget": 400}}}} if work else {})}),
         None, now, d_s))


def test_the_scan_reads_each_measurement_once_and_the_ladder_shows_it(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.observability import kappa_seconds as K
    from graph_scale_dynamics.observability.rung_distribution import rung_distribution_for
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        campaign_id = str(repo.create_campaign({"name": "kappa"}, search_seed=1)["campaign_id"])
        version = repo.campaign_analysis_contract(campaign_id)
        repo.insert_candidate("law".ljust(64, "0"), campaign_id, SPEC, "metropolis", 1, "BASE_BLOCK_RUNNING")
        for i in range(30):
            n = 1024 if i % 3 else 4096
            kappa = None if i % 10 == 0 else round(0.01 * (i + 1), 3)
            _measure(repo, campaign_id, version, i, n, kappa, f"2026-09-30T10:00:{i:02d}Z")
        K._LAST_SCAN.pop(campaign_id, None)
        try:
            assert K.scan(repo, campaign_id, now=1000.0, limit=12) == 10, "a page of twelve, two without the curvature"
            assert K.scan(repo, campaign_id, now=1010.0) == 0, "at most one pass a campaign every 30 seconds"
            assert K.scan(repo, campaign_id, now=1031.0) == 17, "the rest, and none of the first page again"
            assert K.scan(repo, campaign_id, now=1062.0) == 0
            _measure(repo, campaign_id, version, 30, 4096, 2.5, "2026-09-30T11:00:00Z", work=400)
            _measure(repo, campaign_id, version, 31, 4096, None, "2026-09-30T11:00:01Z", work=250)
            assert K.scan(repo, campaign_id, now=1093.0) == 1
        finally:
            K._LAST_SCAN.pop(campaign_id, None)
        cells = K.ladder_cells(repo, campaign_id)
        expected = {n: [round(0.01 * (i + 1), 3) for i in range(30) if i % 10 and (1024 if i % 3 else 4096) == n]
                    for n in (1024, 4096)}
        expected[4096].append(2.5)
        for n, values in expected.items():
            assert cells[n]["kappa_timed_measurements"] == len(values)
            assert cells[n]["kappa_seconds_total"] == round(sum(values), 1)
            ordered = sorted(values)
            middle = (ordered[len(ordered) // 2] if len(ordered) % 2
                      else (ordered[len(ordered) // 2 - 1] + ordered[len(ordered) // 2]) / 2)
            assert cells[n]["kappa_median_seconds"] == round(middle, 3)
        assert (cells[4096]["work_units_most"], cells[4096]["work_seeds_read"]) == (400, 2), (
            "916: the most work one seed used at a size, kept beside the timings as the scan passes")
        assert cells[1024]["work_units_most"] is None and cells[1024]["work_seeds_read"] == 0
        assert (cells[4096]["work_units_p05"], cells[4096]["work_units_median"], cells[4096]["work_units_p95"]) == (
            250, 400, 400), "the spread of the seeds' work beside the most: 5%, the median, 95%"
        assert cells[1024]["work_units_median"] is None
        ladder = {row["n"]: row for row in rung_distribution_for(repo, campaign_id)}
        assert ladder[4096]["work_units_most"] == 400
    assert ladder[4096]["kappa_median_seconds"] == cells[4096]["kappa_median_seconds"]
    assert ladder[4096]["probe_seconds_total"] == round(12 * 0.5 + cells[4096]["kappa_seconds_total"], 1), (
        "the probes' total counts the curvature's seconds beside d_s's")


class Log:
    def __init__(self) -> None:
        self.written: list[tuple] = []

    def write(self, *args, **kwargs) -> None:
        self.written.append((args, kwargs))


def test_a_campaign_no_engine_pass_runs_on_has_its_timings_and_its_most_work_read_all_the_same(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.observability import kappa_seconds as K
    from graph_scale_dynamics.operations import push_ladder, zone_search
    from graph_scale_dynamics.services.controller import main as C
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        edges = {"name": "a zone's edges", "study_design": {"study": "183", "kind": "focus", "focus": {"part": "E"}}}
        assert zone_search.owned(edges) and not push_ladder.is_push(edges), (
            "the campaign a search buys whole: the controller's loop passes it over before the engine's pass")
        campaign_id = str(repo.create_campaign(edges, search_seed=1)["campaign_id"])
        version = repo.campaign_analysis_contract(campaign_id)
        repo.insert_candidate("law".ljust(64, "0"), campaign_id, SPEC, "metropolis", 1, "BASE_BLOCK_RUNNING")
        _measure(repo, campaign_id, version, 0, 16384, 1.5, "2026-12-01T13:50:00Z", work=300)
        _measure(repo, campaign_id, version, 1, 16384, 2.5, "2026-12-01T13:50:01Z", work=800)
        K._LAST_SCAN.pop(campaign_id, None)
        log = Log()
        try:
            assert K.ladder_cells(repo, campaign_id) == {}, "what the fleet ladder showed at N=16,384: nothing"
            assert C.timings_of_a_campaign_no_engine_pass_reads(repo, log, campaign_id) == 2
        finally:
            K._LAST_SCAN.pop(campaign_id, None)
        cells = K.ladder_cells(repo, campaign_id)
        assert cells[16384]["kappa_median_seconds"] == 2.0 and cells[16384]["kappa_timed_measurements"] == 2
        assert (cells[16384]["work_units_most"], cells[16384]["work_seeds_read"]) == (800, 2)
        assert not log.written
        repo.conn.execute("DROP TABLE measurements CASCADE")
        try:
            assert C.timings_of_a_campaign_no_engine_pass_reads(repo, log, campaign_id) == 0
        finally:
            K._LAST_SCAN.pop(campaign_id, None)
            repo.conn.rollback_if_open()
        assert log.written and log.written[0][0] == ("kappa_seconds_scan_failed",), "a failure is logged, the loop goes on"


def test_a_rung_keeps_a_bounded_sample_and_the_same_one_every_time():
    from graph_scale_dynamics.observability import kappa_seconds as K
    one, two = ({"contract": K.KAPPA_SECONDS_CONTRACT, "cursor": ["", ""], "rungs": {}} for _ in range(2))
    for state in (one, two):
        for i in range(1000):
            K.add(state, "7", 65536, float(i))
    assert len(one["rungs"]["65536"]["sample"]) == K.SAMPLE_SIZE and one == two
    assert one["rungs"]["65536"]["count"] == 1000 and one["rungs"]["65536"]["sum"] == sum(range(1000))
    assert 250 < sorted(one["rungs"]["65536"]["sample"])[K.SAMPLE_SIZE // 2] < 750, "the sample spans the rung"
