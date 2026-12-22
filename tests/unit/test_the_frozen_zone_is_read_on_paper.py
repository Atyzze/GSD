from __future__ import annotations

import json
from pathlib import Path

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.engine.engine import _NODE_FUNCTIONALS
from graph_scale_dynamics.measurements import random_starts
from graph_scale_dynamics.measurements.calibration import control_family_edges
from graph_scale_dynamics.operations import told_ahead
from graph_scale_dynamics.research import frozen_paper as FP
from graph_scale_dynamics.scaleflow import certified, engine_door
from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
from graph_scale_dynamics.scheduling import job_creation, proved_starts
from tests.support.doubles import NullLog

ROOT = Path(__file__).resolve().parents[2]

FAMILIES = {"square": "periodic_square_lattice", "triangular": "periodic_triangular_lattice", "cubic": "periodic_cubic_quotient",
            "bcc": "periodic_body_centred_cubic_lattice", "fcc": "periodic_face_centred_cubic_lattice", "tesseract": "periodic_tesseract_quotient"}


def _term(op, c0, **params):
    return {"op": op, "params": params, "coeff": {"c0": c0, "scale": "one"}}


def _law(terms, swap: float = 0.0, zero: bool = True, beta: float = 1.0) -> dict:
    rest = (1.0 - swap) / 2.0
    return dsl.normalize({"dsl_version": 1, "init": "empty", "terms": terms,
                          "dynamics": {"kind": "equilibrium", "beta": beta, "zero_temperature": zero, "sweeps": 6,
                                       "move_mix": {"add": rest, "delete": rest, "swap": swap}}})


DEGREE_FOUR = _law([_term("degree_anchor", 1.0, k=4)])
DEGREE_FOUR_SWAPPING = _law([_term("degree_anchor", 1.0, k=4)], swap=0.3)
MIXED = _law([_term("degree_anchor", 0.3, k=6), _term("triangle_count", -0.2), _term("square_count", 0.1)], swap=0.2)
SQUARES = _law([_term("degree_anchor", 1.0, k=4), _term("triangle_count", 0.5), _term("square_count", -0.1)])


def _accepted(spec: dict, n: int = 64, sweeps: int = 6) -> dict[str, int]:
    family = random_starts.family(5.0)
    out = engine_door.run_simulation(
        spec, n, 0, target_sweeps=sweeps, given_start={"family": family, "edges": control_family_edges(family, n, seed=0)},
        more_given=[{"name": name, "family": found, "edges": control_family_edges(found, n, seed=0)} for name, found in FAMILIES.items()])
    return {row["start"]: sum(row["acceptance"]["accepted"].values()) for row in out["chains"]}


def test_a_start_cannot_move_exactly_where_every_move_raises_the_energy():
    square, triangular = FP.reading(DEGREE_FOUR, "square", 64), FP.reading(DEGREE_FOUR, "triangular", 64)
    assert square["reason"] == FP.CANNOT and square["untouched"] is True and square["least"] == 2.0 and square["by"] == FP.DELETE
    assert square["why"] == "every single move raises the energy, the least by 2 (a delete)"
    assert triangular["reason"] == FP.TAKEN and triangular["untouched"] is False
    assert triangular["why"] == "a delete does not raise the energy (-6): it is taken"
    empty = FP.reading(_law([_term("edge_count", 1.0)]), FP.EMPTY, 64)
    assert empty["reason"] == FP.CANNOT and empty["moves"] == {FP.ADD: {"moves": 1, "least": 1.0, "not_rising": 0}}, "an empty graph has one move"


@pytest.mark.parametrize("law", [DEGREE_FOUR, DEGREE_FOUR_SWAPPING, MIXED, SQUARES], ids=["degree", "degree and swaps", "mixed", "squares"])
def test_the_engine_moves_no_start_the_paper_says_cannot_move_and_moves_those_it_says_can(law):
    accepted = _accepted(law)
    said = {name: FP.reading(law, name, 64)["reason"] for name in (FP.EMPTY, *FAMILIES)}
    assert (FP.CANNOT in said.values()) == (law in (DEGREE_FOUR, SQUARES))
    assert {name: accepted[name] > 0 for name in said} == {name: reason == FP.TAKEN for name, reason in said.items()}


def test_a_swap_that_leaves_the_energy_as_it_was_is_taken():
    found = FP.reading(DEGREE_FOUR_SWAPPING, "square", 64)
    assert found["reason"] == FP.TAKEN and found["by"] == FP.SWAP and found["moves"][FP.SWAP]["least"] == 0.0
    assert found["moves"][FP.DELETE]["not_rising"] == 0 and found["moves"][FP.ADD]["not_rising"] == 0
    assert FP.SWAP not in FP.reading(DEGREE_FOUR, "square", 64)["moves"], "a law that proposes no swap is not asked about one"


