from __future__ import annotations

from pathlib import Path

ROOT_PREFIX = "live_campaign_"


def base_of(report_root: Path) -> Path:
    root = Path(report_root)
    return root.parent if root.name.startswith(ROOT_PREFIX) else root

