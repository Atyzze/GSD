from __future__ import annotations

from graph_scale_dynamics.decisions import evidence
from graph_scale_dynamics.decisions import gates as G
from graph_scale_dynamics.decisions.engine import LONGER_CHAIN, RUN_NEXT, Policy, decide, held_at_a_refused_rung
from graph_scale_dynamics.decisions.rungs import rungs_from_phenotype
from graph_scale_dynamics.scaleflow import certified

BASE = [64, 256, 1024, 4096]
DEEP = 16384
SPEC = {"ladder": BASE + [DEEP], "base_block": {"contract": "rung-phenotype-3", "sizes": BASE},
        "limits": {"mean_degree_window": {"min": 0.0, "max": 16}, "connectivity_floor": 0.5}}
POLICY = Policy()
LAW = G.unsalted_law("e201d210cc3c", POLICY.audit_fraction)
TREND = {"code": "STRUCTURAL_TREND", "detail": "the chain from empty still drifts at the ceiling"}


def _read(n: int) -> dict:
    return {"n": n, "seeds": 3, "d_s": {"mean": 1.0, "se": 0.01, "n_seeds": 3},
            "d_V": {"mean": 1.0, "se": 0.0, "n_seeds": 3}, "d_B": {"mean": 0.98, "se": 0.005, "n_seeds": 3},
            "d_w": {"mean": 2.02, "se": 0.04, "n_seeds": 3}, "mean_degree": {"mean": 2.0, "se": 0.0, "n_seeds": 3},
            "connected_fraction": {"mean": 0.74, "se": 0.1, "n_seeds": 3},
            "clustering": {"mean": 0.0002, "se": 0.0002, "n_seeds": 3},
            "probe_refusals": {"d_s": {}, "d_V": {}, "d_B": {}, "d_w": {}}}


def _seed(n: int) -> dict:
    return {"health": {"n": n, "rung_terminal": {"reason": "completed", "classification": "EQUILIBRATED_ACTIVE",
                                                 "failures": [], "final_multiplier": 16}}}


def _refused_at_the_deep_rung() -> dict:
    block = certified.refused_block([{"refused": certified.NOT_AT_REST, "why": [TREND]}], 2, 3)
    assert block["seeds"] == "2 of 3" and block["refused"] == certified.NOT_AT_REST
    return {"refused_rung": block, "seeds": 3}


def _rungs() -> list:
    summaries = {n: _read(n) for n in BASE} | {DEEP: _refused_at_the_deep_rung()}
    history = [_seed(n) for n in BASE + [DEEP] for _ in range(3)]
    states = {n: evidence._b143_rung_sampling_state(SPEC, n, summaries[n], history) for n in summaries}
    return rungs_from_phenotype(evidence._build_four_rung_phenotype(SPEC, summaries, states))


def test_a_refused_rung_above_the_base_reaches_the_engine_refused():
    rungs = _rungs()
    assert [int(r.n) for r in rungs] == BASE + [DEEP], (
        "188, 10:15:27Z: the engine saw 64 to 4,096 and not the 16,384 its seeds had ended at")
    top = rungs[-1]
    assert top.refused and top.refused["refused"] == certified.NOT_AT_REST and top.refused["seeds"] == "2 of 3"


def test_the_engine_runs_the_refused_size_longer_and_never_buys_it_again():
    decision = decide(LAW, _rungs(), POLICY)
    assert (decision.action, decision.rule, decision.at_n, decision.next_n) == (RUN_NEXT, LONGER_CHAIN, DEEP, DEEP), (
        "188 decided \"run 16,384\" again at 10:15:27Z, a size whose seeds had all ended: it made no work and left "
        "the law with nothing in flight and the zone in focus waiting on it")
    assert held_at_a_refused_rung(decision) and "no size above it is bought until it reads" in decision.reason
