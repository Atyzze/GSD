from __future__ import annotations

import math
from graph_scale_dynamics.domain.names import LATTICES, TWINS

SMALL_WORLD, IN_PIECES, OTHER_DARK = "a random graph at its degree", "in pieces", "unread otherwise"
GIANT_AT_LEAST, REACH_WITHIN = 0.99, 1.5


def dark_of(read: dict, numbers: dict, n: int | None) -> str | None:
    if (read or {}).get("state") != "dark":
        return None
    giant = read.get("giant")
    degree = read.get("degree")
    reach = ((numbers or {}).get("reach") or [None])[0]
    if giant is not None and giant < 0.5:
        return IN_PIECES
    if (giant is not None and giant >= GIANT_AT_LEAST and reach and degree and degree > 2.1 and n
            and reach <= REACH_WITHIN * math.log(n) / math.log(degree - 1)):
        return SMALL_WORLD
    return OTHER_DARK


__all__ = ["GIANT_AT_LEAST", "IN_PIECES", "LATTICES", "OTHER_DARK", "REACH_WITHIN", "SMALL_WORLD", "TWINS", "dark_of"]
