from __future__ import annotations

import json
import os
import time
import zipfile
from pathlib import Path

import pytest

from tests.integration.test_the_fleet_runs_one_mode_at_a_time_and_the_push_its_own_ladder_postgres import SURVEY, _law
from tests.support.children import Child
from tests.support.doubles import NullLog

pytestmark = [pytest.mark.integration, pytest.mark.postgres]
ROOT = Path(__file__).resolve().parents[2]
STOP = 1.0
CLOCKS = {"timing", "wall_seconds", "wall_seconds_so_far", "started_utc", "finished_utc", "resumed", "resource_usage", "seconds", "provenance", "execution_provenance", "cpu_speed"}


def _without_clocks(value):
    if isinstance(value, dict):
        return {key: _without_clocks(one) for key, one in value.items() if key not in CLOCKS}
    return [_without_clocks(one) for one in value] if isinstance(value, (list, tuple)) else value


class Forked(Child):
    def __init__(self, args):
        self.returncode = None
        self.pid = os.fork()
        if self.pid == 0:
            os.setsid()
            from graph_scale_dynamics.services.worker import child
            code = 1
            try:
                code = child.main([str(one) for one in args])
            finally:
                os._exit(code)

    def poll(self):
        if self.returncode is None:
            ended, status = os.waitpid(self.pid, os.WNOHANG)
            self.returncode = os.waitstatus_to_exitcode(status) if ended else None
        return self.returncode

    def wait(self, timeout=None):
        while self.poll() is None:
            time.sleep(0.02)
        return self.returncode


