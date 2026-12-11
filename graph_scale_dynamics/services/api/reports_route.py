from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.operations import campaign_control, quiet_report

KEY = "fleet"
SECONDS = 2.0


def status(repo, root=None) -> dict:
    with repo:
        said = {"in_flight": quiet_report.work_in_flight(repo), "quiet_report": quiet_report.state(repo),
                "reporting_campaign_id": campaign_control.reporting_focus(repo)}
    return {"said": said, "root": root() if callable(root) else root}


def manifest(path: Path | None) -> dict | None:
    if path is None or not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
