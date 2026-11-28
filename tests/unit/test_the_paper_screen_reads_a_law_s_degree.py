from __future__ import annotations

import pytest

G142 = {"dsl_version": 1, "init": "empty",
        "dynamics": {"beta": 25.6258, "kind": "equilibrium", "locality": 0.177088,
                     "move_mix": {"add": 0.052703, "delete": 0.052703, "swap": 0.894594}, "sweeps": 30,
                     "zero_temperature": True},
        "terms": [{"coeff": {"c0": 0.0587954, "scale": "one"}, "op": "degree_anchor", "params": {"k": 9}},
                  {"coeff": {"c0": 2.0562, "scale": "one"}, "op": "degree_anchor_abs", "params": {"k": 2}},
                  {"coeff": {"c0": 0.00775721, "scale": "one"}, "op": "degree_neighbor_gradient", "params": {}},
                  {"coeff": {"c0": 0.010602, "scale": "one"}, "op": "square_count", "params": {}}]}
G73 = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.492177, "kind": "equilibrium", "locality": 0.838066,
                    "move_mix": {"add": 0.059, "delete": 0.059, "swap": 0.882}, "sweeps": 30,
                    "zero_temperature": True},
       "terms": [{"coeff": {"c0": 15.917488849, "scale": "one"}, "op": "degree_anchor_abs", "params": {"k": 19}},
                 {"coeff": {"c0": 0.0968841508252, "scale": "one"}, "op": "degree_cube_sum", "params": {}},
                 {"coeff": {"c0": -0.0131179918623, "scale": "one"}, "op": "square_count", "params": {}}]}


def _law(terms, *, beta=2.0, zero=False):
    dynamics = {"beta": beta, "kind": "equilibrium", "sweeps": 30,
                "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}
    if zero:
        dynamics["zero_temperature"] = True
    return {"dsl_version": 1, "init": "empty", "dynamics": dynamics,
            "terms": [{"coeff": {"c0": c, "scale": "one"}, "op": op, "params": params} for op, params, c in terms]}


def _lattice_control() -> dict:
    from graph_scale_dynamics.operations import standing_controls as S
    return next(law for law in S.laws(S.load_criterion()) if law["label"] == "P1")["spec"]


def test_a_law_whose_nodes_all_want_degree_two_is_a_set_of_rings_on_paper():
    from graph_scale_dynamics.research import degree_screen as D
    found = D.screen(G142)
    assert (found["verdict"], found["class"], found["degree"], found["next"]) == (D.FORCED, D.RINGS, 2, 3)
    assert found["per_node"] == pytest.approx(0.0587954 * 49) and found["gap"] == pytest.approx(2.0562 - 13 * 0.0587954)
    assert "a set of rings, d = 1 whatever else" in found["words"]
    edges = {e["term"]: e for e in found["edges"]}
    held = edges["term 2 degree_anchor_abs k=2"]
    assert held["down"] == pytest.approx(1.0 - 13 * 0.0587954 / 2.0562, abs=1e-6) and held["below"] == 3, (
        "degree 2 holds while the |d-2| coupling is more than 13 times the (d-9)^2 one")
    assert held["up"] is None and edges["term 1 degree_anchor k=9"]["above"] == 3
    assert "down to 0.372 times (then degree 3)" in " ".join(D.edges_words(found))


def test_a_law_whose_degree_decides_and_whose_squares_weigh_little_is_set_by_degree():
    from graph_scale_dynamics.research import degree_screen as D
    found = D.screen(G73)
    assert (found["verdict"], found["degree"]) == (D.SET_BY_DEGREE, 7)
    assert found["per_node"] == pytest.approx(15.917488849 * 12 + 0.0968841508252 * 343)
    assert found["shape_against_degree"] < D.SHAPE_COMPETES
    anchor = next(e for e in found["edges"] if e["term"].startswith("term 1"))
    assert anchor["up"] == pytest.approx(169 * 0.0968841508252 / 15.917488849 - 1.0, abs=1e-6) and anchor["above"] == 8, (
        "about 3% more anchor and every node wants degree 8")
    assert anchor["below"] == 6


def test_the_lattice_control_is_shaped_its_squares_weighing_as_much_as_its_degree():
    from graph_scale_dynamics.research import degree_screen as D
    found = D.screen(_lattice_control())
    assert (found["verdict"], found["degree"], found["gap"]) == (D.SHAPED, 4, 5.0)
    assert found["edges"] == [], "where the squares can move the degree the paper draws no edge"


def test_scaling_every_coupling_of_a_zero_temperature_law_changes_nothing_on_paper():
    from graph_scale_dynamics.research import degree_screen as D
    scaled = dict(G73, terms=[dict(t, coeff=dict(t["coeff"], c0=7.0 * t["coeff"]["c0"])) for t in G73["terms"]])
    one, seven = D.screen(G73), D.screen(scaled)
    assert (one["verdict"], one["degree"], one["next"]) == (seven["verdict"], seven["degree"], seven["next"])
    assert one["shape_against_degree"] == pytest.approx(seven["shape_against_degree"], rel=1e-6)


@pytest.mark.parametrize("terms, beta, verdict, kind", [
    ([("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0)], 0.1, "loose", "open"),
    ([("wedge_count", {}, 1.0)], 2.0, "tie", "empty"),
    ([("triangle_count", {}, -1.0)], 2.0, "no degree terms", None),
    ([("edge_count", {}, -80.0), ("degree_square_sum", {}, 1.0)], 2.0, "forced", "dense"),
    ([("degree_anchor", {"k": 1}, 3.0)], 2.0, "forced", "pairs"),
    ([("edge_count", {}, 2.0)], 2.0, "forced", "empty"),
])
def test_each_verdict_of_the_paper(terms, beta, verdict, kind):
    from graph_scale_dynamics.research import degree_screen as D
    found = D.screen(_law(terms, beta=beta))
    assert found["verdict"] == verdict and found["class"] == kind
    assert found["rank"] == D.RANKS[verdict] and found["words"]


def test_only_a_forced_law_is_written_on_paper_without_a_run():
    from graph_scale_dynamics.research import degree_screen as D
    assert D.ON_PAPER == (D.FORCED,)
    assert D.RANKS[D.SHAPED] < D.RANKS[D.SET_BY_DEGREE] < D.RANKS[D.TIED] < D.RANKS[D.FORCED]