class Folder:
    def __init__(self, dsn: str, place: Path, study: str = "201"):
        from graph_scale_dynamics.artifact_store.blobstore import BlobStore
        from graph_scale_dynamics.db.repo import Repo, init_db
        from graph_scale_dynamics.operations import study_design as SD
        from graph_scale_dynamics.scheduling import fleet_engine, worker_count
        init_db(dsn)
        self.var, self.importing = place / "var", place / "import"
        self.importing.mkdir(parents=True)
        self.repo, self.blobs = Repo(dsn), BlobStore(self.var / "blobs")
        SD.start(self.repo, SD.design_for(ROOT, study), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        self.repo.set_flag(worker_count.MOST_FLAG, "4")
        self.repo.set_flag(worker_count.FLAG, "4")
        fleet_engine.note(self.repo, "rust")
        self.log = NullLog()

    def press(self, beta: float, sizes, seeds: int = 1, starts=("empty",)) -> dict:
        from graph_scale_dynamics.operations import hand_crafted
        return hand_crafted.press(self.repo, {"spec": _law(beta), "sizes": list(sizes), "starts": list(starts), "seeds": seeds, "films": False, "note": "by hand"})

    def rows(self, which: str = "TRUE") -> list[dict]:
        return [dict(row) for row in self.repo.conn.execute(f"SELECT * FROM jobs WHERE kind='simulate' AND {which} ORDER BY n, seed, start").fetchall()]

    def run(self, owner: str = "executor-0", *, stop_after: float | None = None) -> dict:
        from graph_scale_dynamics.services.worker import main as worker
        job = worker.claim_simulation_for_owner(self.repo, owner)
        ends = None if stop_after is None else time.monotonic() + stop_after
        worker.run_one(self.repo, self.blobs, self.log, owner, job, stop_requested=None if ends is None else lambda: time.monotonic() > ends)
        return dict(self.repo.conn.execute("SELECT * FROM jobs WHERE job_id=?", (job["job_id"],)).fetchone())

    def ended(self, job_id: str) -> dict:
        row = self.repo.conn.execute("SELECT artifact_hash FROM artifact_retention JOIN artifacts USING(artifact_hash) WHERE producer_job=? AND storage_class='compact_simulation'", (job_id,)).fetchone()
        return _without_clocks(self.blobs.get_json(row["artifact_hash"]))

    def takes(self, blob: Path) -> dict:
        from graph_scale_dynamics.operations import imports
        (self.importing / blob.name).write_bytes(blob.read_bytes())
        [done] = imports.settle(self.repo, self.importing, steady=imports.stamps_of(self.importing))
        return done


@pytest.fixture
def folders(postgres_schema_factory, tmp_path, monkeypatch):
    from graph_scale_dynamics.scheduling import memory as M
    from graph_scale_dynamics.services.worker import child
    from graph_scale_dynamics.services.worker import main as worker
    monkeypatch.setenv("GSD_ENGINE", "rust")
    monkeypatch.setattr(child, "RESUME_MIN_SECONDS", 0.0)
    monkeypatch.setattr(M, "memory_pressure_snapshot", lambda: {"available": False})
    monkeypatch.setattr(M, "system_memory", lambda: M.MemorySnapshot(total=98746621952, available=60 * 10 ** 9))
    monkeypatch.setattr(worker, "predicted_claim_peak_bytes", lambda conn, **kw: 10 ** 8)
    monkeypatch.setattr(worker, "hard_process_limit_bytes", lambda spec, **kw: None)
    monkeypatch.setattr(worker.ready_children, "start", lambda _kind, args, **_kw: Forked(args))
    made = []

    def make(study: str = "201") -> Folder:
        made.append(Folder(postgres_schema_factory().dsn, tmp_path / f"folder-{len(made)}", study))
        return made[-1]
    yield make
    for one in made:
        one.repo.close()


def test_a_blob_holds_every_unfinished_run_and_the_state_of_each_that_began(folders):
    from graph_scale_dynamics.operations import blob, held_runs
    old = folders()
    assert blob.write(old.repo, old.var, why=blob.AT_A_STOP) is None, "nothing unfinished, no file"
    old.press(0.188203, [256], seeds=3)
    begun = old.run(stop_after=STOP)
    assert begun["status"] == "queued" and begun["lease_generation"] == 1
    waits = [row["job_id"] for row in old.rows("status='queued' AND lease_generation=0")]
    held_runs.pause(old.repo, waits[0])
    made = blob.write(old.repo, old.var, why=blob.AT_A_STOP)
    assert made["counts"] == {"runs": 3, "with_a_state": 1, "paused": 1, "begin_again": 0, "ended_unread": 0} and made["filename"].startswith("blob_201_")
    path = blob.export_folder(old.var) / made["filename"]
    found = blob.read(path)
    assert {run["job"] for run in found["runs"]} == {begun["job_id"], *waits} and found["why"] == blob.AT_A_STOP
    [with_state] = [run for run in found["runs"] if "state" in run]
    assert with_state["job"] == begun["job_id"] and with_state["by"] == begun["requested_by"] and with_state["asked_utc"] == begun["created_utc"]
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None and sorted(archive.namelist()) == [blob.INDEX, with_state["state"]["file"]]


def test_a_run_stopped_in_the_middle_and_moved_ends_as_the_run_that_was_never_stopped(folders):
    from graph_scale_dynamics.operations import blob
    whole, old, new = folders(), folders(), folders()
    for folder in (whole, old):
        folder.press(0.188203, [64, 256], seeds=2)
    never_stopped = [whole.run() for _ in range(4)]
    begun = [old.run(stop_after=STOP) for _ in range(4)]
    assert len({row["job_id"] for row in begun}) < 4, "a stopped run is first in its press again"
    made = blob.write(old.repo, old.var, why=blob.AT_A_STOP)
    done = new.takes(blob.export_folder(old.var) / made["filename"])
    assert done["blob"] and f"{made['counts']['with_a_state']} go on from where they were saved" in done["said"]
    assert made["counts"]["with_a_state"] >= 1 and all(row["status"] == "queued" for row in new.rows())
    moved = [new.run() for _ in range(4)]
    assert {row["status"] for row in (*never_stopped, *moved)} == {"done"}
    key = lambda row: (row["n"], row["seed"], row["start"])
    assert sorted(map(key, moved)) == sorted(map(key, never_stopped))
    resumed = 0
    for one, other in zip(sorted(never_stopped, key=key), sorted(moved, key=key), strict=True):
        assert whole.ended(one["job_id"]) == new.ended(other["job_id"]), key(one)
        full = new.blobs.get_json(new.repo.conn.execute("SELECT result_artifact AS a FROM jobs WHERE job_id=?", (other["job_id"],)).fetchone()["a"])
        resumed += "resumed" in full["rung_terminal"] and "resume_refused" not in full
    assert resumed == made["counts"]["with_a_state"], "they went on; they did not begin again"
