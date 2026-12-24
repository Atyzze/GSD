from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
BUSY = """
import hashlib, signal, sys, threading
sys.path.insert(0, {repo!r})
from graph_scale_dynamics.operations import let_go
stopped = threading.Event()
signal.signal(signal.SIGTERM, lambda *_: stopped.set())
let_go.listen(within=0.5)
print("in", flush=True)
if {holds}:
    with let_go.at_a_stop():
        hashlib.pbkdf2_hmac("sha256", b"a", b"b", {rounds})
else:
    hashlib.pbkdf2_hmac("sha256", b"a", b"b", {rounds})
print("done", stopped.is_set(), flush=True)
"""


def _started(holds: bool, rounds: int) -> subprocess.Popen:
    process = subprocess.Popen([sys.executable, "-c", BUSY.format(repo=str(REPO), holds=holds, rounds=rounds)], stdout=subprocess.PIPE, text=True)
    assert process.stdout.readline().strip() == "in"
    time.sleep(0.2)
    return process


def test_a_worker_in_one_long_engine_call_ends_within_seconds_where_nothing_is_lost_by_it():
    process = _started(True, 400_000_000)
    began = time.monotonic()
    process.send_signal(signal.SIGTERM)
    try:
        assert process.wait(timeout=15) == 0 and time.monotonic() - began < 10.0, (
            "2026-12-24 01:48: thirteen workers making films kept a stop waiting for 132 s, until they were killed")
    finally:
        if process.poll() is None:
            process.kill()


def test_a_run_whose_state_is_to_be_written_is_not_left_by_it():
    process = _started(False, 3_000_000)
    process.send_signal(signal.SIGTERM)
    out, _ = process.communicate(timeout=60)
    assert process.returncode == 0 and out.strip() == "done True", "it went on to its own end and saw the stop there"


def test_a_stop_ends_as_soon_as_nothing_is_left_and_says_what_it_waits_for(tmp_path, monkeypatch):
    from graph_scale_dynamics.operations import startup_reaper as R
    children = [[{"kind": "sim", "pid": 1, "n": 64}, {"kind": "ready", "pid": 2, "n": None}]] * 40 + [[]]
    monkeypatch.setattr(R, "survey_orphan_children", lambda _root: children.pop(0) if len(children) > 1 else children[0])
    now, said = [0.0], []

    def sleep(seconds):
        now[0] += seconds

    assert R.wait_until_gone(tmp_path, [None], 132.0, log=said.append, clock=lambda: now[0], sleep=sleep) is True
    assert now[0] == pytest.approx(6.0, abs=0.5) and len(said) == 1 and said[0].startswith("shutdown: 1 run(s) write where they are, 0 process(es) still end"), said
    children[:] = [[{"kind": "sim", "pid": 1, "n": 64}]]
    assert R.wait_until_gone(tmp_path, [], 5.0, log=said.append, clock=lambda: now[0], sleep=sleep) is False
    assert os.getpid()
