from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
UI_DIR = ROOT / "graph_scale_dynamics" / "resources" / "ui"
SMOKE = ROOT / "tests" / "ui" / "candidate_smoke.js"
LIVE = ROOT / "tests" / "ui" / "live_law_check.js"

node = shutil.which("node")
requires_node = pytest.mark.skipif(node is None, reason="node is not installed")


@requires_node
def test_a_law_page_left_open_ten_minutes_never_rebuilds_its_root_and_keeps_its_scroll(tmp_path):
    dump = tmp_path / "law.json"
    smoke = subprocess.run([node, str(SMOKE), str(UI_DIR)], capture_output=True, text=True, timeout=300,
                           env=dict(os.environ, GSD_LAW_DUMP=str(dump)))
    assert smoke.returncode == 0 and dump.is_file(), smoke.stdout[-2000:] + smoke.stderr[-2000:]
    result = subprocess.run([node, str(LIVE), str(UI_DIR), str(dump)], capture_output=True, text=True, timeout=600,
                            env=dict(os.environ, GSD_LIVE_MINUTES="10"))
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    assert result.returncode == 0 and result.stdout.startswith("OK 10 minutes"), result.stdout[-4000:] + result.stderr[-2000:]
