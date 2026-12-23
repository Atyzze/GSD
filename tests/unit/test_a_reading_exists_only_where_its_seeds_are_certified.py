from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.observability import law_score as L
from graph_scale_dynamics.observability import rung_starts, schemes as S
from graph_scale_dynamics.observability import two_chains as T
from graph_scale_dynamics.scaleflow import certified
from graph_scale_dynamics.scaleflow import equilibration as EQ

SIZES = (4096, 16384, 65536)
REST = {"numerics_ok": True, "regime": "zero_temperature",
        "structural_trend": {"chains": {"empty": {"connected_fraction": {"drifting": False}}}},
        "at_rest": {"limit_late_descent_share": 0.01, "chains": {"empty": {"at_rest": True, "late_descent_share": 0.0},
                                                                  "given": {"at_rest": True, "late_descent_share": 0.0}}}}


def _seed(n: int, seed: int, terminal: dict, d: float = 2.0) -> dict:
    return {"n": n, "seed": seed, "metrics": {
        "health": {"equilibration": {"sweeps_multiplier": 1}, "rung_terminal": terminal},
        "census": {"empty": {"edges": 2 * n, "largest_component": {"size": n}},
                   "given": {"edges": 2 * n, "largest_component": {"size": n}}},
        "half_volume_radius": 0.5 * n ** (1.0 / d),
        "d_s": {"valid": True, "d_s": d}, "d_V": {"valid": True, "d_V_window": d},
        "d_B": {"valid": True, "d_B": d}, "d_w": {"valid": True, "d_w": 2.0}}}


BUDGET_AFTER_A_PASS = {"reason": "budget", "classification": "AT_REST", "passes_in_a_row": 1, "failures": []}


@pytest.mark.parametrize(("terminal", "refused"), [
    ({"reason": "completed", "passes_in_a_row": 2}, None),
    ({"reason": "completed", "passes_in_a_row": 1}, None),
    ({"reason": "frozen", "classification": "FROZEN_OR_ABSORBING"}, None),
    (BUDGET_AFTER_A_PASS, certified.BUDGET),
    ({"reason": "budget", "failures": [{"code": "NOT_AT_REST", "detail": "the given chain still improving"}]},
     certified.NOT_AT_REST),
    ({"reason": "ceiling", "failures": [{"code": "EFFECTIVE_SAMPLES_BELOW_TARGET"}]}, certified.AT_CEILING),
    ({"reason": "ceiling", "failures": [{"code": "STRUCTURAL_TREND"}]}, certified.NOT_AT_REST),
    ({"reason": "mean_degree_cap", "classification": "REFUSED_MEAN_DEGREE_ABOVE_WINDOW"}, certified.DEGREE_CAP),
    ({}, certified.NOT_RECORDED),
])
def test_one_definition_of_certified_for_every_way_a_run_stops(terminal, refused):
    said = certified.seed({"health": {"rung_terminal": terminal}} if terminal else {})
    assert said["certified"] is (refused is None) and said.get("refused") == refused
    if refused:
        assert certified.WORDS[refused]


