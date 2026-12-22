from __future__ import annotations

import datetime as dt
import enum
import json
import math
import random
import tracemalloc
from collections import OrderedDict
from decimal import Decimal
from pathlib import Path

import numpy as np
import pytest

from graph_scale_dynamics.research.strict_json import (sanitize_json)

GIB = 1024 ** 3


class Color(enum.IntEnum):
    RED = 3


class Word(str, enum.Enum):
    A = "alpha"


class MyList(list):
    pass


class MyStr(str):
    pass


CONSTANT = {"k": [1, 2, (3, 4)], "d": Decimal("1.5")}


def _leaf(r):
    return r.choice([
        None, True, False, 0, 7, -3, 10 ** 30, 1.5, -0.0, float("nan"), float("inf"), -float("inf"),
        "s", "", "\ud800", "é", Decimal("1.25"), Decimal("NaN"), Decimal("sNaN"), Decimal("Infinity"),
        np.float64(2.5), np.float64("nan"), np.int64(4), np.bool_(True), np.str_("np"), np.float32(0.5),
        Color.RED, Word.A, MyStr("my"), dt.datetime(2026, 9, 30, 1, 2, 3), dt.date(2026, 9, 30), dt.time(4, 5),
        Path("/x/y"), b"\x00\x01", memoryview(b"ab"), bytearray(b"z"), np.array([1.0, np.nan]), complex(1, 2),
    ])


def _tree(r, depth):
    if depth <= 0 or r.random() < 0.3:
        return _leaf(r)
    kind = r.random()
    if kind < 0.35:
        return {r.choice("abcdef") + str(r.randint(0, 3)): _tree(r, depth - 1) for _ in range(r.randint(0, 5))}
    if kind < 0.45:
        return {r.choice([1, "1", 2, True, None, 2.5, ("t", 1), MyStr("m"), "x"]): _tree(r, depth - 1)
                for _ in range(r.randint(1, 4))}
    if kind < 0.75:
        return [_tree(r, depth - 1) for _ in range(r.randint(0, 5))]
    if kind < 0.8:
        return tuple(_tree(r, depth - 1) for _ in range(r.randint(0, 3)))
    if kind < 0.85:
        return {r.choice([1, 2, "a", "b", 2.5, None, False, Color.RED, np.float64(1.0)]) for _ in range(r.randint(0, 4))}
    if kind < 0.9:
        return OrderedDict((str(i), _tree(r, depth - 1)) for i in range(r.randint(0, 3)))
    if kind < 0.95:
        return MyList(_tree(r, depth - 1) for _ in range(r.randint(0, 3)))
    return CONSTANT


def _snapshot(seed):
    r = random.Random(seed)
    shared = [Decimal("2.5"), {"z": float("nan")}, (1, 2)]
    return {"campaign_snapshots": [{"campaign_id": "1", "rows": _tree(r, 5)}], "first": shared, "again": shared,
            "constant": CONSTANT, "tail": [_tree(r, 3) for _ in range(3)]}


def _round_trip(snapshot):
    cleaned, sanitization = sanitize_json(snapshot)
    if isinstance(cleaned, dict):
        cleaned = dict(cleaned, _snapshot_json_sanitization=sanitization)
    return json.loads(json.dumps(cleaned, separators=(",", ":"), allow_nan=False)), sanitization


def _same(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return list(a) == list(b) and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b, strict=True))
    if isinstance(a, float):
        return (math.isnan(a) and math.isnan(b)) or (a == b and math.copysign(1, a) == math.copysign(1, b))
    return a == b


class _Cursor:
    def __init__(self, rows):
        self.rows = list(rows)

    def fetchmany(self, size):
        out, self.rows = self.rows[:size], self.rows[size:]
        return out


class _Conn:
    def __init__(self, rows, stream):
        self.rows, self.asked = rows, []
        if stream:
            self.stream = lambda sql, args, size: (self.asked.append(size), iter(self.rows))[1]

    def execute(self, sql, args):
        return _Cursor(self.rows)


def _root(tmp_path, campaign, **files):
    folder = tmp_path / f"live_campaign_{campaign}"
    folder.mkdir(exist_ok=True)
    for name, body in files.items():
        (folder / name).write_text(json.dumps(body))


