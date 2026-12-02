from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

import pytest

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import planted_control as P
from tools import planted_control as T

ROOT = Path(__file__).resolve().parents[2]


def _degrees(edges) -> Counter:
    seen: Counter = Counter()
    for a, b in edges:
        seen[a] += 1
        seen[b] += 1
    return seen


def test_the_targets_are_a_square_torus_with_its_labels_permuted_and_a_random_simple_four_regular_graph():
    n, permuted = P.torus(8, 3)
    _n, plain = P.plain_torus(8)
    assert n == 64 and len(permuted) == len(plain) == 128 and permuted != plain, "the same lattice under other names"
    assert set(_degrees(permuted).values()) == {4} and len(_degrees(permuted)) == 64
    assert P.torus(8, 3)[1] == permuted and P.torus(8, 4)[1] != permuted, "one seed, one permutation"
    m, drawn = P.regular(64, 3)
    assert m == 64 and len(drawn) == 128 and set(_degrees(drawn).values()) == {4}
    assert all(a < b for a, b in drawn), "simple: no loop, no pair twice"
    assert P.target(P.TORUS, 64, 3) == permuted and P.target(P.REGULAR, 64, 3) == drawn
    with pytest.raises(ValueError, match="square number"):
        P.target(P.TORUS, 60, 1)


def test_the_planted_energy_is_one_unit_for_a_missing_target_edge_and_one_for_an_unwanted_edge():
    wanted = frozenset({(0, 1), (2, 3)})
    state = P.planted_state(wanted)(6)
    assert state.op_deltas(0, 1, True)["edge_count"] == -1.0, "a target edge added: one unit less"
    assert state.op_deltas(1, 0, True)["edge_count"] == -1.0, "whichever way the pair is named"
    assert state.op_deltas(0, 2, True)["edge_count"] == 1.0, "an unwanted edge added: one unit more"
    assert state.op_deltas(0, 1, False)["edge_count"] == 1.0 and state.op_deltas(0, 2, False)["edge_count"] == -1.0
    assert P.law()["dynamics"]["zero_temperature"] is True and P.law()["dynamics"]["locality"] == P.LOCALITY
    assert [term["op"] for term in P.law()["terms"]] == ["edge_count"]


def test_what_counting_gives_for_the_share_as_drawn_and_for_the_moves_of_a_recovery():
    assert round(P.expected_share_as_drawn(64), 3) == 0.163 and round(P.expected_share_as_drawn(256), 3) == 0.040
    assert round(P.expected_share_as_drawn(1024), 3) == 0.010
    assert round(P.expected_moves(64, 128)) == 64129 and 1.2e6 < P.expected_moves(256, 512) < 1.4e6
    assert 2.4e7 < P.expected_moves(1024, 2048) < 2.6e7


def test_a_small_torus_is_recovered_on_the_engine_s_own_moves_and_the_engine_is_left_as_it_was():
    real = E.GraphState
    found = P.run_one(P.TORUS, 16, 7)
    assert E.GraphState is real, "the planted state is taken off the engine when the run ends"
    assert found["recovered"] and found["ended"] == "recovered" and found["missing"] == 0 and found["target_edges"] == 32
    assert found["unwanted_most"] == 0, "at zero temperature an unwanted edge is never taken"
    assert found["as_drawn"]["moves"] == P.SWEEPS * 16 and 0 <= found["as_drawn"]["present"] <= 32
    assert found["stages"][0]["sweeps"] == P.SWEEPS and found["stages"][-1]["present"] == 32
    assert [s["moves"] for s in found["stages"]] == sorted({s["moves"] for s in found["stages"]}), "each step runs the chain on"
    assert 0 < found["units"] < found["budget"], "the work of the seed's chains together, as the budget counts it"
    assert {tuple(edge) for edge in found["edges"]} == set(P.target(P.TORUS, 16, 7))
    assert found["stages"][-2]["moves"] < found["whole_at_move"] <= found["moves"], (
        "the move the last target edge went in, inside the step the harness found the graph whole at")
    assert sum(found["built_by"].values()) == 32 and set(found["built_by"]) <= {"add.global", "add.local"}, (
        "from empty every move that lowers the energy puts one target edge in")
    assert found["units_from_empty"] < found["units"] and found["level_moves"] >= 0
    second = found["given"]
    assert second["init"].startswith("erdos_renyi") and second["most_edges"] >= 64 and second["moves"] == found["moves"], (
        "the seed's second chain starts from a random graph and is run beside the first")
    assert second["present"] <= 32 and (second["whole_at_move"] is None) == (second["present"] < 32 or second["unwanted"] > 0)
    assert found["units"] == found["units_from_empty"] + second["units"]
    capped = P.run_one(P.TORUS, 16, 7, sweeps_cap=30)
    assert not capped["recovered"] and capped["ended"] == "the cap of sweeps" and capped["missing"] > 0 and capped["edges"] is None
    spent = P.run_one(P.TORUS, 64, 7, budget=60_000_000)
    assert spent["ended"] == P.BUDGET_SPENT and not spent["recovered"] and spent["missing"] > 0, (
        "a budget spent before the target is whole ends the run, and the run says so")
    assert spent["units"] >= 60_000_000 and spent["stages"][-1]["moves"] > spent["stages"][0]["moves"]
    assert spent["unwanted_most"] == 0 and spent["edges"] is None
    assert spent["stopped_in"] in ("empty", "given"), "the chain the budget ran out in is named"
    before = spent["stages"][-2]["sweeps"]
    after = max(before + P.SWEEPS, math.ceil(before * P.GROWTH))
    assert before * 64 < spent["moves"] <= after * 64, (
        "a stopped run counts the moves the chain from empty made itself, inside the step it was stopped in")
    assert spent["units"] < 62_000_000 and found["stopped_in"] is None
    assert spent["whole_at_move"] is None and 0 < sum(spent["built_by"].values()) == 128 - spent["missing"]
    with pytest.raises(ValueError):
        P.run_one("a ring", 16, 7)
    assert E.GraphState is real


