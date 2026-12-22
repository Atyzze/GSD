from __future__ import annotations

CONTRACT = "gsd-proved-starts-1"
KEY = "proved_starts_run_short"
UNMOVED = "unmoved_starts_run_to"
SHORTEST = 1
RULE = ("a start the paper says cannot move begins at the shortest length instead of its size's own. A run ends when it took no move over two "
        "chunks in a row, so it ends at twice the shortest length, and those moves are the check of the proof. A run that moves after all goes on as any other")
WAITS = ("a start the paper says can move is not called at rest for having taken no move yet: it goes on to the length named here, in multiples of the "
         "law's own sweeps, or to its budget. A run that takes a move ends as any other")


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


__all__ = ["CONTRACT", "KEY", "RULE", "SHORTEST", "UNMOVED", "WAITS", "armed", "first_length", "problems", "unmoved_runs_to"]
