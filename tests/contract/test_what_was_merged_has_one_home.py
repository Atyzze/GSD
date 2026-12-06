from __future__ import annotations

import ast
from functools import lru_cache
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "graph_scale_dynamics"

HOMES = {
    "validate_raw_envelope": "artifact_store/envelope.py",
    "canonical_edges": "artifact_store/envelope.py",
    "array_edge_index": "artifact_store/edge_validation.py",
    "finite_size_fit": "calibration/fitting.py",
    "ladder_trend": "calibration/fitting.py",
    "law_sets": "classes/metrics.py",
    "pairs_moved": "classes/metrics.py",
    "perturbed": "classes/metrics.py",
    "mutation_lock": "db/control_documents.py",
    "retry_fenced_write": "db/fenced_operations.py",
    "release_deadline": "db/repo_shared.py",
    "strict_integer": "domain/numeric.py",
    "finite_number": "domain/numeric.py",
    "parse_finite_number": "domain/numeric.py",
    "median_or_none": "domain/numeric.py",
    "staged_file": "infrastructure/files.py",
    "atomic_write": "infrastructure/files.py",
    "normalize_json": "infrastructure/json_values.py",
    "parse_iso_time": "infrastructure/records.py",
    "gzip_json_rows": "infrastructure/records.py",
    "request_hostname": "infrastructure/request_policy.py",
    "allowed_hostname": "infrastructure/request_policy.py",
    "route_path": "infrastructure/request_policy.py",
    "sides_of": "observability/reading_comparison.py",
    "sample_process_tree": "operations/process_resources.py",
    "reservation_observation": "operations/process_resources.py",
    "terminate_child": "operations/subprocesses.py",
}


@lru_cache(maxsize=1)
def _made_in() -> dict[str, tuple[str, ...]]:
    found: dict[str, list[str]] = {}
    for path in sorted(PACKAGE.rglob("*.py")):
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in HOMES:
                found.setdefault(node.name, []).append(path.relative_to(PACKAGE).as_posix())
    return {name: tuple(homes) for name, homes in found.items()}


@pytest.mark.parametrize("name", sorted(HOMES))
def test_what_was_merged_is_made_in_one_place(name):
    assert _made_in().get(name) == (HOMES[name],), (
        f"{name} has one home, {HOMES[name]}; a module that needs it imports it from there")