def _record(kind: str, n: int, seed: int, *, recovered: bool = True, share: float = 1.0, moves: float = 1.0, unwanted: int = 0) -> dict:
    edges = 2 * n
    expected = round(P.expected_moves(n, edges))
    return {"kind": kind, "n": n, "seed": seed, "target_edges": edges, "recovered": recovered, "ended": "recovered" if recovered else "x",
            "moves": int(expected * moves), "sweeps": 10, "units": 10, "budget": 100, "unwanted_most": unwanted,
            "missing": 0 if recovered else 5, "expected_moves": expected,
            "as_drawn": {"present": round(edges * P.expected_share_as_drawn(n) * share), "unwanted": 0, "moves": 30 * n}}


def test_the_first_failure_is_the_move_set_the_probes_or_neither():
    criterion = T.criterion()
    good = [_record(kind, n, seed) for kind in P.KINDS for n in (64, 256) for seed in (1, 2, 3)]
    probes = {"n": 1024, "seed": 1, "recovered": {"local_d_s": 1.98, "half_volume_radius": 16.0, "giant_fraction": 1.0},
              "plain": {"local_d_s": 1.97, "half_volume_radius": 16.0, "giant_fraction": 1.0}}
    found = P.judged(good, probes, criterion)
    assert found["holds"] == {name: True for name in criterion["predictions"]} and found["first_failure"] == P.NEITHER
    assert P.judged(good, None, criterion)["first_failure"] is None, "a prediction not read is not a pass"
    lost = good[:-1] + [_record(P.REGULAR, 256, 3, recovered=False)]
    assert P.judged(lost, probes, criterion)["holds"]["C4"] is False and P.judged(lost, probes, criterion)["first_failure"] == P.MOVE_SET
    slow = [dict(r, moves=r["moves"] * 4) for r in good]
    assert P.judged(slow, probes, criterion)["holds"]["C5"] is False
    thin = [dict(r, as_drawn=dict(r["as_drawn"], present=round(r["as_drawn"]["present"] / 3))) for r in good]
    assert P.judged(thin, probes, criterion)["holds"]["C1"] is False
    kept = good[:-1] + [_record(P.REGULAR, 256, 3, unwanted=2)]
    assert P.judged(kept, probes, criterion)["holds"]["C2"] is False
    apart = dict(probes, recovered=dict(probes["recovered"], local_d_s=1.5))
    assert P.judged(good, apart, criterion)["first_failure"] == P.PROBES
    text = T.render(found, criterion, "runs.json")
    assert "**The first failure is: neither.**" in text and "| C6 |" in text and "square torus | 64 |" in text
    assert "not recorded" in text and "Which moves built the target" not in text, "a file of the first harness is still read"
    full = [dict(r, whole_at_move=int(r["moves"] * 0.9), stopped_in="empty" if r["seed"] == 3 else None,
                 built_by={"add.global": r["target_edges"] - 2, "add.local": 2}, level_moves=5,
                 given={"present": r["target_edges"] - (1 if r["seed"] == 2 else 0), "unwanted": 0,
                        "whole_at_move": None if r["seed"] == 2 else 7}) for r in good]
    row = P.summary(full)[0]
    assert row["whole_at_over_expected"] == [0.9, 0.9, 0.9] and row["stopped"] == 1 and row["stopped_whole"] == 1
    assert row["built_by"] == {"add.global": 3 * 126, "add.local": 6} and row["level_moves"] == 15
    assert row["given_whole"] == 2 and row["given_seeds"] == 3 and row["given_missing_most"] == 1
    text = T.render(P.judged(full, probes, criterion), criterion, "runs.json")
    assert "| square torus | 64 | 3 | 3 | 1 (1) |" in text and "0.90, 0.90, 0.90" in text
    assert "| square torus | 64 | 384 | 378 | 6 | 0 | 15 | 2 of 3 | 1 | 0 |" in text
    assert "By count alone" not in text, "nothing is carried to larger sizes without the work a move cost"
    costed = [dict(r, units=1000 * 2 * r["moves"], given=dict(r["given"], moves=r["moves"])) for r in full]
    assert P.units_a_move(costed) == 1000.0
    far = {row["n"]: row for row in P.beyond(costed)}
    assert tuple(far) == P.BEYOND and far[1024]["moves"] == round(P.expected_moves(1024, 2048))
    assert far[1024]["chains_as_drawn"] == round(far[1024]["moves"] / (30 * 1024)) and far[1024]["budget"] == 400_000_000_000
    assert far[1024]["budgets"] == round(2 * far[1024]["moves"] * 1000 / 4e11, 2) and far[1048576]["budgets"] > far[1024]["budgets"]
    text = T.render(P.judged(costed, probes, criterion), criterion, "runs.json")
    assert "By count alone" in text and "the engine stopped 1 of the square torus's 3 runs" in text
    assert "1 of them with the graph already whole" in text


