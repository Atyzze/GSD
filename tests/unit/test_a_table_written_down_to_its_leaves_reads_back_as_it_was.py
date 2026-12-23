from __future__ import annotations

import copy
import gc
import json
import random

import pytest

from graph_scale_dynamics.operations import dex_leaves as L

ROWS = [
    {"n": 64, "law": "a", "final_edges": 65, "final_mean_degree": 2.0312, "census": {"edges": 65, "cliques": {"k4": 0, "exact": True}, "sizes": {"64": 1}},
     "start_counts": {"end_edges": 65, "kept": 10}, "course": [{"sweeps": 30, "edges": 60}, {"sweeps": 60, "edges": 65, "giant": 1.0}], "seconds": 0.12},
    {"n": 64, "law": "a", "final_edges": 65, "final_mean_degree": 2.0312, "census": None, "start_counts": {}, "course": [], "seconds": 0.12},
    {"n": 64, "law": "a", "final_edges": None, "final_mean_degree": None, "course": None, "along": [[1, 2], [3]], "word": ""},
    {"n": 256, "law": "b", "final_edges": 0, "final_mean_degree": 0.0, "census": {"edges": 7, "cliques": {"k4": 0, "exact": 1}, "sizes": {}}, "peak_mean_degree": 1.5},
    {}]


def _same(rows: list[dict]) -> bool:
    before = copy.deepcopy(rows)
    raw, columns = L.encoded(rows)
    back = L.decoded(raw, rows=len(rows), columns=columns)
    return rows == before and json.dumps(back, sort_keys=True) == json.dumps(rows, sort_keys=True)


def test_every_row_reads_back_as_it_was_with_what_is_absent_absent_and_what_is_none_none():
    assert _same(ROWS) and _same([]) and _same([{}, {"a": 1}]) and _same([{"a": None}]) and _same([{"a": {}}, {"a": {"b": None}}]) and _same([{"a": [{}]}, {"a": [1]}])
    assert _same([{"a": True}, {"a": 1}, {"a": 1.0}, {"a": "1"}]), "one, one point nought and true are three things"


def test_rows_drawn_at_random_read_back_as_they_were():
    draw = random.Random(1137)

    def value(depth: int):
        kind = draw.randrange(9)
        if kind == 0 and depth:
            return {draw.choice("abcdef"): value(depth - 1) for _ in range(draw.randrange(4))}
        if kind == 1 and depth:
            return [value(depth - 1) for _ in range(draw.randrange(4))]
        return draw.choice([None, True, False, 0, 1, -3, 2.5, "x", "", 65])
    for _ in range(300):
        rows = [{key: value(3) for key in draw.sample(["n", "census", "final_edges", "final_mean_degree", "a", "course"], draw.randrange(1, 6))}
                for _ in range(draw.randrange(1, 30))]
        assert _same(rows), rows


def test_a_column_the_row_holds_elsewhere_is_said_once():
    rows = [{"n": 100, "final_edges": 3 * k, "final_mean_degree": round(6 * k / 100, 4), "census": {"edges": 3 * k}} for k in range(200)]
    rows[7]["census"]["edges"] = 1
    raw, columns = L.encoded(rows)
    lines = {tuple(line["at"]): line for line in map(json.loads, raw.decode().splitlines())}
    assert lines[("final_mean_degree",)]["how"] == "mean_degree" and lines[("final_mean_degree",)]["but"] == []
    assert lines[("census", "edges")]["how"] == "same" and lines[("census", "edges")]["but"] == [[7, 1]], "the one that differs is written"
    assert L.decoded(raw, rows=200, columns=columns) == rows


def test_a_column_of_one_value_costs_one_line_and_the_collector_is_left_as_it_was():
    raw, _columns = L.encoded([{"study": "195"}] * 5000)
    assert len(raw) < 80 and gc.isenabled()


@pytest.mark.parametrize("change", [
    lambda line: line.update(values=line["values"][:-1]), lambda line: line.update(absent=[[0, 99]]), lambda line: line.update(absent=[[-1, 1]]),
    lambda line: line.update(at=["other"]), lambda line: line.update(at=[]), lambda line: line.pop("values")])
def test_a_table_that_is_not_what_its_manifest_says_is_refused(change):
    raw, columns = L.encoded([{"a": k} for k in range(9)])
    line = json.loads(raw)
    change(line)
    with pytest.raises(ValueError):
        L.decoded(json.dumps(line).encode() + b"\n", rows=9, columns=columns)


def test_a_rule_this_build_does_not_know_is_refused():
    raw, columns = L.encoded([{"n": 4, "final_edges": k, "final_mean_degree": round(k / 2, 4)} for k in range(9)])
    with pytest.raises(ValueError, match="does not know"):
        L.decoded(raw.replace(b"mean_degree\",\"of", b"other\",\"of").replace(b'"how":"mean_degree"', b'"how":"other"'), rows=9, columns=columns)
