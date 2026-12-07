from __future__ import annotations

import signal
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

ASKS = "import signal; print('ignored' if signal.getsignal(signal.SIGINT) is signal.SIG_IGN else 'heard')"
A_PLAIN_CHILD = f"""
import subprocess, sys
sys.exit(subprocess.Popen([sys.executable, "-c", {ASKS!r}]).wait())
"""
A_LANE = f"""
import os, sys
sys.path.insert(0, {str(ROOT)!r})
from tools import test_suite
sys.exit(test_suite.start_lane([sys.executable, "-c", {ASKS!r}], dict(os.environ), None).wait())
"""


def _as_a_detached_script_starts_it() -> None:
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    signal.signal(signal.SIGQUIT, signal.SIG_IGN)


def _said(script: str) -> str:
    done = subprocess.run([sys.executable, "-c", script], preexec_fn=_as_a_detached_script_starts_it,
                          capture_output=True, text=True, timeout=120, cwd=ROOT)
    assert done.returncode == 0, done.stderr[-2000:]
    return done.stdout.strip()


def test_a_script_started_detached_hands_its_children_an_ignored_interrupt():
    assert _said(A_PLAIN_CHILD) == "ignored", (
        "a shell without job control starts `&` with SIGINT ignored, and every child inherits it")


def test_a_lane_is_started_with_the_interrupt_a_terminal_gives_it():
    assert _said(A_LANE) == "heard", (
        "a fleet a test starts must hear signal 2 however the lane itself was started: "
        "tests/integration/test_a_restart_makes_a_new_admin_link.py stops one with it")
