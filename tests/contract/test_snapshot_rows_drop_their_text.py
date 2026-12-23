from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "graph_scale_dynamics"
RAW = {"metrics_json", "summary_json"}

MAY_NAME = {
    "db/repo_campaigns.py": "the repository's own queries and writers, on database rows",
    "db/repo_candidates.py": "the repository's own queries and writers, on database rows",
    "db/repo_records.py": "the repository's own queries and writers, on database rows",
    "db/repo_jobs.py": "a kept run copies its twin's measurement row in the database",
    "research/anchors.py": "anchors read rung summaries from the database",
    "services/api/landscape_worker.py": "the landscape reads database rows",
    "services/api/main.py": "the API's pages read database rows",
    "services/api/explorer_rows.py": "a law's row of the Explorer, read from database rows",
    "reporting/study_tables.py": "the study's tables read rung summaries from the database a page at a time",
    "operations/outliers.py": "the outliers' queue reads rung summaries from the database",
    "services/api/law_elsewhere.py": "the law page reads the rung summaries of the law's other campaigns from the database",
}


def _named(path: Path) -> list[ast.Constant]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return [node for node in ast.walk(tree) if isinstance(node, ast.Constant) and node.value in RAW]


def test_only_the_listed_modules_name_the_raw_columns():
    naming = {path.relative_to(PACKAGE).as_posix() for path in PACKAGE.rglob("*.py")
              if "__pycache__" not in path.parts and _named(path)}
    assert naming <= set(MAY_NAME), (
        "a module that reads a row's raw JSON column is listed with its reason: "
        f"{sorted(naming - set(MAY_NAME))}")
    assert set(MAY_NAME) <= naming, f"no longer named, so no longer listed: {sorted(set(MAY_NAME) - naming)}"
