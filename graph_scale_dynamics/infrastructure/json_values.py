from datetime import date, datetime, time
from decimal import Decimal
from pathlib import Path
from uuid import UUID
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


def _report_scalar(value):
    if isinstance(value, Decimal):
        if not value.is_finite():
            return None
        integral = value.to_integral_value()
        return int(integral) if value == integral else float(value)
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, (UUID, Path)):
        return str(value)
    return value


def report_json(value):
    return normalize_json(value, sequences=(list, tuple, set), scalar=_report_scalar)
