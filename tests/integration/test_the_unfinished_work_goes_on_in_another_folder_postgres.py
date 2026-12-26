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
from tests.unit.test_study_202_is_one_law_on_many_seeds import _law as _law_of_202

pytestmark = [pytest.mark.integration, pytest.mark.postgres]
ROOT = Path(__file__).resolve().parents[2]
LAW = 0.1
CLOCKS = {"timing", "wall_seconds", "wall_seconds_so_far", "started_utc", "finished_utc", "resumed", "resource_usage", "seconds", "provenance", "execution_provenance", "cpu_speed", "cpu_seconds",
          "looking_seconds", "changing_seconds"}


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
        while os.getpgid(self.pid) != self.pid:
            time.sleep(0.001)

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
        from graph_scale_dynamics.operations import study as S
        from graph_scale_dynamics.scheduling import fleet_engine, worker_count
        init_db(dsn)
        self.var, self.importing = place / "var", place / "import"
        self.importing.mkdir(parents=True)
        self.repo, self.blobs = Repo(dsn), BlobStore(self.var / "blobs")
        if study == "202":
            (self.importing / "law_a283415b.json").write_text(json.dumps(_law_of_202()["spec"]))
        S.start_study(self.repo, json.loads(json.dumps(SURVEY)), var=self.var, tree=ROOT, study=study, log=lambda *_a: None)
        self.repo.set_flag(worker_count.MOST_FLAG, "4")
        self.repo.set_flag(worker_count.FLAG, "4")
        fleet_engine.note(self.repo, "rust")
        self.log = NullLog()

    def press(self, beta: float, sizes, seeds: int = 1, starts=("empty",)) -> dict:
        from graph_scale_dynamics.operations import hand_crafted
        return hand_crafted.press(self.repo, {"spec": _law(beta), "sizes": list(sizes), "starts": list(starts), "seeds": seeds, "films": False, "note": "by hand"})

    def rows(self, which: str = "TRUE") -> list[dict]:
        return [dict(row) for row in self.repo.conn.execute(f"SELECT * FROM jobs WHERE kind='simulate' AND {which} ORDER BY n, seed, start").fetchall()]

    def run(self, owner: str = "executor-0", *, cut: bool = False, job: str | None = None) -> dict:
        from graph_scale_dynamics.services.worker import main as worker
        job = worker.claim_simulation_for_owner(self.repo, owner) if job is None else self.repo.claim_job(owner, ("simulate",), job_id=job)
        worker.run_one(self.repo, self.blobs, self.log, owner, job, stop_requested=(lambda: self.saved(job["job_id"]) > 0) if cut else None)
        return dict(self.repo.conn.execute("SELECT * FROM jobs WHERE job_id=?", (job["job_id"],)).fetchone())

    def saved(self, job_id: str) -> int:
        from graph_scale_dynamics.artifact_store.resume_state import read_resume_note
        return int((read_resume_note(self.blobs.volatile_root, job_id) or read_resume_note(self.blobs.root, job_id) or {}).get("chunks") or 0)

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
    monkeypatch.setattr(worker, "stop_current_child", lambda _staging: worker.terminate_current_child())
    monkeypatch.setattr(worker.ready_children, "start", lambda _kind, args, **_kw: Forked(args))
    monkeypatch.setattr(worker, "LOOKED_AT_EVERY_SECONDS", 0.01)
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
    old.press(LAW, [256], seeds=3)
    begun = old.run(cut=True)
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
        folder.press(LAW, [64, 256], seeds=2)
    never_stopped = [whole.run() for _ in range(4)]
    begun = [old.run(cut=True) for _ in range(4)]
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


def _moved(old, new, why: str | None = None) -> tuple[dict, dict]:
    from graph_scale_dynamics.operations import blob
    made = blob.write(old.repo, old.var, why=why or blob.AT_A_STOP)
    return made, new.takes(blob.export_folder(old.var) / made["filename"])


