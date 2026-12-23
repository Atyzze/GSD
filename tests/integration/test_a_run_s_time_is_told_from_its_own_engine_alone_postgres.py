from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")
ROOT = Path(__file__).resolve().parents[2]
LAW = json.loads((ROOT / "graph_scale_dynamics/resources/configs/candidate_sparse_anchor.json").read_text())
FIRST, SWITCHED, NEXT = "2026-12-01T10:00:00Z", "2026-12-10T00:00:00Z", "2026-12-11T10:00:00Z"


@pytest.fixture
def repo(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as held:
        from graph_scale_dynamics.domain.model import content_hash
        spec = {"mode": "bounded", "ladder": [64, 256, 1024, 4096], "analysis_version": "v"}
        held.insert_campaign("camp", spec, content_hash(spec))
        held.insert_candidate("law", "camp", LAW, "metropolis", 1, "DISCOVERY_ACTIVE")
        yield held


def _ran(repo, n: int, at: str, seconds: float, seeds) -> None:
    for seed in seeds:
        job = f"{at}-{n}-{seed}"
        repo.insert_job(job_id=job, campaign_id="camp", candidate_id="law", kind="simulate", stage="base", n=n, seed=seed, start="empty",
                        spec={}, priority=n)
        repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (job,))
        repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,worker,started_utc,finished_utc,exit_code,wall_seconds) "
                          "VALUES(?,?,?,?,?,?,?,?)", (f"a-{job}", job, 1, "w", at, at.replace("10:00", "10:05"), 0, seconds))


def _switch(repo, *spans):
    from graph_scale_dynamics.scheduling import fleet_engine
    repo.set_flag(fleet_engine.FLAG, json.dumps({"contract": fleet_engine.CONTRACT, "spans": [
        {"engine": engine, "since_utc": since} for engine, since in spans]}))


def test_a_fleet_that_changed_its_engine_is_told_times_of_the_engine_it_runs_on_now(repo):
    from graph_scale_dynamics.observability import work_left
    from graph_scale_dynamics.operations import eta
    from graph_scale_dynamics.scheduling import fleet_engine
    from graph_scale_dynamics.scheduling.runtime import observed_profile
    _ran(repo, 64, FIRST, 8.0, range(20))
    _ran(repo, 256, FIRST, 30.0, range(20))
    assert fleet_engine.in_use(repo.conn) == "rust" and fleet_engine.same_sql(repo.conn, "x") == ("", ())
    assert eta.timed(repo, "camp") == {64: (8.0, 20), 256: (30.0, 20)}
    _switch(repo, ("rust", ""), ("vector", SWITCHED))
    assert eta.timed(repo, "camp") == {} and observed_profile(repo.conn) == {}, "the engine in use has timed nothing: no other's time stands in"
    assert work_left.scan(repo)["durations"] == {}
    _ran(repo, 64, NEXT, 3.0, range(20, 40))
    assert eta.timed(repo, "camp") == {64: (3.0, 20)} and observed_profile(repo.conn) == {64: 3.0}
    assert [row["wall_seconds"] for row in work_left.scan(repo)["durations"]["camp"][64]] == [3.0] * 20
    _switch(repo, ("rust", ""), ("vector", SWITCHED), ("rust", "2026-12-20T00:00:00Z"))
    assert eta.timed(repo, "camp") == {64: (8.0, 20), 256: (30.0, 20)}, "back on the first engine, its own times are told again"


def test_the_engine_is_noted_once_at_each_change(repo, monkeypatch):
    from graph_scale_dynamics.scheduling import fleet_engine
    from graph_scale_dynamics.services.worker.engine_registry import ENGINE_ENV
    monkeypatch.delenv(ENGINE_ENV, raising=False)
    assert fleet_engine.note(repo) == "rust" and repo.get_flag(fleet_engine.FLAG, "") == ""
    monkeypatch.setenv(ENGINE_ENV, "c")
    assert [fleet_engine.note(repo), fleet_engine.note(repo)] == ["c", "c"]
    held = fleet_engine.spans(repo.conn)
    assert [span["engine"] for span in held] == ["rust", "c"]
    assert fleet_engine.at(held, "2000-01-01T00:00:00Z") == "rust" and fleet_engine.at(held, "2999-01-01T00:00:00Z") == "c"


def test_a_dex_s_seconds_are_read_from_the_same_engine_s_chains_and_a_chain_that_names_none_is_rust_s():
    from graph_scale_dynamics.operations import dex_check
    row = {"ran": True, "n": 64, "seed": 0, "replicate": 0, "chain": "empty", "init": "empty", "source": "a folder"}
    rows = {"law": [dict(row, seconds=4.0), dict(row, seed=1, seconds=6.0, engine="rust"), dict(row, seed=2, seconds=1.0, engine="vector")]}
    assert dex_check.seconds_of(rows) == {"law": {"64": 5.0}}
    assert dex_check.seconds_of(rows, "vector") == {"law": {"64": 1.0}}
    assert dex_check.seconds_of(rows, "c") == {}


def test_what_is_told_ahead_keeps_a_count_an_engine_and_lengths_come_from_every_engine(repo, monkeypatch):
    from graph_scale_dynamics.operations import told_ahead
    chain = {"start": "empty", "seconds": 5.0, "parts": {"moves": 6400}, "final": {"edge_count": 100}, "certified": True}
    row = {"candidate_id": "law", "n": 64, "seed": 0, "start": "empty", "sweeps_multiplier": 1, "chains_json": json.dumps([chain]), "began": FIRST}

    class Conn:
        def __init__(self, real):
            self.real = real

        def execute(self, sql, values=()):
            if "seed_chains" not in sql:
                return self.real.execute(sql, values)
            return type("Found", (), {"fetchall": lambda _self: [dict(row, at=FIRST), dict(row, at=NEXT)]})()
    held = type("Held", (), {"conn": Conn(repo.conn), "get_flag": staticmethod(repo.get_flag)})()
    assert told_ahead.flag_of(held) == told_ahead.FLAG and [run["seconds"] for run in told_ahead.runs_where(held, "", ())] == [5.0, 5.0]
    _switch(repo, ("rust", ""), ("vector", SWITCHED))
    found = told_ahead.runs_where(held, "", ())
    assert [run["seconds"] for run in found] == [None, 5.0] and [run["moves_a_node"] for run in found] == [100.0, 100.0]
    assert told_ahead.flag_of(held) == f"{told_ahead.FLAG}:vector"
