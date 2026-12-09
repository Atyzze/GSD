from __future__ import annotations

from graph_scale_dynamics.decisions import every_chain as EC
from graph_scale_dynamics.observability import rung_starts
from graph_scale_dynamics.observability import two_chains as T
from graph_scale_dynamics.scaleflow import certified
from graph_scale_dynamics.scaleflow import equilibration as eq
from graph_scale_dynamics.services.analyzer.main import certified_summary

BLIND = {"study_design": {"kind": "blind", "group": "A"},
         "sampling_contract": {"given_starts": [{"name": "random"}, {"name": "square"}, {"name": "fcc"}]}}
CLASSING = dict(BLIND, study_design={"kind": "class", "group": "N"})
STATE = {"terminal": True, "classification": "EQUILIBRATED_ACTIVE", "history": [], "failures": []}
FCC_DRIFT = {"code": "STATIONARITY_DRIFT", "detail": "persistent late energy drift in the fcc chain",
             "chains": ["fcc"]}
TWINS_APART = {"code": "STARTS_DISAGREED", "detail": "apart", "chains": ["empty", "given"]}


def _census(n: int) -> dict:
    return {"n": n, "edges": 2 * n, "largest_component": {"size": n}}


def _probe(d: float) -> dict:
    return {"valid": True, "value": d, "se": 0.05}


def _seed(n: int, failures=(), *, reason: str = "ceiling") -> dict:
    failures = [dict(f) for f in failures]
    rows = [{"multiplier": m, "passed": not failures, "failures": list(failures), "certificate": {"chains": {}}}
            for m in (16, 32, 64)]
    terminal = ({"reason": "completed", "passes_in_a_row": 2, "classification": "EQUILIBRATED_ACTIVE"}
                if not failures else {"reason": reason, "passes_in_a_row": 0, "failures": failures,
                                      "classification": "RELAXING_AT_CEILING"})
    return {"health": {"n": n, "rung_terminal": terminal, "sampling_checkpoints": rows,
                       "equilibration": {"sweeps_multiplier": 64}},
            "census": {"empty": _census(n), "given": _census(n), "square": _census(n), "fcc": _census(n)},
            "chain_probes": {name: {"d_s": _probe(2.0)} for name in ("given", "square", "fcc")},
            "half_volume_radius": 0.5 * n ** 0.5,
            "d_s": {"valid": True, "d_s": 2.0}, "d_V": {"valid": True, "d_V_window": 2.0},
            "d_B": {"valid": True, "d_B": 2.0}, "d_w": {"valid": True, "d_w": 2.0}}


def test_a_seed_held_back_by_one_start_reads_every_other_start_certified_on_its_own():
    seed = _seed(256, [FCC_DRIFT])
    assert certified.seed(seed)["refused"] == certified.AT_CEILING
    alone = certified.read_alone(seed, "empty")
    assert certified.seed(alone)["certified"], "the chain from empty passed its own checks"
    assert alone["health"]["rung_terminal"]["read_alone"] == "empty"
    assert alone["health"]["rung_terminal"]["classification"] == eq.EQUILIBRATED_ACTIVE
    assert all(row["failures"] == [] for row in alone["health"]["sampling_checkpoints"])
    fcc = certified.read_alone(seed, "fcc")
    assert not certified.seed(fcc)["certified"] and fcc["health"]["rung_terminal"]["failures"] == [FCC_DRIFT]
    assert certified.read_alone(_seed(256), "fcc") == _seed(256), "a certified seed reads as itself"
    twins = certified.read_alone(_seed(256, [TWINS_APART]), "empty")
    assert not certified.seed(twins)["certified"], "the twin split still names both twins"


def test_a_start_cut_at_its_room_reads_refused_by_its_budget_on_its_own():
    seed = dict(_seed(256), ended_at_its_room=["square"])
    assert certified.seed(certified.read_alone(seed, "empty"))["certified"]
    square = certified.read_alone(seed, "square")
    assert certified.seed(square)["refused"] == certified.BUDGET


def test_in_the_blind_draw_a_rung_is_read_where_its_chain_from_empty_is_certified_on_its_own():
    seeds = [_seed(256, [FCC_DRIFT]), _seed(256), _seed(256, [FCC_DRIFT])]
    read = certified_summary(seeds, blind=True)
    assert "refused_rung" not in read and read["seeds"] == 3
    refused = certified_summary(seeds)
    assert refused["refused_rung"]["refused"] == certified.AT_CEILING, "classing reads it refused, as before"
    apart = certified_summary([_seed(256, [TWINS_APART])] * 3, blind=True)
    assert apart["refused_rung"]["refused"] == certified.AT_CEILING


def test_in_the_blind_draw_a_start_refused_at_n_stops_there_and_the_others_climb():
    rows = {64: [_seed(64)] * 3, 256: [_seed(256, [FCC_DRIFT]), _seed(256), _seed(256)], 1024: [_seed(1024)] * 3}
    states = {n: STATE for n in rows}
    cells = EC.chain_cells(BLIND, rows, states)
    assert sorted(cells["fcc"]) == [64], "refused at 256, no cell there or above"
    assert sorted(cells["square"]) == [64, 256, 1024] and sorted(cells["random"]) == [64, 256, 1024]
    assert cells["square"][256]["rung_terminal_classification"] == eq.EQUILIBRATED_ACTIVE, (
        "each start's cell is read by its own verdict, not by the start that held its seed back")


def test_in_classing_nothing_changes_a_start_reads_only_where_every_seed_is_certified():
    rows = {64: [_seed(64)] * 3, 256: [_seed(256, [FCC_DRIFT]), _seed(256), _seed(256)], 1024: [_seed(1024)] * 3}
    states = {n: STATE for n in rows}
    cells = EC.chain_cells(CLASSING, rows, states)
    assert sorted(cells["fcc"]) == [64, 1024] and sorted(cells["square"]) == [64, 1024]


def test_the_per_start_blocks_of_a_blind_rung_read_each_start_by_its_own_verdict():
    measurements = [{"n": 256, "seed": s, "metrics": _seed(256, [FCC_DRIFT] if s == 1 else [])} for s in (1, 2, 3)]
    blind = dict(rung_starts.of_measurements(measurements, BLIND["sampling_contract"]["given_starts"], True))
    classing = dict(rung_starts.of_measurements(measurements, BLIND["sampling_contract"]["given_starts"]))
    assert "refused" not in blind[256][1]["empty"] and blind[256][1]["more_given"]["fcc"]["refused"]
    assert classing[256][1]["empty"]["refused"]["refused"] == certified.AT_CEILING
    sides = T.chains_per_rung(measurements, BLIND["sampling_contract"]["given_starts"], alone=True)["rungs"][0]
    assert sides["more_given"]["square"]["d_s"]["seeds"] == 3