def _read_in(folder) -> dict:
    from graph_scale_dynamics.operations import blob
    [found] = blob.reading(folder.repo, folder.var)["read_in"]
    return found


def test_who_asked_and_when_and_what_was_paused_come_along_and_the_newest_still_goes_first(folders, monkeypatch):
    from graph_scale_dynamics.db import repo_jobs
    from graph_scale_dynamics.operations import blob, hand_crafted, held_runs
    from graph_scale_dynamics.services.worker import main as worker
    old, new = folders(), folders()
    for at, beta in (("2026-12-24T10:00:00Z", 0.2), ("2026-12-24T11:00:00Z", 0.3), ("2026-12-24T12:00:00Z", 0.4)):
        with monkeypatch.context() as then:
            then.setattr(repo_jobs, "utc_now", lambda at=at: at)
            old.press(beta, [64], seeds=2)
    rows = old.rows()
    newest = [row for row in rows if row["created_utc"] == "2026-12-24T12:00:00Z"]
    held_runs.pause(old.repo, newest[0]["job_id"])
    made, done = _moved(old, new)
    assert made["counts"]["runs"] == 6 and "0 go on from where they were saved, 6 had not begun and wait again" in done["said"]
    same = lambda folder: [(row["candidate_id"], row["n"], row["start"], row["seed"], row["requested_by"], row["created_utc"], row["priority"], row["stage"], json.loads(row["spec_json"])) for row in folder.rows()]
    assert same(old) == same(new)
    paused = held_runs.paused(new.repo)
    assert [row["seed"] for row in new.rows() if row["job_id"] in paused] == [newest[0]["seed"]] and len(paused) == 1
    order = [worker.claim_simulation_for_owner(new.repo, f"executor-{at}") for at in range(6)]
    assert [job and job["created_utc"][11:13] for job in order] == ["12", "11", "11", "10", "10", None]
    assert [entry["law"] for entry in hand_crafted.document(new.repo)["laws"]] == [entry["law"] for entry in hand_crafted.document(old.repo)["laws"]], "and the Custom page lists the laws written by hand"
    assert blob.is_blob(new.importing / made["filename"]) and (new.importing / made["filename"]).is_file(), "the file is left as it is"


def test_a_run_the_folder_has_is_not_made_twice_and_the_file_is_read_once(folders):
    from graph_scale_dynamics.operations import blob, imports
    old, new = folders(), folders()
    for folder in (old, new):
        folder.press(LAW, [64], seeds=2)
    ran = new.run()
    begun = [old.run(cut=True)]
    before = [row["job_id"] for row in new.rows()]
    _made, done = _moved(old, new)
    assert [row["job_id"] for row in new.rows()] == before, done
    found = _read_in(new)
    assert found["known"] + found["went_on"] == 2 and found["waits_again"] == found["begins_again"] == found["left"] == 0
    assert ran["seed"] == begun[0]["seed"] and found["known"] == 2, "it has ended here: what was saved elsewhere is of no use"
    assert imports.settle(new.repo, new.importing, steady=imports.stamps_of(new.importing)) == [], "read once"
    _again, back = _moved(old, old)
    assert "2 are in this folder already" in back["said"] and len(old.rows()) == 2 and new.saved(before[0]) == 0
    assert blob.listed(old.var)


def test_a_run_that_waits_there_too_takes_up_the_state_that_was_saved_elsewhere(folders):
    old, new = folders(), folders()
    for folder in (old, new):
        folder.press(LAW, [64], seeds=1)
    old.run(cut=True)
    [waits] = new.rows()
    _made, done = _moved(old, new)
    assert "1 go on from where they were saved" in done["said"] and new.saved(waits["job_id"]) == 1 and len(new.rows()) == 1


