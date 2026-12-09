from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
UI_DIR = ROOT / "graph_scale_dynamics" / "resources" / "ui"
CHECK = ROOT / "tests" / "ui" / "live_select_check.js"

node = shutil.which("node")
requires_node = pytest.mark.skipif(node is None, reason="node is not installed")


@requires_node
def test_a_dropdown_in_a_region_patched_in_place_keeps_its_node_and_focus_through_a_redraw():
    result = subprocess.run([node, str(CHECK), str(UI_DIR)], capture_output=True, text=True, timeout=300)
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    assert result.returncode == 0 and result.stdout.startswith("OK"), result.stdout[-3000:] + result.stderr[-2000:]
