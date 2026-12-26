from __future__ import annotations

OF_A_SOURCE, COOLED_FROM = 1_000_000_000, 500_000_000
STEADY_SQL = f"seed % {OF_A_SOURCE} < {COOLED_FROM}"


def is_cooled(seed) -> bool:
    return int(seed or 0) % OF_A_SOURCE >= COOLED_FROM


__all__ = ["COOLED_FROM", "OF_A_SOURCE", "STEADY_SQL", "is_cooled"]
