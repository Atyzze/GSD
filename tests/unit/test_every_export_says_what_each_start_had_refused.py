from __future__ import annotations

from graph_scale_dynamics.observability import rung_starts
from graph_scale_dynamics.observability import two_chains as T
from graph_scale_dynamics.operations import heal
from graph_scale_dynamics.operations import zone_choice as Z
from graph_scale_dynamics.reporting import study_tables as ST
from graph_scale_dynamics.scaleflow import certified

DRIFT = {"code": "STATIONARITY_DRIFT", "chains": ["fcc"]}
TREND = {"code": "STRUCTURAL_TREND", "chains": ["square"]}


def _compact(**terminal) -> dict:
    return {"rung_terminal": terminal}


def test_each_start_s_own_refusal_is_said_beside_its_seed_s():
    held = _compact(reason="ceiling", failures=[DRIFT, TREND])
    assert ST.start_refused(held, "fcc") == certified.AT_CEILING
    assert ST.start_refused(held, "square") == certified.NOT_AT_REST, "a trend is a start still moving"
    assert ST.start_refused(held, "cubic") is None, "the start passed its seed's last check"
    assert ST.start_refused(_compact(reason="completed", passes_in_a_row=2), "fcc") is None
    cut = _compact(reason="completed", passes_in_a_row=2, cut_alone=["square"])
    assert ST.start_refused(cut, "square") == certified.BUDGET and ST.start_refused(cut, "fcc") is None
    older = _compact(reason="ceiling", failures=[{"code": "EFFECTIVE_SAMPLES_BELOW_TARGET"}])
    assert ST.start_refused(older, "fcc") == ST.start_refused(older, "square") == certified.AT_CEILING, (
        "a record that names no chain refuses every start alike")
    assert ST.start_refused(_compact(reason="mean_degree_cap"), "cubic") == certified.DEGREE_CAP
    assert "refused_alone" in ST.CHAIN_FIELDS


def _seed(n: int, failures=()) -> dict:
    census = {"n": n, "edges": 2 * n, "largest_component": {"size": n}}
    terminal = ({"reason": "ceiling", "failures": list(failures), "passes_in_a_row": 0} if failures
                else {"reason": "completed", "passes_in_a_row": 2})
    checks = [{"multiplier": m, "passed": not failures, "failures": list(failures), "certificate": {"chains": {}}}
              for m in (32, 64)]
    return {"health": {"n": n, "rung_terminal": terminal, "sampling_checkpoints": checks},
            "census": {"empty": census, "given": census, "square": census, "fcc": census},
            "chain_probes": {name: {"d_s": {"valid": True, "value": 2.0, "se": 0.05}}
                             for name in ("given", "square", "fcc")},
            "d_s": {"valid": True, "d_s": 2.0}}


def test_the_rung_row_names_each_start_refused_at_its_size():
    starts = [{"name": "random"}, {"name": "square"}, {"name": "fcc"}]
    measurements = [{"n": 256, "seed": s, "metrics": _seed(256, [DRIFT] if s == 1 else [])} for s in (1, 2, 3)]
    rung = T.chains_per_rung(measurements, starts, alone=True)["rungs"][0]
    summary = dict({"seeds": 3}, **rung_starts.block(rung))
    row = ST.rung_row("1", "a" * 64, 256, "v", summary)
    assert set(row["refused_starts"]) == {"fcc"}
    assert row["refused_starts"]["fcc"]["refused"] == certified.AT_CEILING
    assert row["refused_starts"]["fcc"]["seeds"] == "2 of 3"
    whole = [{"n": 256, "seed": s, "metrics": _seed(256)} for s in (1, 2, 3)]
    read = ST.rung_row("1", "a" * 64, 256, "v", dict({"seeds": 3}, **rung_starts.block(
        T.chains_per_rung(whole, starts)["rungs"][0])))
    assert "refused_starts" not in read


def test_a_law_s_heal_verdict_is_read_from_its_seeds_in_one_vocabulary():
    def seeds(**counts):
        return {name: counts.get(name, 0) for name in heal.VERDICTS}
    assert heal.law_verdict(seeds(verified=3, healed=2)) == Z.CONFIRMED
    assert heal.law_verdict(seeds(verified=3, differs=1)) == Z.DENIED, "one seed apart in a counter denies"
    assert heal.law_verdict(seeds(verified=2, refused=1)) == Z.UNMATCHED
    assert heal.law_verdict(seeds(unread=4)) == Z.UNMATCHED
    assert heal.law_verdict({}) == Z.UNMATCHED
