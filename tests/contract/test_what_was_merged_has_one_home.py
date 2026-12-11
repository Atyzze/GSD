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


def _frozen(relative: str) -> bool:
    from graph_scale_dynamics.domain.science_identity import FROZEN_FILES, FROZEN_TREES

    path = f"graph_scale_dynamics/{relative}"
    return path in FROZEN_FILES or any(path.startswith(tree + "/") for tree in FROZEN_TREES)


@lru_cache(maxsize=1)
def _names_set() -> dict[tuple, tuple[str, ...]]:
    found: dict[tuple, list[str]] = {}
    for path in sorted(PACKAGE.rglob("*.py")):
        relative = path.relative_to(PACKAGE).as_posix()
        if _frozen(relative):
            continue
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if not (isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                    and node.targets[0].id.isupper()):
                continue
            try:
                value = ast.literal_eval(node.value)
            except ValueError:
                continue
            if isinstance(value, (tuple, list, set, frozenset)) and len(value) >= 2 and all(isinstance(v, str) for v in value):
                key = tuple(sorted(value)) if isinstance(value, (set, frozenset)) else tuple(value)
                found.setdefault(key, []).append(f"{relative}:{node.targets[0].id}")
    return {key: tuple(where) for key, where in found.items()}


def test_no_list_of_names_is_set_alike_in_two_modules():
    twice = {key: where for key, where in _names_set().items() if len({w.split(":")[0] for w in where}) > 1}
    assert not twice, ("a list of names set alike in two modules has one home, domain/names.py or the first module "
                       f"that set it; the others import it: {twice}")


def test_the_names_home_says_what_the_frozen_sources_say():
    from graph_scale_dynamics.decisions import engine as decisions
    from graph_scale_dynamics.decisions import structure_gate
    from graph_scale_dynamics.domain import names
    from graph_scale_dynamics.engine import engine
    from graph_scale_dynamics.observability import law_score, space_score, two_chains
    from graph_scale_dynamics.operations import study_design

    assert names.PROBES == decisions.PROBES == law_score.PROBES == two_chains.PROBES
    assert names.SPACE_PROBES == space_score.DIMENSION_PROBES
    assert names.TWINS == structure_gate.CHAINS == two_chains.CHAINS == space_score.CHAINS
    assert names.SIGNS == engine.ACCOUNTING_SIGNS
    assert study_design.STARTS_READING_KEYS == decisions.SPEC_DECIDES_WHEN
    from graph_scale_dynamics.domain import chain_list

    assert names.TWINS == (chain_list.FROM_EMPTY, chain_list.GIVEN)
