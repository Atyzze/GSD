from __future__ import annotations

REFUSED_PREFIX = "REFUSED_"


def refused(bucket) -> bool:
    return bucket is not None and str(bucket).startswith(REFUSED_PREFIX)


def masked(values, buckets) -> list:
    buckets = list(buckets or [])
    return [None if (i < len(buckets) and refused(buckets[i])) else value for i, value in enumerate(values or [])]

