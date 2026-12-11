from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "tests" / "ui" / "quiet_tabs_check.js"
UI_DIR = ROOT / "graph_scale_dynamics" / "resources" / "ui"

node = shutil.which("node")
requires_node = pytest.mark.skipif(node is None, reason="node is not installed")


@requires_node
def test_ten_tabs_of_a_browser_share_one_stream_and_a_hidden_tab_asks_nothing():
    result = subprocess.run([node, str(CHECK), str(UI_DIR)], capture_output=True, text=True, timeout=180)
    assert result.returncode == 0 and result.stdout.strip().endswith("OK"), result.stdout[-4000:] + result.stderr[-2000:]
