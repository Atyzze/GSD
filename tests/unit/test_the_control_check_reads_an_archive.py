from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from graph_scale_dynamics.infrastructure import archives

ROOT = Path(__file__).resolve().parents[2]


def _tool():
    spec = importlib.util.spec_from_file_location("positive_control_tool", ROOT / "tools" / "positive_control.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _study(folder: Path) -> Path:
    study = folder / "study_252_x"
    study.mkdir(parents=True)
    (study / "study.json").write_text(json.dumps({"campaigns": [
        {"campaign_id": "6", "name": "campaign-standing-controls", "bundle": "campaign_6_part"}]}))
    (study / "campaign_6_part").mkdir()
    return study


def test_the_check_reads_an_archive(tmp_path):
    tool = _tool()
    study = _study(tmp_path / "src")
    archive = archives.write(tmp_path / "study.zip", [(path.relative_to(tmp_path / "src").as_posix(), path.read_bytes())
                                                      for path in sorted(study.rglob("*")) if path.is_file()])
    folder = tool._as_folder(archive)
    assert (folder / "study_252_x" / "study.json").is_file()
    assert tool._as_folder(folder) == folder
