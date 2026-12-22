from __future__ import annotations

import math


ON_PIECES, ON_A_GIANT = "on pieces", "on a giant"
PIECES_BELOW = 0.5


def _first(block) -> float | None:
    value = block[0] if isinstance(block, (list, tuple)) and block else block
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) else None


def side_of_a_line(read: dict) -> str:
    from graph_scale_dynamics.observability import conditions as C
    giant = _first(read.get("giant"))
    return ON_PIECES if read.get("did") == C.IN_PIECES or (giant is not None and giant < PIECES_BELOW) else ON_A_GIANT


def of_start(read: dict | None, numbers: dict | None, n, shape: str | None) -> list[str]:
    from graph_scale_dynamics.operations import compressed_classes as K
    from graph_scale_dynamics.research import behaviours as B
    state = (read or {}).get("state")
    out = []
    if state == B.DARK:
        why = K.dark_of(read or {}, numbers or {}, int(n) if n else None)
        if why:
            out.append(why)
    elif state == B.LINE:
        out.append(side_of_a_line(read or {}))
    if shape and state not in (B.EMPTY, None):
        out.append(shape)
    return out


def of_conditions(found: dict | None) -> dict[str, list[str]]:
    from graph_scale_dynamics.observability import schemes as S
    starts = (found or {}).get("starts") or {}
    numbers = (found or {}).get("numbers") or {}
    shapes = (found or {}).get("shapes") or {}
    out = {}
    for start, read in sorted(starts.items()):
        shape = shapes.get(start) or S.shape_by_curvature(numbers.get(start))
        out[start] = of_start(read, numbers.get(start), (found or {}).get("n"), shape)
    return out


def searchable(tags: dict[str, list[str]]) -> list[str]:
    return sorted(f"{start}: {tag}" for start, held in tags.items() for tag in held)


__all__ = ["ON_A_GIANT", "ON_PIECES", "PIECES_BELOW", "of_conditions", "of_start", "searchable", "side_of_a_line"]
