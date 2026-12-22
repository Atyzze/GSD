import gzip
import itertools
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from uuid import UUID

import pytest
from graph_scale_dynamics.domain.numeric import finite_number, parse_finite_number, median_or_none
from graph_scale_dynamics.infrastructure.json_values import normalize_json, preserve_json_keys, report_json
from graph_scale_dynamics.infrastructure.records import gzip_json_rows, parse_iso_time


def reference(a, b):
    pairs = list(itertools.combinations(sorted(set(a) & set(b)), 2))
    return sum((a[i] == a[j]) != (b[i] == b[j]) for i, j in pairs) / len(pairs) if pairs else 0.0


def test_numeric_and_json_policies_do_not_conflate_types():
    assert finite_number(True) is None and finite_number("1") is None
    assert parse_finite_number(True) == 1 and parse_finite_number("1") == 1
    for v in (float("inf"), float("nan"), 10 ** 400):
        assert finite_number(v) is None and parse_finite_number(v) is None
    assert median_or_none([]) is None and median_or_none([3, 1, 2, 4]) == 2.5
    value = {1: (1.0, float('nan'), {2: float('inf')})}
    assert normalize_json(value) == {"1": [1.0, None, {"2": None}]}
    assert preserve_json_keys(value) == {1: [1.0, None, {2: None}]}
    special = [Decimal("2.0"), Decimal("2.25"), Decimal("NaN"), datetime(2026, 1, 1, tzinfo=timezone.utc),
               Path("abc"), UUID(int=0)]
    assert report_json(special) == [2, 2.25, None, "2026-01-01T00:00:00+00:00", "abc", "00000000-0000-0000-0000-000000000000"]
    assert normalize_json(Decimal("2.0")) == Decimal("2.0")


def test_record_reader_missing_policy_and_iso_time(tmp_path):
    path = tmp_path / 'rows.gz'
    assert list(gzip_json_rows(path, missing_ok=True)) == []
    with pytest.raises(FileNotFoundError):
        list(gzip_json_rows(path))
    with gzip.open(path, 'wt', encoding='utf-8') as stream:
        stream.write('{"a":1}\n\n{"a":2}\n')
    assert list(gzip_json_rows(path)) == [{"a": 1}, {"a": 2}]
    assert parse_iso_time('2026-01-01T00:00:00Z') == datetime(2026, 1, 1, tzinfo=timezone.utc)
    assert parse_iso_time('bad') is None
