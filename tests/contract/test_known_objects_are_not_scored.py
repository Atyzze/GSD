from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CALIBRATION_PACKAGE = ROOT / "graph_scale_dynamics" / "calibration"

SCORE_MODULE_MARKERS = ("score",)


def _imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
            names.update(f"{node.module}.{alias.name}" for alias in node.names)
    return names


def test_the_instrument_does_not_import_the_score():
    offenders = {}
    for path in sorted(CALIBRATION_PACKAGE.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        hits = sorted(name for name in _imported_modules(path)
                      if any(marker in name for marker in SCORE_MODULE_MARKERS))
        if hits:
            offenders[path.relative_to(ROOT).as_posix()] = hits
    assert offenders == {}, (
        "the calibration package imported the score. The instrument says how far a "
        f"reading can be trusted and never how interesting it is: {offenders}")
