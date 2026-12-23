import math


def _identity(value):
    return value


def normalize_json(value, *, key=str, sequences=(list, tuple), scalar=_identity):
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, dict):
        return {key(k): normalize_json(v, key=key, sequences=sequences, scalar=scalar) for k, v in value.items()}
    if isinstance(value, sequences):
        return [normalize_json(v, key=key, sequences=sequences, scalar=scalar) for v in value]
    return scalar(value)


def preserve_json_keys(value):
    return normalize_json(value, key=_identity)