def test_the_judged_reading_in_the_tree_is_what_the_tool_writes_from_the_runs_in_the_tree():
    criterion = T.criterion()
    held = ROOT / "graph_scale_dynamics" / "resources" / "readings"
    records = json.loads((held / "planted_control_1_runs.json").read_text(encoding="utf-8"))["records"]
    assert {(r["kind"], int(r["n"]), int(r["seed"])) for r in records} == set(T.jobs(criterion)), (
        "the file holds the criterion's runs, every one and no other")
    judged = P.judged(records, T.probes_of(records, criterion), criterion)
    assert judged == json.loads((held / "planted_control_1_judged.json").read_text(encoding="utf-8"))
    page = (ROOT / "docs" / "readings" / "planted_control_1_judged.md").read_text(encoding="utf-8")
    assert page == T.render(judged, criterion, "planted_control_1_runs.json")
    assert judged["first_failure"] == P.NEITHER and all(judged["holds"].values())
    top = [row for row in judged["summary"] if row["n"] == 1024]
    assert sum(row["stopped"] for row in top) == 5 == sum(row["stopped_whole"] for row in top), (
        "at 1,024 five runs were stopped at the budget, each with its graph whole")
    again = P.run_one(P.TORUS, 64, criterion["seeds"][0])
    kept = next(r for r in records if r["kind"] == P.TORUS and int(r["n"]) == 64 and int(r["seed"]) == criterion["seeds"][0])
    assert {k: again[k] for k in ("moves", "whole_at_move", "units", "built_by", "as_drawn")} == \
        {k: kept[k] for k in ("moves", "whole_at_move", "units", "built_by", "as_drawn")}, "a run of the file, run again, is the same"


def test_the_criterion_names_its_seeds_its_runs_and_its_bands_before_any_of_them_is_run():
    criterion = json.loads((ROOT / "graph_scale_dynamics" / "resources" / "readings" / P.CRITERION).read_text(encoding="utf-8"))
    assert len(set(criterion["seeds"])) == 10 and tuple(criterion["predictions"]) == ("C1", "C2", "C3", "C4", "C5", "C6")
    assert criterion["runs"] == {P.TORUS: {"64": 10, "256": 10, "1024": 10}, P.REGULAR: {"64": 10, "256": 10, "1024": 3}}
    assert len(T.jobs(criterion)) == 53 and len(set(T.jobs(criterion))) == 53
    assert len(T.jobs(criterion, [64])) == 20 and T.jobs(criterion)[0][1] == 64, "the small sizes first"
    assert criterion["dynamics"]["locality"] == P.LOCALITY and criterion["dynamics"]["move_mix"] == P.MOVE_MIX
    assert criterion["dynamics"]["sweeps_as_drawn"] == P.SWEEPS and criterion["dynamics"]["longer_by"] == P.GROWTH
    assert set(criterion["bands"]) == {"as_drawn_within", "moves_within", "d_s_apart_at_most"}
    assert "on other seeds" in criterion["committed_before"], "what was tried while the harness was written is said"
    assert P.survey(1024)["budget"] == 400_000_000_000 and "400,000,000,000" in criterion["budget"]