def test_a_state_this_build_s_engines_cannot_take_up_is_said_by_name_kept_in_the_file_and_the_run_begins_again(folders, monkeypatch):
    from graph_scale_dynamics.operations import blob
    from graph_scale_dynamics.services.worker import engine_registry
    old, new = folders(), folders()
    old.press(LAW, [64], seeds=1)
    [begun] = [old.run(cut=True)]
    made = blob.write(old.repo, old.var, why=blob.AT_A_STOP)
    digest = engine_registry.engine_sources_digest
    monkeypatch.setattr(engine_registry, "engine_sources_digest", lambda name: "a later engine's" + digest(name))
    done = new.takes(blob.export_folder(old.var) / made["filename"])
    [row] = new.rows()
    assert "1 begin again" in done["said"] and f"{row['candidate_id'][:12]} at N=64 from empty, seed {begun['seed']}: this build's engines are not those that saved it" in done["said"]
    assert row["status"] == "queued" and new.saved(row["job_id"]) == 0
    assert new.run()["status"] == "done"


def test_a_state_saved_by_another_engine_this_host_has_goes_on_with_that_engine(folders, monkeypatch):
    from graph_scale_dynamics.operations import blob
    from graph_scale_dynamics.scheduling import fleet_engine
    from graph_scale_dynamics.services.worker import engine_registry
    other = next((name for name, one in engine_registry.available_engines().items() if one["available"] and engine_registry.ENGINES[name].appended), None)
    if other is None:
        pytest.skip("this host makes no engine with sources of its own")
    old, new = folders(), folders()
    monkeypatch.setenv("GSD_ENGINE", other)
    fleet_engine.note(old.repo, other)
    old.press(LAW, [64], seeds=1)
    old.run(cut=True)
    made = blob.write(old.repo, old.var, why=blob.AT_A_STOP)
    monkeypatch.setenv("GSD_ENGINE", "rust")
    done = new.takes(blob.export_folder(old.var) / made["filename"])
    assert f"1 go on with the {other} engine that saved them" in done["said"]
    ended = new.run()
    full = new.blobs.get_json(ended["result_artifact"])
    assert ended["status"] == "done" and full["engine"]["name"] == other and "resumed" in full["rung_terminal"] and "resume_refused" not in full


def test_a_blob_that_is_broken_or_of_another_kind_is_refused_and_holds_nothing_back(folders):
    from graph_scale_dynamics.operations import imports
    new = folders()
    (new.importing / "blob_201_broken.zip").write_bytes(b"not a zip")
    with zipfile.ZipFile(new.importing / "blob_201_later.zip", "w") as archive:
        archive.writestr("blob.json", json.dumps({"contract": "gsd-blob-9"}))
    done = imports.settle(new.repo, new.importing, steady=imports.stamps_of(new.importing))
    assert [("no blob this can read" in one["refused"], "gsd-blob-9" in one["refused"]) for one in done] == [(True, False), (False, True)]
    assert new.rows() == [] and [entry["name"] for entry in imports.listing(new.importing)["bundles"]] == [], "and neither is taken for a dex"


def test_a_blob_still_being_copied_and_one_beside_a_dex_still_being_copied_wait(folders, tmp_path):
    from graph_scale_dynamics.operations import blob, imports
    old, new = folders(), folders()
    old.press(LAW, [64], seeds=1)
    made = blob.write(old.repo, old.var, why=blob.AT_A_STOP)
    whole = (blob.export_folder(old.var) / made["filename"]).read_bytes()
    steady: dict = {}
    (new.importing / made["filename"]).write_bytes(whole[:200])
    assert imports.settle(new.repo, new.importing, steady=steady) == [], "seen for the first time"
    (new.importing / made["filename"]).write_bytes(whole)
    assert imports.settle(new.repo, new.importing, steady=steady) == [], "it grew since"
    [done] = imports.settle(new.repo, new.importing, steady=steady)
    assert done["blob"] and len(new.rows()) == 1


