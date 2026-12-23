from __future__ import annotations

from decimal import Decimal
import datetime as dt
import math
from pathlib import Path
from typing import Any

import numpy as np


def _json_path(parent: str, key: Any) -> str:
    if isinstance(key, int):
        return f"{parent}[{key}]"
    text = str(key)
    return f"{parent}.{text}" if parent else text


def sanitize_json(payload: Any, *, max_examples: int = 32) -> tuple[Any, dict]:
    clean, diagnostics = _sanitizer(max_examples)
    return clean(payload, "$"), _totals(diagnostics)


def _sanitizer(max_examples: int):
    diagnostics = {
        "nonfinite_values_replaced": 0,
        "converted_values": 0,
        "key_collisions": 0,
        "examples": [],
    }

    def note(path: str, kind: str, value: Any) -> None:
        if len(diagnostics["examples"]) < int(max_examples):
            diagnostics["examples"].append({
                "path": path or "$",
                "kind": kind,
                "value": str(value),
            })

    def clean(value: Any, path: str) -> Any:
        if value is None or isinstance(value, (str, bool, int)):
            return value
        if isinstance(value, float):
            if math.isfinite(value):
                return value
            diagnostics["nonfinite_values_replaced"] += 1
            note(path, "nonfinite_float_replaced_with_null", value)
            return None
        if isinstance(value, Decimal):
            try:
                out = float(value)
            except (TypeError, ValueError, OverflowError):
                diagnostics["converted_values"] += 1
                note(path, "decimal_converted_to_string", value)
                return str(value)
            if not math.isfinite(out):
                diagnostics["nonfinite_values_replaced"] += 1
                note(path, "nonfinite_decimal_replaced_with_null", value)
                return None
            diagnostics["converted_values"] += 1
            return out
        if isinstance(value, np.generic):
            diagnostics["converted_values"] += 1
            return clean(value.item(), path)
        if isinstance(value, np.ndarray):
            diagnostics["converted_values"] += 1
            return clean(value.tolist(), path)
        if isinstance(value, (dt.datetime, dt.date, dt.time)):
            diagnostics["converted_values"] += 1
            return value.isoformat()
        if isinstance(value, Path):
            diagnostics["converted_values"] += 1
            return str(value)
        if isinstance(value, memoryview):
            diagnostics["converted_values"] += 1
            return bytes(value).hex()
        if isinstance(value, (bytes, bytearray)):
            diagnostics["converted_values"] += 1
            return bytes(value).hex()
        if isinstance(value, dict):
            out = {}
            for key, item in value.items():
                skey = key if isinstance(key, str) else str(key)
                if skey != key:
                    diagnostics["converted_values"] += 1
                if skey in out:
                    diagnostics["key_collisions"] += 1
                    note(_json_path(path, skey), "stringified_key_collision_overwrote_value", key)
                out[skey] = clean(item, _json_path(path, skey))
            return out
        if isinstance(value, (set, frozenset)):
            diagnostics["converted_values"] += 1
            cleaned_members = [clean(item, _json_path(path, i)) for i, item in enumerate(value)]
            try:
                return sorted(cleaned_members, key=lambda m: (type(m).__name__, repr(m)))
            except TypeError:  # pragma: no cover
                diagnostics["converted_values"] += 1
                note(path, "unorderable_set_left_in_iteration_order", type(value).__name__)
                return cleaned_members
        if isinstance(value, (list, tuple)):
            if not isinstance(value, list):
                diagnostics["converted_values"] += 1
            return [clean(item, _json_path(path, i)) for i, item in enumerate(value)]

        diagnostics["converted_values"] += 1
        note(path, "unsupported_scalar_converted_to_string", type(value).__name__)
        return str(value)

    return clean, diagnostics


def _totals(diagnostics: dict) -> dict:
    diagnostics["total_values_changed"] = (
        diagnostics["nonfinite_values_replaced"] + diagnostics["converted_values"]
    )
    diagnostics["examples_truncated"] = (
        diagnostics["total_values_changed"] > len(diagnostics["examples"])
    )
    return diagnostics

