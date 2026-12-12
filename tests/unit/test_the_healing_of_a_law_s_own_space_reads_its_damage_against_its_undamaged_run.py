from __future__ import annotations

import json
from pathlib import Path

import pytest

from graph_scale_dynamics.research import own_space_healing as H

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def _torus(side: int) -> list[tuple[int, int]]:
    return sorted({tuple(sorted(e)) for e in
                   [(r * side + c, r * side + (c + 1) % side) for r in range(side) for c in range(side)]
                   + [(r * side + c, ((r + 1) % side) * side + c) for r in range(side) for c in range(side)]})


def test_a_local_damage_takes_out_the_edges_inside_a_ball_of_whole_shells():
    edges = _torus(32)
    hole = H.damaged(edges, 1024, H.LOCAL, 16, 7, "square")
    assert hole["ball"] >= 1024 // 16 and hole["radius"] >= 1 and not hole["added"]
    assert len(hole["edges"]) + len(hole["removed"]) == len(edges)
    again = H.damaged(edges, 1024, H.LOCAL, 16, 7, "square")
    assert again == hole, "the seed draws the centre"
    assert {H.damaged(edges, 1024, H.LOCAL, 16, seed, "square")["centre"] for seed in range(8, 13)} - {hole["centre"]}
    small = H.damaged(edges, 1024, H.LOCAL, 256, 7, "square")
    assert small["ball"] < hole["ball"] and len(small["removed"]) < len(hole["removed"])
    scattered = H.damaged(edges, 1024, H.SCATTERED, 16, 7, "square")
    assert len(scattered["removed"]) == len(scattered["added"]) == round(len(edges) / 16)
    assert len(scattered["edges"]) == len(edges)
    assert H.damaged(edges, 1024, H.NONE, 1, 7)["edges"] == edges
    assert H.holed([], 8, 4, 1)["edges"] == []
    with pytest.raises(ValueError):
        H.damaged(edges, 1024, "burnt", 16, 7)


def _cell(**values) -> dict:
    return {key: values.get(key, 1.0) for key in H.READOUTS}


def _record(seed, whole, hurt_start, hurt_end, *, unchanged=False, giant=1.0):
    return {"seed": seed, "whole": {H.AT_START: _cell(mean_degree=whole), "250": _cell(mean_degree=whole + seed * 0.01),
                                    "2500": _cell(mean_degree=whole + seed * 0.01)},
            "damages": {"d": {"removed": 1, H.AT_START: _cell(mean_degree=hurt_start),
                              "250": _cell(mean_degree=hurt_end + seed * 0.01, giant=giant),
                              "2500": _cell(mean_degree=hurt_end + seed * 0.01, giant=giant),
                              "unchanged": {"250": unchanged, "2500": unchanged}}}}


@pytest.mark.parametrize("hurt_end, unchanged, giant, word", [
    (4.0, False, 1.0, H.RESTORES), (4.5, False, 1.0, H.EASES), (6.0, False, 1.0, H.SPREADS),
    (5.0, True, 1.0, H.FROZEN), (4.5, False, 0.4, H.COLLAPSES)])
def test_the_words_read_the_damaged_run_against_the_undamaged_one_in_seed_spreads(hurt_end, unchanged, giant, word):
    records = [_record(seed, 4.0, 5.0, hurt_end, unchanged=unchanged, giant=giant) for seed in (1, 2, 3)]
    found = H.word_of(records, "d", 250)
    assert found["word"] == word, found
    assert found["seen"] is True and found["put"] > H.BAND
    assert set(found["unread"]) == set(), "every readout read on every seed"


def test_a_readout_any_seed_could_not_read_is_left_out_and_said():
    records = [_record(seed, 4.0, 5.0, 4.0) for seed in (1, 2, 3)]
    records[0]["whole"]["250"]["d_s"] = None
    found = H.word_of(records, "d", 250)
    assert "d_s" in found["unread"] and "d_s" not in found["distances"]
    assert H.word_of(records[:1], "d", 250)["word"] is None


def test_the_pooled_spread_counts_both_runs_seeds():
    assert H.pooled([1.0, 2.0, 3.0], [1.0, 2.0, 3.0]) == pytest.approx(1.0)
    assert H.pooled([1.0], [2.0]) is None


def test_the_same_seed_runs_a_graph_and_its_copy_on_the_same_streams():
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    edges = _torus(8)
    one = H.continued(H.gas(), 64, 3, edges, simulate=simulate_of("python"), label="a")
    two = H.continued(H.gas(), 64, 3, list(reversed(edges)), simulate=simulate_of("python"), label="b")
    assert one[H.SWEEPS]["edges"] == two[H.SWEEPS]["edges"] and one[H.LONG]["edges"] == two[H.LONG]["edges"]
    assert int(one[H.LONG]["moves"]) == H.LONG * 64, "the long arm runs on from the short one"


