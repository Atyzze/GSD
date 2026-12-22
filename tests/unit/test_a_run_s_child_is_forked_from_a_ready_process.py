from __future__ import annotations

import json
import os
import signal
import subprocess
import time
from pathlib import Path

import pytest

from graph_scale_dynamics.domain import version
from graph_scale_dynamics.operations import ready_children as R

pytestmark = pytest.mark.skipif(not Path("/proc").is_dir(), reason="a child is named and watched through /proc")


def _start(folder: Path, *argv, kind: str = R.SIMULATION, n: int = 64) -> R.ReadyChild:
    return R.start(kind, list(argv), n=n, stdout=folder / "stdout", stderr=folder / "stderr")


def _waits(folder: Path) -> tuple[R.ReadyChild, Path]:
    held = folder / "job.json"
    if not held.exists():
        os.mkfifo(held)
    return _start(folder, held, folder / "out.json", folder / "receipt.json"), held


def _gone(pid: int, seconds: float = 5.0) -> bool:
    limit = time.monotonic() + seconds
    while time.monotonic() < limit:
        try:
            state = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
        except OSError:
            return True
        if state == "Z":
            return True
        time.sleep(0.02)
    return False


def test_one_process_forks_a_child_for_each_run_and_says_at_once_how_it_ended(tmp_path):
    first = _start(tmp_path, "one argument")
    assert first.wait(30) == 1 and first.returncode == 1
    assert "expected job file, output file" in (tmp_path / "stderr").read_text(), "its own words, in its own file"
    began = time.monotonic()
    second = _start(tmp_path, "blobs", kind=R.ANALYSIS)
    assert second.wait(30) == 1 and time.monotonic() - began < 2.0
    assert "analyzer child arguments" in (tmp_path / "stderr").read_text()
    assert second.server is first.server and second.pid != first.pid and second.poll() == 1


def test_a_child_is_waited_for_no_longer_than_it_runs_and_no_longer_than_asked(tmp_path):
    child, _held = _waits(tmp_path)
    began = time.monotonic()
    assert child.over_within(0.2) is None and 0.15 < time.monotonic() - began < 2.0
    with pytest.raises(subprocess.TimeoutExpired):
        child.wait(0.05)
    child.kill()
    began = time.monotonic()
    assert child.over_within(30.0) == -signal.SIGKILL and time.monotonic() - began < 5.0


def test_a_child_leads_a_group_of_its_own_runs_where_its_worker_runs_and_goes_with_the_process_that_forked_it(tmp_path):
    child, _held = _waits(tmp_path)
    limit = time.monotonic() + 5.0
    while Path(f"/proc/{child.pid}/comm").read_text().strip() != "sim N64" and time.monotonic() < limit:
        time.sleep(0.02)
    assert os.getpgid(child.pid) == child.pid and os.sched_getaffinity(child.pid) == os.sched_getaffinity(0)
    server = child.server
    os.kill(server.process.pid, signal.SIGKILL)
    assert child.wait(10) == R.LOST and _gone(child.pid), "no child outlives the process that forked it"
    after = _start(tmp_path, "one argument")
    assert after.server is not server and after.wait(60) == 1, "the next run starts another"


def test_a_child_given_up_without_a_word_is_ended_before_the_next_one_starts(tmp_path):
    left, _held = _waits(tmp_path)
    after = _start(tmp_path, "one argument")
    assert after.wait(60) == 1 and after.server is not left.server and _gone(left.pid)


def test_a_source_changed_on_disk_is_seen_though_an_unchanged_one_is_not_read_again(tmp_path, monkeypatch):
    package = tmp_path / "graph_scale_dynamics"
    (package / "inner" / "__pycache__").mkdir(parents=True)
    (package / "one.py").write_text("a = 1\n")
    (package / "inner" / "two.json").write_text("{}")
    (package / "inner" / "__pycache__" / "two.py").write_text("no source")
    (package / "notes.md").write_text("no source")
    (tmp_path / "main.py").write_text("run\n")
    read = []
    real = Path.read_bytes
    monkeypatch.setattr(Path, "read_bytes", lambda self: read.append(self.name) or real(self))
    first = version.source_fingerprint(tmp_path)
    assert sorted(read) == ["main.py", "one.py", "two.json"]
    assert version.source_fingerprint(tmp_path) == first and len(read) == 3
    kept = os.stat(package / "one.py")
    (package / "one.py").write_text("a = 2\n")
    os.utime(package / "one.py", ns=(kept.st_atime_ns, kept.st_mtime_ns))
    changed = version.source_fingerprint(tmp_path)
    assert changed != first and read[3:] == ["one.py"], "of the same size and the same time of writing, and seen"
    (package / "one.py").write_text("a = 1\n")
    assert version.source_fingerprint(tmp_path) == first
    (package / "three.py").write_text("")
    assert version.source_fingerprint(tmp_path) != first


def test_a_run_s_record_is_the_same_whichever_child_ran_it(tmp_path):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.artifact_store.chain_record import read_record
    from tests.unit.test_the_course_of_a_run_is_read_at_each_chunk_s_end import _job
    digests = []
    for turn in range(2):
        folder = tmp_path / str(turn)
        (folder / "blobs").mkdir(parents=True)
        (folder / "job.json").write_text(json.dumps(_job(folder / "blobs", "square")))
        child = _start(folder, folder / "job.json", folder / "out.json", folder / "receipt.json")
        assert child.wait(120) == 0, (folder / "stderr").read_text()[-2000:]
        manifest = json.loads((folder / "out.json").read_text())
        record = read_record(BlobStore.reader(folder / "blobs"), manifest["record_digest"])
        digests.append([(chain["start"], chain["graph"]["sha256"]) for chain in record["chains"]])
        assert json.loads((folder / "receipt.json").read_text())["status"] == "success"
    assert digests[0] == digests[1] and [start for start, _sha in digests[0]] == ["square"]
