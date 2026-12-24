from __future__ import annotations

import gzip
import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
RING = {"dsl_version": 1, "init": "empty",
        "dynamics": {"beta": 0.5, "kind": "equilibrium", "locality": 0.45, "zero_temperature": True,
                     "move_mix": {"add": 0.12, "delete": 0.12, "swap": 0.76}, "sweeps": 30},
        "terms": [{"coeff": {"c0": 1.25942, "scale": "one"}, "op": "degree_anchor_abs", "params": {"k": 31}}]}
RUNS = ((64, 0, "done", None, 3600.0), (64, 1, "done", None, 1800.0), (256, 0, "queued", "fleet_paused", 900.0),
        (256, 1, "failed", "timeout", 1800.0), (256, 2, "queued", None, None))


def _run(repo, campaign: str, law: str, n: int, seed: int, status: str, ended: str | None, seconds: float | None) -> None:
    job = f"{n}-{seed}"
    repo.insert_job(job_id=job, campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=n, seed=seed, spec={}, priority=n)
    repo.conn.execute("UPDATE jobs SET status=?, attempts=? WHERE job_id=?", (status, 0 if seconds is None else 1, job))
    if seconds is not None:
        repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,started_utc,finished_utc,wall_seconds,exit_code,error_class) "
                          "VALUES(?,?,1,?,?,?,?,?)", (f"a-{job}", job, "2026-12-22T20:00:00Z", "2026-12-22T20:30:00Z", seconds,
                                                       0 if ended is None else 1, ended))


