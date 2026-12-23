from __future__ import annotations

KEY = "proved_starts_run_short"
UNMOVED = "unmoved_starts_run_to"
SHORTEST = 1


def armed(spec: dict | None) -> bool:
    return ((spec or {}).get("limits") or {}).get(KEY) is True


def first_length(spec: dict | None, law: dict, start: str, n: int, asked: int) -> int:
    from graph_scale_dynamics.research import frozen_paper
    return SHORTEST if asked > SHORTEST and armed(spec) and frozen_paper.untouched(law, start, int(n)) else asked


def unmoved_runs_to(spec: dict | None, law: dict, start: str, n: int) -> dict:
    from graph_scale_dynamics.research import frozen_paper
    asked = ((spec or {}).get("limits") or {}).get(UNMOVED)
    return {UNMOVED: int(asked)} if asked and frozen_paper.untouched(law, start, int(n)) is False else {}


def problems(limits: dict) -> list[str]:
    wrong = [] if limits.get(KEY) is None or isinstance(limits[KEY], bool) else [f"limits.{KEY} is true or false"]
    asked = limits.get(UNMOVED)
    return wrong + ([] if asked is None or (isinstance(asked, int) and not isinstance(asked, bool) and asked > 0)
                    else [f"limits.{UNMOVED} is a positive integer"])


__all__ = ["KEY", "SHORTEST", "UNMOVED", "armed", "first_length", "problems", "unmoved_runs_to"]
