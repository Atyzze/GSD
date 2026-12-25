from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import imageio_ffmpeg
import pytest

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "tests" / "ui" / "law_videos_check.js"
UI_DIR = ROOT / "graph_scale_dynamics" / "resources" / "ui"

node = shutil.which("node")


@pytest.mark.skipif(node is None, reason="node is not installed")
def test_the_videos_of_a_law_play_together_from_their_files_and_go_on_while_the_page_is_redrawn(tmp_path):
    video = tmp_path / "film.mp4"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=108x136:rate=30:duration=2",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video)], check=True, timeout=60)
    result = subprocess.run([node, str(CHECK), str(UI_DIR), str(video)], capture_output=True, text=True, timeout=180)
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    assert result.returncode == 0 and result.stdout.strip().endswith("OK"), result.stdout[-4000:] + result.stderr[-2000:]
