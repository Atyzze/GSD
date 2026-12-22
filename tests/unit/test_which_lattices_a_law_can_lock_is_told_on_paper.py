from __future__ import annotations

import json
from pathlib import Path

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.operations import hand_fed
from graph_scale_dynamics.research import lattice_locks as L
from graph_scale_dynamics.scaleflow import engine_door
from graph_scale_dynamics.services.proposer import blind

ROOT = Path(__file__).resolve().parents[2]
FILE = ROOT / "graph_scale_dynamics" / "resources" / "hand_fed" / "lattice_lock_laws.json"
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text(encoding="utf-8"))
SQUARES = [("degree_anchor", 6), ("square_count", None)]
CROWDED = [*SQUARES, ("square_edge_overlap", None)]


def _laws() -> list[dict]:
    return json.loads(FILE.read_text(encoding="utf-8"))["laws"]


def _spec(terms, couplings) -> dict:
    return dsl.normalize({"dsl_version": 1, "init": "empty",
                          "terms": [L._term(op, k, 10.0 * c) for (op, k), c in zip(terms, couplings, strict=True)],
                          "dynamics": {"kind": "equilibrium", "beta": 2.0, "zero_temperature": True, "locality": 0.3, "sweeps": 30,
                                       "move_mix": {"add": 0.35, "delete": 0.35, "swap": 0.3}}})


def test_the_cubic_lattice_needs_its_squares_kept_from_crowding():
    assert L.couplings_that_lock(["cubic"], SQUARES) is None, "one swap keeps the number of squares, so it costs nothing and is taken"
    found = L.couplings_that_lock(["cubic"], CROWDED)
    assert found is not None and found[0] > 0 > found[1] and found[2] > 0
    assert "cubic" in L.locked(_spec(CROWDED, found))


def test_a_law_of_degrees_alone_locks_no_lattice():
    for name in L.lattices():
        assert L.couplings_that_lock([name], [("degree_anchor", 6), ("degree_square_sum", None), ("edge_count", None)]) is None


def test_one_law_of_four_terms_locks_all_six_lattices():
    terms = [("edge_count", None), ("square_count", None), ("square_edge_overlap", None), ("degree_neighbor_gradient", None)]
    assert L.locked(_spec(terms, L.couplings_that_lock(L.lattices(), terms))) == L.lattices()


def test_a_term_with_no_count_is_refused_and_not_guessed():
    with pytest.raises(ValueError, match="no count|does not count"):
        L.couplings_that_lock(["square"], [("ollivier_curvature", None)])


def test_each_hand_fed_law_locks_what_its_row_says_and_the_draw_would_take_it():
    laws = _laws()
    assert len({tuple(law["locks"]) for law in laws}) == len(laws) == 13
    for law in laws:
        assert L.locked(law["spec"]) == L.locked(law["spec"], 65536) == tuple(law["locks"]), law["label"]
        assert blind.validity_problem(law["spec"], complexity_budget=SURVEY["complexity_budget"], sampler=blind.SAMPLER_631) is None
    assert len(json.loads(hand_fed.document(FILE.read_bytes()))["laws"]) == 13


@pytest.mark.parametrize("name,moved", [("cubic", False), ("square", True)])
def test_the_engine_leaves_the_locked_lattice_and_moves_another(name, moved):
    from graph_scale_dynamics.measurements import starts
    spec = next(law["spec"] for law in _laws() if law["label"] == "cubic")
    edges = [[int(u), int(v)] for u, v in starts.named(name).edges(1024)]
    out = engine_door.run_simulation(dict(spec, dynamics=dict(spec["dynamics"], sweeps=10)), 1024, 7,
                                     given_start={"family": starts.named(name).family, "edges": edges}, more_given=[])
    given = next(chain for chain in out["sampling_checkpoint"]["chains"] if chain["start"] == "given")
    began, ended = ({(min(u, v), max(u, v)) for u, v in listed} for listed in (edges, given["edge_list"]))
    assert (began != ended) is moved
