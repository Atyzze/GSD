from __future__ import annotations

import json
from pathlib import Path


def _pair(a: int, b: int) -> tuple[int, int]:
    return (a, b) if a < b else (b, a)


def plain_torus(side: int) -> tuple[int, frozenset]:
    n = int(side) * int(side)
    edges = set()
    for x in range(side):
        for y in range(side):
            edges.add(_pair(x * side + y, ((x + 1) % side) * side + y))
            edges.add(_pair(x * side + y, x * side + (y + 1) % side))
    return n, frozenset(edges)


def survey(n: int) -> dict:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.engine import engine as E
    from graph_scale_dynamics.scheduling import limits
    spec = json.loads((Path(PROJECT_ROOT) / "graph_scale_dynamics" / "resources" / "configs"
                       / "campaign_engine_survey.json").read_text(encoding="utf-8"))
    unit = limits.work_unit(spec)
    return {"budget": int(limits.work_budget(spec, int(n))), "weights": [int(unit["weights"][part]) for part in E.WORK_PARTS]}


__all__ = ["plain_torus", "survey"]
