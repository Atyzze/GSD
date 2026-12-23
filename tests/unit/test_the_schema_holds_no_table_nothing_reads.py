from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "graph_scale_dynamics" / "resources" / "schema" / "schema.sql"
NO_READER_LEFT = "no code writes or reads it; it goes with the schema's next change, which every folder has to take"
KEPT_UNREAD = {"resource_calibration_runs": "no code writes or reads it, but the governor's events keep a key into it",
               "resource_governor_events": NO_READER_LEFT, "report_cycles": NO_READER_LEFT, "infinite_temperature_nulls": NO_READER_LEFT}


def _tables() -> list[str]:
    return re.findall(r"^CREATE TABLE (\w+) \(", SCHEMA.read_text(encoding="utf-8"), flags=re.M)


def test_every_table_of_the_schema_is_named_by_some_code():
    code = "\n".join(path.read_text(encoding="utf-8", errors="ignore")
                     for base in ("graph_scale_dynamics", "tools") for path in (ROOT / base).rglob("*.py")
                     if "__pycache__" not in path.parts)
    unread = [name for name in _tables() if not re.search(rf"\b{re.escape(name)}\b", code)]
    assert sorted(unread) == sorted(KEPT_UNREAD), (
        "a table no code names is dropped from the schema, or kept here with its reason")


def test_the_read_model_s_two_tables_are_gone():
    text = SCHEMA.read_text(encoding="utf-8")
    assert "read_model" not in text and len(_tables()) == 47