def test_what_the_paper_cannot_say_it_says_with_its_reason():
    assert FP.reading(_law([_term("degree_anchor", 1.0, k=4)], zero=False), "square", 64)["reason"] == FP.HEAT
    assert FP.reading(DEGREE_FOUR, FP.RANDOM, 64)["reason"] == FP.UNLIKE
    assert FP.reading(DEGREE_FOUR, "tesseract", 8192)["reason"] == FP.NO_SIZE, "between two sizes listed, and too large to work out here"
    counted = set(FP.COUNTS) | set(_NODE_FUNCTIONALS)
    missing = next((op for op in dsl.OPS if op not in counted), None) if hasattr(dsl, "OPS") else None
    if missing:
        assert FP.changes({"terms": [_term(missing, 1.0)], "dynamics": {}}, "square", 64) == FP.NO_COUNT
    assert all(FP.reading(DEGREE_FOUR, FP.RANDOM, 64)[key] is None for key in ("untouched", "least", "by"))
    assert set(FP.REASONS) == {FP.CANNOT, FP.TAKEN, FP.ON_THE_EDGE, FP.HEAT, FP.UNLIKE, FP.NO_COUNT, FP.NO_SIZE}


def test_a_change_that_is_zero_only_to_rounding_is_not_called():
    assert FP.side_of_zero(0.0, 3.0) == FP.side_of_zero(-1.0, 3.0) == -1 and FP.side_of_zero(0.1, 3.0) == 1
    assert FP.side_of_zero(1e-10, 3.0) == 0
    third = _law([_term("edge_count", -0.3), _term("wedge_count", 0.1), _term("degree_square_sum", 0.0125 + 1e-11)])
    assert FP.reading(third, "square", 64)["reason"] in (FP.ON_THE_EDGE, FP.TAKEN)


@pytest.mark.parametrize("name", sorted(FAMILIES))
def test_the_committed_list_is_what_the_engine_s_counts_give_from_any_node_and_over_every_swap(name):
    listed = FP.table()["starts"][name]["sizes"]["64"]
    state = FP.state_of(FP.edges_of(name, 64), 64)
    assert FP.worked_out(name, 64) == listed
    every = {tuple(row) for row in listed[FP.SWAP]}
    assert FP.swaps(state, near_steps=None) == every, "the swaps read near one node are every swap there is"
    for origin in (17, 42):
        there = FP.toggles(state, origin)
        assert {kind: sorted(map(list, rows)) for kind, rows in there.items()} == {kind: listed[kind] for kind in (FP.DELETE, FP.ADD)}
        assert FP.swaps(state, origin) == every
    assert sorted((u, v) for u in range(64) for v in state.adj[u] if u < v) == sorted((min(e), max(e)) for e in FP.edges_of(name, 64)), "put back as it was"


def test_every_start_with_alike_nodes_is_listed_to_the_size_its_moves_settle():
    held = FP.table()["starts"]
    assert set(held) == {FP.EMPTY, *FAMILIES}
    for name, entry in held.items():
        assert str(entry["settled_from"]) in entry["sizes"] and FP.moves_of(name, 1048576) == entry["sizes"][str(entry["settled_from"])]


def test_the_odds_of_a_move_at_a_finite_temperature_are_bounded_from_above():
    cold = _law([_term("degree_anchor", 1.0, k=4)], zero=False, beta=40.0)
    bound = FP.odds(cold, "square", 64, 6 * 64)
    assert bound < -20 and _accepted(cold)["square"] == 0
    warm = _law([_term("degree_anchor", 1.0, k=4)], zero=False, beta=0.5)
    assert FP.odds(warm, "square", 64, 6 * 64) == 0.0 and _accepted(warm)["square"] > 0
    assert FP.odds(DEGREE_FOUR, "square", 64, 10) is None and FP.odds(cold, FP.RANDOM, 64, 10) is None


def _run(law="a", start="square", n=64, accepted=0, moves=640, seconds=36.0, **more):
    return dict({"candidate_id": law, "start": start, "n": n, "seed": 1, "accepted_moves": accepted, "moves": moves, "seconds": seconds}, **more)