def test_a_run_moved_without_the_smaller_sizes_it_followed_still_runs_as_long_as_they_asked(folders):
    from graph_scale_dynamics.scheduling import run_length_floor
    whole, old, new = folders(), folders(), folders()
    for folder in (whole, old):
        folder.press(LAW, [256, 1024], seeds=1)
        assert folder.run()["n"] == 256
    floor = lambda folder: run_length_floor.floor_now(folder.repo, job["candidate_id"], 1024, 256, json.loads(job["spec_json"])["candidate_spec"]["dynamics"]["sweeps"], "empty", rested=True, pressed_for=True)
    [job] = old.rows("status='queued'")
    asked = floor(old)
    assert asked["floor"] and asked["waiting"] == 0
    _moved(old, new)
    [there] = new.rows("n=1024")
    assert floor(new)["floor"] is None, "nothing of the smaller size is known in the new folder"
    from graph_scale_dynamics.operations import blob
    row = dict(there, spec=json.loads(there["spec_json"]))
    assert blob.floor_of(new.repo, row) == asked and blob.floor_of(old.repo, dict(job, spec=json.loads(job["spec_json"]))) is None
    longest = dict(blob._document(new.repo, blob.LAW_FLAG + job["candidate_id"]))
    longest["lengths"]["empty"][0][1] *= 64
    new.repo.set_flag(blob.LAW_FLAG + job["candidate_id"], json.dumps(longest))
    assert blob.floor_of(new.repo, row)["floor"] > asked["floor"]


def test_the_time_a_run_had_counts_where_it_goes_on(folders):
    from graph_scale_dynamics.scheduling import longer_runs, pressed
    old, new = folders(), folders()
    old.press(LAW, [64], seeds=2)
    job = old.run(cut=True)
    old.repo.conn.execute("UPDATE attempts SET wall_seconds=4000 WHERE job_id=?", (job["job_id"],))
    _moved(old, new)
    first, second = new.rows()
    assert first["lease_generation"] == 1 and second["lease_generation"] == 0
    assert [row["seed"] for row in pressed.waiting(new.repo)] == [second["seed"], first["seed"]], "it had its turn: the other goes first"
    if longer_runs.long_from(new.repo):
        assert [row["job_id"] for row in longer_runs.waiting(new.repo)] == [first["job_id"]]


def test_only_the_newest_blobs_are_kept_and_nothing_else_in_the_folder_is_touched(folders, monkeypatch):
    from graph_scale_dynamics.operations import blob
    old = folders()
    old.press(LAW, [64], seeds=1)
    place = blob.export_folder(old.var)
    place.mkdir(exist_ok=True)
    (place / "log_201_x.zip").write_text("the log")
    stamps = iter(f"2026-12-24T1{at}-00-00+0100" for at in range(6))
    monkeypatch.setattr(blob.clock, "name_stamp", lambda: next(stamps))
    made = []
    for _ in range(5):
        made.append(blob.write(old.repo, old.var, why=blob.AT_A_STOP)["filename"])
        time.sleep(0.02)
    assert [one["filename"] for one in blob.listed(old.var)] == made[::-1][:blob.KEPT]
    assert sorted(path.name for path in place.iterdir()) == sorted([*made[-blob.KEPT:], "log_201_x.zip"])
    assert blob.export_folder(old.var.parent / ".a_state_folder_of_a_test") == old.var.parent / ".a_state_folder_of_a_test" / "export", "a state folder of another name keeps its blobs to itself"


