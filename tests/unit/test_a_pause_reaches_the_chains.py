from __future__ import annotations

import time

from graph_scale_dynamics.artifact_store.resume_state import STOP_FILE_NAME, stop_file_for
from graph_scale_dynamics.services.worker import main as worker
from tests.support.children import Running

WATCHER = """
import sys, time
from pathlib import Path
stop = Path(sys.argv[1])
end = time.monotonic() + 60
while time.monotonic() < end:
    if stop.exists():
        raise SystemExit(75)
    time.sleep(0.05)
raise SystemExit(1)
"""


def test_the_worker_writes_the_stop_file_the_child_watches(tmp_path, monkeypatch):
    staging = tmp_path / "staging"
    staging.mkdir()
    job_file = staging / "job.json"
    job_file.write_text("{}")
    watched = stop_file_for(job_file)
    assert watched == staging / STOP_FILE_NAME
    child = Running(WATCHER, str(watched))
    monkeypatch.setattr(worker, "CURRENT_CHILD", child)
    started = time.monotonic()
    try:
        worker.stop_current_child(staging, grace=20.0)
        code = child.wait(timeout=5)
        assert code == 75, "the child did not see the stop request"
        assert time.monotonic() - started < 10, "the stop waited out the grace instead of being seen"
    finally:
        if child.poll() is None:
            child.process.kill()