def test_the_runs_are_set_beside_the_paper_and_a_wrong_call_is_named():
    specs = {"a": DEGREE_FOUR, "cold": _law([_term("degree_anchor", 1.0, k=4)], zero=False, beta=40.0)}
    found = told_ahead.compared([_run(), _run(start="triangular", accepted=9), _run(start="given", accepted=5), _run(law="cold"),
                                   _run(law="unknown"), _run(moves=0)], specs.get, lambda *_which: [])
    assert found["by_reason"] == {FP.CANNOT: {"runs": 1, "moved": 0, "seconds": 36.0}, FP.TAKEN: {"runs": 1, "moved": 1, "seconds": 36.0},
                                  FP.UNLIKE: {"runs": 1, "moved": 1, "seconds": 36.0}, FP.HEAT: {"runs": 1, "moved": 0, "seconds": 36.0}}
    assert found["unlikely"] == {"runs": 1, "moved": 0, "seconds": 36.0} and found["wrongs"] == 0
    assert found["said"].startswith("of 4 runs the paper says 1 cannot move, and none of them did;")
    on = told_ahead.compared([_run(accepted=2, seed=7)], specs.get, lambda *_which: [], found)
    assert on["wrongs"] == 1 and on["by_reason"][FP.CANNOT] == {"runs": 2, "moved": 1, "seconds": 72.0}, "added to what was counted before"
    assert on["wrong"] == [{"law": "a", "start": "square", "n": 64, "seed": 7, "accepted": 2, "least": 2.0, "odds": None}]
    assert told_ahead.said_of(told_ahead.fresh()) == "no run set beside the paper yet"


def test_a_law_s_starts_are_said_before_they_run():
    said = told_ahead.of_law(DEGREE_FOUR)
    assert said["square"]["reason"] == FP.CANNOT and said["triangular"]["reason"] == FP.TAKEN and said["given"]["reason"] == FP.UNLIKE
    assert len(said) == 8 and told_ahead.of_law(None) == {}


def test_a_design_may_have_proved_starts_begin_at_the_shortest_length():
    armed = {"limits": {proved_starts.KEY: True}}
    assert proved_starts.first_length(armed, DEGREE_FOUR, "square", 1024, 16) == 1
    assert proved_starts.first_length(armed, DEGREE_FOUR, "triangular", 1024, 16) == 16
    assert proved_starts.first_length({}, DEGREE_FOUR, "square", 1024, 16) == 16, "a design that does not ask runs as before"
    assert proved_starts.problems({proved_starts.KEY: "yes"}) == ["limits.proved_starts_run_short is true or false"]
    assert proved_starts.problems({}) == proved_starts.problems({proved_starts.KEY: False}) == []


class _Repo:
    def __init__(self):
        self.jobs: list[dict] = []

    def insert_job(self, **fields):
        self.jobs.append(fields)
        return True


def _campaign(**limits) -> dict:
    spec = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text(encoding="utf-8"))
    starts = [{"name": "random", "family": random_starts.family(5.0)}, *({"name": name, "family": FAMILIES[name]} for name in ("square", "triangular"))]
    sampling = {key: value for key, value in spec["sampling_contract"].items() if not key.startswith("given_start")}
    return {"campaign_id": "c", "spec": dict(spec, limits=dict(spec["limits"], **limits), policy=dict(spec.get("policy") or {}, initial_sweeps_multiplier=16),
                                             sampling_contract=dict(sampling, given_starts=starts))}


@pytest.mark.parametrize("asks", [True, False])
def test_the_job_of_a_proved_start_asks_for_the_shortest_length_and_ends_at_twice_it(asks):
    repo, law = _Repo(), {"candidate_id": dsl.fingerprint(DEGREE_FOUR), "spec": DEGREE_FOUR}
    campaign = _campaign(**({proved_starts.KEY: True} if asks else {}))
    job_creation.enqueue_simulation_rung(repo, NullLog(), campaign, law, 64, [0], "test", stage_prefix="base")
    lengths = {job["start"]: job["spec"]["execution"]["sweeps_multiplier"] for job in repo.jobs}
    assert lengths["square"] == (1 if asks else 16) and lengths["triangular"] == 16 and len({job["stage"] for job in repo.jobs}) == 1
    execution = next(job for job in repo.jobs if job["start"] == "square")["spec"]["execution"]
    out = run_one_shot(DEGREE_FOUR, 64, 0, one_shot=execution["one_shot"], initial_multiplier=execution["sweeps_multiplier"], record_points=24)
    ended, history = out["rung_terminal"], out["sampling_checkpoints"]
    assert ended["final_multiplier"] == 2 * lengths["square"] and len(history) == 2 and certified.seed({"health": {"rung_terminal": ended}})["certified"]
