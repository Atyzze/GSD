from __future__ import annotations

import json
import random

import pytest

from graph_scale_dynamics.services.worker import engine_registry as R

pytestmark = [pytest.mark.scientific]
OPS = ("edge_count", "degree_square_sum", "wedge_count", "triangle_count", "triangle_edge_overlap", "square_count",
       "square_edge_overlap", "induced_square_count", "degree_neighbor_gradient", "degree_anchor", "degree_anchor_abs",
       "degree_cube_sum", "degree_fourth_sum", "ollivier_curvature")
MODES = ("global", "locality", "ring", "walk")


def _doors():
    if not R.cpu_runs("vector"):
        pytest.skip(f"this CPU lacks {R.ENGINES['vector'].needs}")
    return R.door_of("c", "c_abi"), R.door_of("vector", "c_abi")


def _terms(draw):
    terms = [{"op": op, "coeff": draw.choice([-0.02, 0.01, 0.05]), "k": 0, "scale": "one", "params_k": None}
             for op in draw.sample(OPS, draw.randint(1, 4)) if "anchor" not in op]
    k = draw.randint(3, 20)
    return terms + [{"op": draw.choice(["degree_anchor", "degree_anchor_abs"]), "coeff": 0.5, "k": k, "scale": "one",
                     "params_k": k}]


def _edges(draw, n, count):
    found = set()
    while len(found) < count:
        u, v = draw.randrange(n), draw.randrange(n)
        if u != v:
            found.add((min(u, v), max(u, v)))
    edges = sorted(found)
    draw.shuffle(edges)
    return edges


def _request(draw, n, count, mode, moves):
    words = random.Random(draw.random()).getstate()[1]
    swap = draw.choice([0.0, 0.15, 0.8])
    request = {"n": n, "terms": _terms(draw), "beta": draw.choice([0.5, 2.0, 50.0]), "p_add": (1 - swap) / 2,
               "p_del": (1 - swap) / 2, "p_swap": swap, "proposal_locality": 0.4 if mode == "ring" else 0.0,
               "total_moves": moves, "start_move": 0, "points": 7, "late_from_move": moves // 2,
               "mt_words": list(words[:624]), "mt_index": draw.choice([0, 300, 622, 623, 624]),
               "edge_list": _edges(draw, n, count), "energy": 0.0, "accounting": None, "trajectory_len": 0}
    if mode == "locality":
        request["locality"] = draw.choice([0.3, 0.9])
    if mode == "walk":
        request["local_walk"] = True
    if draw.random() < 0.4:
        request["zero_temperature"] = True
    return request


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("n, degree, moves", [(16, 8, 800), (64, 6, 2000), (1000, 20, 1500), (16384, 8, 4000)])
def test_random_laws_answer_alike_to_the_bit(mode, n, degree, moves):
    reference, vector = _doors()
    draw = random.Random(f"{mode}-{n}")
    for _ in range(3):
        request = _request(draw, n, n * degree // 2, mode, moves)
        expected, found = reference("run_chain", request), vector("run_chain", request)
        assert json.dumps(found, sort_keys=True) == json.dumps(expected, sort_keys=True), request["terms"]


def test_a_nearly_complete_graph_reaches_the_exact_sampler_and_still_agrees():
    reference, vector = _doors()
    draw = random.Random(3)
    reached = 0
    for n in (20, 33, 64):
        full = n * (n - 1) // 2
        request = _request(draw, n, full - 3, "global", 1200)
        request["terms"] = [{"op": "edge_count", "coeff": -3.0, "k": 0, "scale": "one", "params_k": None}]
        request["zero_temperature"] = False
        expected, found = reference("run_chain", request), vector("run_chain", request)
        assert json.dumps(found, sort_keys=True) == json.dumps(expected, sort_keys=True), n
        reached += expected["non_edge_exact_fallbacks"]
    assert reached > 0


def test_a_cpu_without_the_instructions_is_refused_before_anything_is_built(tmp_path, monkeypatch):
    old = tmp_path / "cpuinfo"
    old.write_text("processor : 0\nflags : fpu sse2 avx2 bmi1 bmi2 abm\n", encoding="utf-8")
    new = tmp_path / "newer"
    new.write_text("processor : 0\nflags : fpu avx512f bmi1 bmi2 abm\n", encoding="utf-8")
    assert not R.cpu_runs("vector", old) and R.cpu_runs("vector", new) and R.cpu_runs("c", old)
    monkeypatch.setattr(R, "cpu_runs", lambda name: name != "vector")
    assert R.library_path("vector") is None
    assert R.available_engines()["vector"] == {"fingerprint": None, "available": False}