def test_a_pause_by_hand_is_written_once_what_it_pauses_has_saved(folders):
    from graph_scale_dynamics.operations import blob, held_runs
    old = folders()
    old.press(LAW, [64], seeds=3)
    first, second, _third = (row["job_id"] for row in old.rows())
    now, written = [0.0], []
    watch = blob.Watch(old.repo, "x", old.var.parent, old.var, clock=lambda: now[0], start=lambda: written.append(now[0]) or {"pid": 1})

    def looks(seconds: float) -> int:
        for _ in range(int(seconds)):
            now[0] += 1
            watch.look()
        return len(written)
    assert looks(10) == 0
    from graph_scale_dynamics.services.worker import main as worker
    job = worker.claim_simulation_for_owner(old.repo, "executor-0")
    assert job["job_id"] == first
    held_runs.pause(old.repo, first)
    assert looks(10) == 0, "it still saves"
    old.repo.release_job(first, "executor-0", int(job["lease_generation"]))
    assert looks(4) == 1 and looks(30) == 1
    held_runs.pause(old.repo, second)
    assert looks(4) == 2
    held_runs.go_on(old.repo, second)
    assert looks(30) == 2, "going on is no pause"


def test_a_stop_that_cannot_write_its_blob_says_so_and_is_still_a_stop(folders, monkeypatch):
    from graph_scale_dynamics.operations import blob
    old = folders()
    assert "nothing is unfinished" in blob.written_at(old.repo, old.var, blob.AT_A_STOP)
    old.press(LAW, [64], seeds=1)
    monkeypatch.setattr(blob.zipfile, "ZipFile", lambda *_a, **_k: (_ for _ in ()).throw(OSError(28, "No space left on device")))
    said = blob.written_at(old.repo, old.var, blob.AT_A_STOP)
    assert "not written" in said and "No space left" in said and list(blob.export_folder(old.var).iterdir()) == [], "and no half of a file is left"
    monkeypatch.setattr(blob, "write", lambda *_a, **_k: (_ for _ in ()).throw(KeyboardInterrupt()))
    assert "not written (KeyboardInterrupt" in blob.written_at(old.repo, old.var, blob.AT_A_STOP), "a second interrupt ends the writing and not the stop"


def test_runs_of_a_file_go_on_as_that_file_s_with_it_and_without_it(folders):
    from graph_scale_dynamics.operations import blob, focus, hand_fed, imports, study_seed
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.services.controller.engine_campaign import run_engine_campaign
    old, beside, alone = folders(), folders(), folders()
    laws = json.dumps(hand_fed.file_of([{"label": "one", "spec": _law(0.05)}, {"label": "two", "spec": _law(0.07)}], "a test's laws"))
    (old.importing / "mine.json").write_text(laws)
    imports.settle(old.repo, old.importing, steady=imports.stamps_of(old.importing))
    home = study_seed.campaign_of(focus.load(old.repo))
    run_engine_campaign(old.repo, old.log, {"campaign_id": home, "spec": old.repo.campaign(home)["spec"]})
    old.press(0.3, [64], seeds=1)
    count = len(old.rows())
    [file] = pressed.files(old.repo)
    assert count > 2 and file["name"] == "mine.json"
    made = blob.write(old.repo, old.var, why=blob.AT_A_STOP)
    path = blob.export_folder(old.var) / made["filename"]

    (beside.importing / "mine.json").write_text(laws)
    (beside.importing / path.name).write_bytes(path.read_bytes())
    done = imports.settle(beside.repo, beside.importing, steady=imports.stamps_of(beside.importing))
    assert [bool(one.get("blob")) for one in done] == [False, True], "the file first, so that its campaign is there"
    there = study_seed.campaign_of(focus.load(beside.repo))
    of_file = [row for row in beside.rows() if row["campaign_id"] == there]
    assert len(of_file) == count - 1 and [one["name"] for one in pressed.files(beside.repo)] == ["mine.json"]
    before = {row["job_id"] for row in beside.rows()}
    run_engine_campaign(beside.repo, beside.log, {"campaign_id": there, "spec": beside.repo.campaign(there)["spec"]})
    assert {row["job_id"] for row in beside.rows()} == before, "the folder's own decisions queue none of them again"

    alone.takes(path)
    assert len(alone.rows()) == count
    [kept] = pressed.files(alone.repo)
    assert kept["asked"] == file["asked"] and kept["laws"] == file["laws"] and {row["campaign_id"] for row in alone.rows() if row["candidate_id"] in file["laws"]} == {kept["campaign"]}
    assert [one["kind"] for one in pressed.order(alone.repo)] == [pressed.PRESS, pressed.FILE]