def test_t3_a_budget_stop_after_one_passing_check_is_not_certified_scored_or_kept_and_reads_no_space():
    assert EQ.terminal_at_ceiling(REST, [], "budget") == EQ.AT_REST_UNCONFIRMED, "no budget stop carries AT_REST"
    assert EQ.terminal_at_ceiling(REST, [], "frozen") == EQ.AT_REST
    good = [_seed(n, s, {"reason": "completed", "passes_in_a_row": 2}) for n in SIZES for s in (1, 2, 3)]
    stopped = [_seed(n, s, BUDGET_AFTER_A_PASS if s == 3 else {"reason": "completed", "passes_in_a_row": 2})
               for n in SIZES for s in (1, 2, 3)]
    assert L.score(T.chains_per_rung(good), references={})["score"] > 0
    assert L.score(T.chains_per_rung(stopped), references={})["score"] == 0, "the score does not count it"
    chains = T.chains_per_rung(stopped)
    rung = chains["rungs"][0]
    assert rung["empty"]["refused_rung"]["refused"] == certified.BUDGET and rung["empty"]["d_s"]["mean"] is None
    found = C.of_chains(chains, 4096)
    assert {cell["state"] for cell in found["starts"].values()} == {C.IS_MOVING}, "a spent budget is still moving (1135)"
    assert {cell["did"] for cell in found["starts"].values()} == {C.UNREAD}
    assert C.class_of(found) == [C.NO_START_READS], "a start still moving reads no space, and keeps no law from a class (1135)"
    from graph_scale_dynamics.reporting.study_tables import rung_row
    from graph_scale_dynamics.services.analyzer.main import certified_summary
    summary = certified_summary([row["metrics"] for row in stopped if row["n"] == 4096])
    assert set(summary) == {"refused_rung", "seeds"} and summary["refused_rung"]["seeds"] == "2 of 3"
    row = rung_row("1", "a" * 64, 4096, "v", dict(summary, **rung_starts.block(rung)))
    assert row["d_s"] is None and row["refused"]["refused"] == certified.BUDGET, "the dex keeps the refusal, no value"
    assert "per_start" not in row
    assert json.loads(json.dumps(row)) == row


def test_t4_a_law_with_one_refused_start_at_a_class_size_is_unread():
    cell = {"state": C.IS_KEPT, "did": C.UNTOUCHED}
    starts = {"empty": {"state": C.IS_ANOTHER}, "given": {"state": C.IS_ANOTHER}, "cubic": dict(cell),
              "bcc": dict(cell)}
    found = {"n": 4096, "starts": starts, "above": {"n": 16384, "states": {name: c["state"] for name, c in starts.items()}}}
    assert S.class_of("916", found)[0] == C.GROWS
    at_4k = dict(found, starts=dict(starts, bcc={"state": C.IS_REFUSED, "refused": certified.BUDGET}))
    at_16k = dict(found, above={"n": 16384, "states": dict(found["above"]["states"], cubic=C.IS_REFUSED)})
    for law in (at_4k, at_16k):
        key = S.class_of("916", law)
        assert key[0] == C.UNREAD_CLASS and S.class_name(key) == C.ROLE_WORDS[C.UNREAD_CLASS]
        assert C.class_of(law) == [C.UNREAD_CLASS]


def test_a_seed_of_an_hour_or_more_certified_and_probed_writes_the_dex_at_once():
    from graph_scale_dynamics.operations import dex

    class Rows:
        def __init__(self, rows):
            self.rows = rows

        def fetchall(self):
            return self.rows

    def row(law, seconds, terminal):
        chains = json.dumps([{"start": "empty", "seconds": seconds / 2}, {"start": "random", "seconds": seconds / 2}])
        return {"law": law, "n": 262144, "seed": 3, "chains": chains,
                "metrics": json.dumps({"health": {"rung_terminal": terminal}})}

    class Repo:
        def __init__(self, rows):
            self.conn = self
            self.rows = rows

        def execute(self, sql, given=()):
            assert "JOIN seed_chains" in sql and given == ("2026-12-06T18:00:00Z",)
            return Rows(self.rows)

    long_done = row("6f364db7" + "0" * 56, 5400.0, {"reason": "completed"})
    long_cut = row("a" * 64, 9000.0, BUDGET_AFTER_A_PASS)
    short = row("b" * 64, 600.0, {"reason": "completed"})
    found = dex.long_seeds_read(Repo([long_done, long_cut, short]), "2026-12-06T18:00:00Z")
    assert found == [{"law": "6f364db7" + "0" * 56, "n": 262144, "seed": 3, "seconds": 5400.0}], (
        "only a seed whose run took an hour or more and was certified at rest")
    assert dex.long_seeds_read(Repo([long_done]), None) == []
