from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
UI_DIR = ROOT / "graph_scale_dynamics" / "resources" / "ui"
CHECK = ROOT / "tests" / "ui" / "progress_row_check.js"
NODE = shutil.which("node")
requires_node = pytest.mark.skipif(NODE is None, reason="node is not installed")

NARROW_LABEL = ".study-live-camp{display:grid;grid-template-columns:2.4em minmax(120px,200px) minmax(0,1fr);"


def _run(ui_dir: Path) -> subprocess.CompletedProcess:
    result = subprocess.run([NODE, str(CHECK), str(ui_dir)], capture_output=True, text=True, timeout=300)
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    return result


@requires_node
def test_the_dex_write_and_the_merge_draw_their_label_bar_words_and_button_side_by_side():
    result = _run(UI_DIR)
    assert result.returncode == 0 and result.stdout.startswith("OK 2 progress rows"), (
        result.stdout[-3000:] + result.stderr[-2000:])


@requires_node
def test_the_check_sees_a_label_under_the_bar_and_a_button_squeezed_onto_a_line_of_its_own(tmp_path):
    scratch = tmp_path / "ui"
    shutil.copytree(UI_DIR, scratch)
    css = scratch / "system.css"
    source = css.read_text(encoding="utf-8")
    fixed = ".study-live-camp{display:grid;grid-template-columns:minmax(2.4em,max-content) minmax(120px,200px) minmax(0,1fr);"
    assert source.count(fixed) == 1, "the progress row's rule changed; update this test"
    source = source.replace(fixed, NARROW_LABEL)
    source = source.replace(".study-live-camp.map-dex-writing{", ".study-live-camp.map-dex-writing-gone{")
    css.write_text(source, encoding="utf-8")
    result = _run(scratch)
    assert result.returncode != 0, result.stdout[-3000:]
    assert 'mapDexWriting: its b "writing" runs past its box' in result.stdout, result.stdout[-3000:]
    assert 'its button "stop and write again" falls to a line of its own' in result.stdout, result.stdout[-3000:]
