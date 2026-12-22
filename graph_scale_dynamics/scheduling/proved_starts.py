from __future__ import annotations

CONTRACT = "gsd-proved-starts-1"
KEY = "proved_starts_run_short"
SHORTEST = 1
RULE = ("a start the paper says cannot move begins at the shortest length instead of its size's own. A run ends when it took no move over two "
        "chunks in a row, so it ends at twice the shortest length, and those moves are the check of the proof. A run that moves after all goes on as any other")


def armed(spec: dict | None) -> bool:
    return ((spec or {}).get("limits") or {}).get(KEY) is True


def first_length(spec: dict | None, law: dict, start: str, n: int, asked: int) -> int:
    from graph_scale_dynamics.research import frozen_paper
    return SHORTEST if asked > SHORTEST and armed(spec) and frozen_paper.untouched(law, start, int(n)) else asked


def problems(limits: dict) -> list[str]:
    return [] if limits.get(KEY) is None or isinstance(limits[KEY], bool) else [f"limits.{KEY} is true or false"]


__all__ = ["CONTRACT", "KEY", "RULE", "SHORTEST", "armed", "first_length", "problems"]
