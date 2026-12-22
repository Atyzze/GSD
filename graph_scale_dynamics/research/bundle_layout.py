from __future__ import annotations

import json
from pathlib import Path


def report_path(bundle: Path, name: str) -> Path:
    bundle = Path(bundle)
    code = name.split("-", 1)[0].replace(".json", "").zfill(2)
    flat = bundle / (name if name.endswith(".json") else f"{name}.json")
    if flat.exists():
        return flat
    for candidate in sorted(bundle.glob(f"{code}-*.json")):
        return candidate
    nested = bundle / "reports" / f"{code}.json"
    if nested.exists():
        return nested
    raise FileNotFoundError(
        f"report {code} not found in {bundle}: neither {code}-<slug>.json (dashboard bundle) "
        f"nor reports/{code}.json (report-export) is present")


def read_report(bundle: Path, name: str) -> dict:
    return json.loads(report_path(bundle, name).read_text())
