from __future__ import annotations

import pytest

from graph_scale_dynamics.research import side_by_side as SS


def _run(seed, seconds, *, law="a", n=1024, moves=1000, **more):
    return dict({"candidate_id": law, "chain": "bcc", "n": n, "seed": seed, "moves": moves, "accepted_moves": 10, "final_edges": 50, "peak_edges": 90, "max_degree": 7, "work_units": moves * 10,
                 "termination": None, "seconds": seconds, "ran": True}, **more)


def test_the_same_run_must_have_the_same_counts_and_says_how_much_faster_it_went():
    before = SS.runs([_run(0, 3.0), _run(1, 4.0), _run(2, 9.0), _run(5, 1.0)])
    after = SS.runs([_run(0, 1.0, engine="vector"), _run(1, 2.0, engine="vector"), _run(2, 9.0, moves=3000, engine="vector"), _run(7, 1.0)])
    found = SS.compared(before, after)
    assert found["runs"] == 3 and found["apart"] == [] and found["engines"] == [["rust"], ["vector"]]
    size, = found["sizes"]
    assert size["as_long"] == 2 and size["middle"] == 3.0 and size["times_as_fast"] == pytest.approx((16.0 / 30000) / (12.0 / 50000), abs=1e-3)


def test_a_count_that_differs_is_named_and_the_longest_run_of_a_seed_speaks():
    before = SS.runs([_run(0, 3.0, moves=10), _run(0, 3.0), _run(1, 3.0)])
    after = SS.runs([_run(0, 1.0, final_edges=51), _run(1, 1.0, ran=False)])
    assert SS.compared(before, after)["apart"] == [["a", "bcc", 1024, 0, {"final_edges": [50, 51]}]]
    assert SS.compared(before, {})["sizes"] == []


def test_the_tool_says_both(tmp_path, monkeypatch, capsys):
    from tools import runs_side_by_side as tool
    monkeypatch.setattr(tool.S194, "table", lambda path, _name: [_run(0, 3.0)] if path.name == "one" else [_run(0, 1.5, engine="vector", max_degree=8)])
    assert tool.main([str(tmp_path / "one"), str(tmp_path / "two"), "--json", str(tmp_path / "found.json")]) == 0
    said = capsys.readouterr().out
    assert "1 runs in both, on rust and on vector; 1 ran as long in both, 1 of them with another count" in said and "'max_degree': [7, 8]" in said and "2.00 times as fast" in said
