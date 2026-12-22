from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "tests" / "ui" / "explorer_follows_check.js"
UI_DIR = ROOT / "graph_scale_dynamics" / "resources" / "ui"

node = shutil.which("node")


@pytest.mark.skipif(node is None, reason="node is not installed")
def test_two_laws_that_changed_are_two_rows_drawn_and_the_list_is_not_read_again():
    result = subprocess.run([node, str(CHECK), str(UI_DIR)], capture_output=True, text=True, timeout=180)
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    assert result.returncode == 0 and result.stdout.strip().endswith("OK"), result.stdout[-4000:] + result.stderr[-2000:]