def test_a_run_of_one_start_reads_the_undamaged_and_every_damage_at_each_length():
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    calls = []

    def read(n, edges, seed, name):
        calls.append(len(edges))
        return _cell(mean_degree=2 * len(edges) / n)
    record = H.run_start(H.gas(), 64, 3, "square", _torus(8), simulate=simulate_of("python"), engine="python",
                         damages=[(H.NONE, 1), (H.SCATTERED, 16)], read=read)
    assert set(record["damages"]) == {"none_1", "scattered_16"} and len(calls) == 3 * 3
    assert record["damages"]["none_1"]["250"] == record["whole"]["250"], "nothing taken out: the same run"
    assert record["damages"]["scattered_16"]["removed"] == 8


def test_the_price_counts_every_continuation_and_reading():
    rows = [{"law": "a", "starts": 2, "seconds_per_move": {4096: 1e-6}}]
    found = H.price(rows, sizes=(4096,), seeds=3, read_seconds={4096: 2.0})
    continuations = (1 + len(H.DAMAGES)) * 2 * 3
    reads = (1 + len(H.DAMAGES)) * 3 * 2 * 3
    expected = (continuations * H.LONG * 4096 * 1e-6 + reads * 2.0) / 3600
    assert found["sizes"][4096]["core_hours"] == pytest.approx(round(expected, 2))
    assert found["sizes"][4096]["laws"] == 1 and found["sizes"][4096]["starts"] == 2


def test_each_criterion_is_kept_as_it_was_committed_before_its_seeds_ran():
    first = json.loads((READINGS / H.FIRST_CRITERION).read_text())
    assert first["contract"] == "gsd-own-space-healing-criterion-1"
    assert first["committed_utc"] == "2026-12-11T14:36:00Z" and first["band"] == H.BAND
    assert [(c["name"], c["sizes"], c["seeds"]) for c in first["cases"]] == [
        ("K1", [1024, 4096], [101, 102, 103, 104, 105, 106]), ("K2", [1024, 4096], [201, 202, 203])]
    judged = json.loads((READINGS / "own_space_healing_1_judged.json").read_text())
    assert judged["holds"] is False and [c["holds"] for c in judged["cases"]["K2"]["checks"]] == [False, True], (
        "criterion 1 failed one check as written; it is kept, not changed")
    second = json.loads((READINGS / H.SECOND_CRITERION).read_text())
    assert second["contract"] == "gsd-own-space-healing-criterion-2" and second["committed_utc"] > first["committed_utc"]
    assert [(c["name"], c["seeds"]) for c in second["cases"]] == [("K1", [111, 112, 113, 114, 115, 116]),
                                                                   ("K2", [211, 212, 213])]
    assert [c["checks"] for c in second["cases"]] == [c["checks"] for c in first["cases"]], "the same checks"
    assert set(second["words"]) == set(H.WORDS)


def test_an_undamaged_copy_of_a_state_the_law_keeps_exactly_restores_and_is_not_frozen():
    records = [_record(seed, 4.0, 4.0, 4.0, unchanged=True) for seed in (1, 2, 3)]
    for record in records:
        record["damages"]["d"]["removed"] = 0
        record["damages"]["d"]["250"] = record["whole"]["250"]
    found = H.word_of(records, "d", 250)
    assert found["word"] == H.RESTORES and found["end"] == 0


def test_the_judge_reads_each_check_on_the_runs():
    criterion = {"contract": "c", "cases": [{"name": "K", "sizes": [64], "damages": [["none", 1], ["scattered", 16]],
                                             "checks": [{"kind": "exact", "damages": ["none_1"], "length": 250,
                                                         "says": "same"},
                                                        {"kind": "not_restores", "damages": ["scattered_16"],
                                                         "length": 250, "says": "not"}]}]}

    def run(seed, end):
        record = _record(seed, 4.0, 5.0, end)
        record["damages"] = {"none_1": dict(record["damages"]["d"], **{H.AT_START: record["whole"][H.AT_START],
                                                                       "250": record["whole"]["250"]}),
                             "scattered_16": record["damages"]["d"]}
        return dict(record, case="K", n=64)
    found = H.judged({"runs": [run(1, 6.0), run(2, 6.0), run(3, 6.0)]}, criterion)
    assert found["holds"] and [c["holds"] for c in found["cases"]["K"]["checks"]] == [True, True]
    found = H.judged({"runs": [run(1, 4.0), run(2, 4.0), run(3, 4.0)]}, criterion)
    assert not found["holds"]