@pytest.fixture
def folder(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.operations import study_map
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo, Repo(isolated_postgres_schema.dsn) as own:
        SD.start(repo, SD.design_for(ROOT, "196"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        blind = next(str(c["campaign_id"]) for c in repo.all_campaigns() if c["spec"]["study_design"]["kind"] == "blind")
        law = study_map._insert(repo, blind, RING)
        for run in RUNS:
            _run(repo, blind, law, *run)
        (tmp_path / "var" / "blobs").mkdir(parents=True)
        yield repo, own, blind, law, tmp_path


def test_where_the_hours_went_is_read_from_the_runs_themselves(folder):
    from graph_scale_dynamics.observability import study_operations
    repo = folder[0]
    found = study_operations.reading(repo, since="2026-12-22T00:00:00Z")
    assert (found["hours"], found["given_up_hours"], found["given_up_share"]) == (1.5, 0.75, 0.3333)
    assert {one["n"]: (one["done"], one["queued"], one["failed"], one["hours"], one["given_up_hours"]) for one in found["sizes"]} == {
        64: (2, 0, 0, 1.5, 0.0), 256: (0, 2, 1, 0.0, 0.75)}
    assert [(one["ended"], one["runs"], one["hours"]) for one in found["given_up"]] == [("timeout", 1, 0.5), ("fleet_paused", 1, 0.25)]
    assert [(one["ended"], one["runs"], one["laws"]) for one in found["failed"]] == [("timeout", 1, 1)]
    assert found["by_hour"] == [{"hour": "2026-12-22T20:00:00Z", "runs": 2, "hours": 1.5}]
    assert found["readings"] == {"queued": 0, "leased": 0, "failed": []}


def test_the_export_is_one_moment_of_the_folder_whole_and_read_by_the_bundle_s_readers(folder, capsys):
    from graph_scale_dynamics.operations import study_export
    from graph_scale_dynamics.reporting import study_bundle
    from tools import fleet_reading, read_bundle
    repo, own, blind, law, root = folder
    said = []

    class Watching:
        def set_flag(self, key, value):
            own.set_flag(key, value)
            step = (json.loads(value).get("step") or {}).get("step")
            said.append(step)
            if step == "evidence":
                _run(own, blind, law, 1024, 0, "queued", None, None)
    made = study_export.make(repo, Watching(), root)
    assert [step for step in said if step] == [name for name, _words in study_bundle.STEPS]
    now = study_export.state(own)
    assert (now["state"], now["filename"]) == ("made", made["filename"]) and now["bytes"] > 0
    listed = study_bundle.read_index(root / "var" / "reports")["bundles"]
    assert [one["filename"] for one in listed] == [made["filename"]] and listed[0]["campaigns"][0]["laws"] == 1
    bundle = root / "export" / made["filename"]
    [shown] = study_bundle.listed(root / "var" / "reports")
    assert shown["there"] and shown["folder"] == "export" and shown["seconds"] == made["seconds"] == round(sum(one["seconds"] for one in made["steps"]), 1)
    assert study_bundle.found(root / "var" / "reports", made["filename"]) == bundle and study_bundle.found(root / "var" / "reports", "../" + made["filename"]) is None
    assert made["filename"].startswith("log_") and made["filename"].endswith(".zip"), "a folder's own log; the dex is what is known of the laws"
    held = read_bundle.unpacked(bundle, root / "unpacked")
    rows = [json.loads(line) for line in gzip.decompress((held / "tables" / "runs.ndjson.gz").read_bytes()).splitlines()]
    assert sorted((row["n"], row["seed"]) for row in rows) == [(n, seed) for n, seed, *_rest in RUNS], (
        "a run queued while the export was made is not in it: every table is of one moment")
    study = json.loads((held / "study.json").read_text())
    assert sorted(study["files"]) == sorted(str(path.relative_to(held)) for path in held.rglob("*") if path.is_file()
                                            and path.name not in ("study.json", study.get("dashboard_record", {}).get("file"))
                                            and "calibration" not in str(path.relative_to(held)))
    named = json.loads((held / "tables" / "README.json").read_text())["tables"]
    assert not [name for name, one in named.items() if one.get("unavailable")]
    assert read_bundle.main([str(held)]) == 0
    page = capsys.readouterr().out
    assert "1.5 core hours in runs" in page and "failed for good: timeout, 1 of 1 laws" in page
    assert fleet_reading.read(held)["queued_seeds"] == {"256": 2}


def test_a_log_kept_by_itself_takes_the_place_of_the_one_before_and_a_pressed_one_stays(folder, monkeypatch):
    from graph_scale_dynamics.operations import study_export
    from graph_scale_dynamics.reporting import study_bundle
    repo, own, _blind, _law, root = folder
    base, made = root / "var" / "reports", []
    for hour, by_itself in ((10, True), (11, False), (12, True), (13, True)):
        monkeypatch.setattr(study_bundle, "_utc", lambda hour=hour: f"2026-12-24T{hour}:00:00Z")
        made.append(study_export.make(repo, own, root, by_itself=by_itself)["filename"])
    assert [one["filename"] for one in study_bundle.listed(base)] == [made[3], made[1]] and [bool(one.get("by_itself")) for one in study_bundle.listed(base)] == [True, False]
    assert sorted(path.name for path in (root / "export").iterdir()) == sorted([made[1], made[3]])
    assert study_export.a_run_ended_since(repo, None) and not study_export.a_run_ended_since(repo, "2999-01-01T00:00:00Z")


def test_an_export_that_breaks_says_why_and_lists_nothing(folder, monkeypatch):
    from graph_scale_dynamics.operations import study_export
    from graph_scale_dynamics.reporting import study_bundle, study_tables
    repo, own, _blind, _law, root = folder
    monkeypatch.setattr(study_tables, "rung_rows", lambda repo, *_a: repo.conn.execute("SELECT no_such_column FROM jobs").fetchall())
    with pytest.raises(Exception, match="no_such_column"):
        study_export.make(repo, own, root)
    now = study_export.state(own)
    assert now["state"] == "failed" and "no_such_column" in now["why"]
    assert study_bundle.read_index(root / "var" / "reports")["bundles"] == []
    assert repo.conn.execute("SELECT 1 AS one").fetchone()["one"] == 1, "the connection is whole again"


def test_a_table_that_cannot_be_read_in_the_one_moment_fails_the_export(folder, monkeypatch):
    from graph_scale_dynamics.operations import rows, study_export
    repo, own, _blind, _law, root = folder
    monkeypatch.setattr(rows, "zones", lambda repo: repo.conn.execute("SELECT no_such_column FROM jobs").fetchall())
    with pytest.raises(Exception):
        study_export.make(repo, own, root)
    assert study_export.state(own)["state"] == "failed"
