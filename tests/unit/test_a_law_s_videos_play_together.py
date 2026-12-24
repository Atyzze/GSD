from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import imageio_ffmpeg
import pytest

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "tests" / "ui" / "videos_together_check.js"
UI_DIR = ROOT / "graph_scale_dynamics" / "resources" / "ui"

node = shutil.which("node")


@pytest.mark.skipif(node is None, reason="node is not installed")
def test_one_press_plays_every_video_of_a_law_and_they_loop(tmp_path):
    video = tmp_path / "film.mp4"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=108x136:rate=30:duration=2",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video)], check=True, timeout=60)
    result = subprocess.run([node, str(CHECK), str(UI_DIR), str(video)], capture_output=True, text=True, timeout=180)
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    assert result.returncode == 0 and result.stdout.strip().endswith("OK"), result.stdout[-4000:] + result.stderr[-2000:]
