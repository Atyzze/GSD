from __future__ import annotations

import math


def kept(radius, random_radius, start_radius) -> float | None:
    if not radius or not random_radius or not start_radius or start_radius <= random_radius:
        return None
    return math.log(radius / random_radius) / math.log(start_radius / random_radius)