def test_study_202_s_batches_go_on_in_a_new_folder_of_202_each_in_its_own_campaign(folders):
    from graph_scale_dynamics.operations import blob
    from tests.integration import test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres as R
    whole, old, new = folders("202"), folders("202"), folders("202")
    batches = [str(row["campaign_id"]) for row in old.repo.all_campaigns() if row["spec"]["study_design"]["kind"] == "listed"]
    for folder in (whole, old):
        for campaign in (batches[0], batches[-1]):
            R._controller_pass(folder.repo, campaign)
    assert len(old.rows()) == 128
    for _ in range(3):
        old.run(cut=True)
    made, done = _moved(old, new)
    assert made["counts"]["with_a_state"] >= 1 and f"{made['counts']['with_a_state']} go on from where they were saved" in done["said"]
    assert {(row["job_id"], row["campaign_id"]) for row in new.rows()} == {(row["job_id"], row["campaign_id"]) for row in old.rows()}
    begun = [run["job"] for run in blob.read(blob.export_folder(old.var) / made["filename"])["runs"] if "state" in run]
    for job in begun:
        for folder in (whole, new):
            assert folder.run(job=job)["status"] == "done"
        assert whole.ended(job) == new.ended(job)


def test_a_run_whose_campaign_stands_still_in_the_new_folder_waits_there_and_that_is_said_and_a_press_goes_on(folders):
    from graph_scale_dynamics.services.worker import main as worker
    old, new = folders("201"), folders("202")
    old.press(0.3, [64], seeds=1)
    [pressed_run] = old.rows()
    old.repo.insert_job(job_id="of-the-draw", campaign_id="0", candidate_id=_put(old, 0.4), kind="simulate", stage="rung_n64", n=64, seed=1, spec=dict(json.loads(pressed_run["spec_json"]), candidate_spec=_normal(0.4)),
                        priority=100_000_064, requested_by="decider")
    _made, done = _moved(old, new)
    assert len(new.rows()) == 2 and "1 of these wait in campaign 0, which is paused here, until it is let go on" in done["said"], "study 202 draws no law: its blind campaign is paused from the start"
    assert worker.claim_simulation_for_owner(new.repo, "executor-0")["candidate_id"] == pressed_run["candidate_id"] and worker.claim_simulation_for_owner(new.repo, "executor-1") is None


def test_a_campaign_paused_by_hand_stays_paused(folders):
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.services.worker import main as worker
    old, new = folders(), folders()
    old.press(0.3, [64], seeds=1)
    spec = json.loads(old.rows()[0]["spec_json"])
    old.repo.insert_job(job_id="of-the-draw", campaign_id="0", candidate_id=_put(old, 0.4), kind="simulate", stage="rung_n64", n=64, seed=1, spec=dict(spec, candidate_spec=_normal(0.4)), priority=100_000_064, requested_by="decider")
    assert control.pause(old.repo, "0")["ok"]
    _made, done = _moved(old, new)
    assert control.derived_state(new.repo.campaign("0")) == control.PAUSED and len(new.rows()) == 2 and "1 of these wait in campaign 0, which is paused here" in done["said"]
    assert [job and job["campaign_id"] != "0" for job in (worker.claim_simulation_for_owner(new.repo, f"executor-{at}") for at in range(2))] == [True, None]
    control.resume(new.repo, "0")
    assert worker.claim_simulation_for_owner(new.repo, "executor-2")["campaign_id"] == "0"


def _normal(beta: float) -> dict:
    from graph_scale_dynamics.dsl import dsl
    return dsl.normalize(_law(beta))


def _put(folder, beta: float) -> str:
    from graph_scale_dynamics.operations import study_map
    return study_map._insert(folder.repo, "0", _law(beta))
