from __future__ import annotations

import ast
import itertools
from pathlib import Path


from graph_scale_dynamics.dsl.dsl import OPERATORS
from graph_scale_dynamics.engine.engine import configuration_energy

ANCHORED = [op for op in OPERATORS if "k" in OPERATORS[op]["params"]]
ROOT = Path(__file__).resolve().parents[2]


def _term(op: str, params: dict | None = None, c0: float = 1.0, scale: str = "one") -> dict:
    return {"op": op, "params": dict(params or {}), "coeff": {"c0": c0, "scale": scale}}


def _law(*terms) -> dict:
    return {"dsl_version": 1, "init": "empty", "terms": [_term(*term) for term in terms],
            "dynamics": {"kind": "equilibrium", "beta": 1.0,
                         "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}, "sweeps": 30}}


def _cases():
    for op in OPERATORS:
        for k in ((1, 2, 3, 5) if op in ANCHORED else (None,)):
            yield op, ({"k": k} if k is not None else {})


def _relative(law, n, edges) -> float:
    return configuration_energy(law, n, edges) - configuration_energy(law, n, [])


def _girth_six(d: int) -> tuple[int, list[tuple[int, int]]]:
    if d == 2:
        return 8, [(i, (i + 1) % 8) for i in range(8)]
    q = d - 1
    points = sorted({tuple(x * pow(next(v for v in p if v), -1, q) % q for x in p)
                     for p in itertools.product(range(q), repeat=3) if any(p)})
    edges = [(i, len(points) + j) for i, a in enumerate(points) for j, b in enumerate(points)
             if sum(x * y for x, y in zip(a, b, strict=True)) % q == 0]
    return 2 * len(points), edges


def test_nothing_in_the_sampler_reads_the_runaway():
    for name in ("blind.py", "main.py"):
        tree = ast.parse((ROOT / "graph_scale_dynamics" / "services" / "proposer" / name).read_text(encoding="utf-8"))
        modules = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
        names = {alias.name for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))
                 for alias in node.names}
        assert "graph_scale_dynamics.research.runaway_energy" not in modules and "runaway" not in names, name
