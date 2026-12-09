from __future__ import annotations

CURVED = {"dsl_version": 1, "init": "empty",
          "dynamics": {"beta": 4.0, "kind": "equilibrium", "locality": 0.5, "zero_temperature": False,
                       "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}, "sweeps": 30},
          "terms": [{"coeff": {"c0": 1.0, "scale": "one"}, "op": "degree_anchor", "params": {"k": 6}},
                    {"coeff": {"c0": -0.02, "scale": "one"}, "op": "ollivier_curvature", "params": {}},
                    {"coeff": {"c0": 0.5, "scale": "one"}, "op": "triangle_count", "params": {}}]}
DRAW = ["degree_anchor", "triangle_count", "edge_count"]


def test_a_hand_fed_law_is_held_to_the_language_and_a_law_of_a_dex_to_the_draw():
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import dex_check
    from graph_scale_dynamics.scheduling.campaign import law_limits
    spec = {"complexity_budget": 2, "operator_whitelist": DRAW, "study_design": {"dex": True}}
    assert law_limits(spec, CURVED) == (2, DRAW), "a law read in from a dex keeps the draw's limits"
    assert law_limits(spec, CURVED, hand_fed=True) == (dsl.complexity(CURVED), None), (
        "a hand-fed law is class work: the language's limits, not the blind draw's")
    assert dex_check.problems_here(spec, CURVED) and not dex_check.problems_here(spec, CURVED, hand_fed=True)


def test_a_law_s_own_terms_are_allowed_around_it_and_the_draw_s_elsewhere():
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.scheduling.campaign import around
    budget, allowed = around(2, DRAW, CURVED)
    assert budget == dsl.complexity(CURVED) and allowed == sorted(set(DRAW) | {"ollivier_curvature"})
    assert around(7, DRAW, None) == (7, DRAW) and around(7, None, CURVED) == (max(7, dsl.complexity(CURVED)), None)
    state = {"complexity_budget": 2, "whitelist": DRAW}
    off, refused = focus.knockouts(state, dsl.normalize(CURVED))
    assert sorted(point["term"] for point in off) == ["degree_anchor k=6", "ollivier_curvature", "triangle_count"]
    assert not refused, "each term of a hand-fed law switched off is a law its neighbourhood may hold"


def test_which_laws_of_known_answer_lead_the_zones_is_the_design_s_plan():
    from graph_scale_dynamics.operations import dex_check
    from graph_scale_dynamics.operations import zone_choice as Z
    assert dex_check.leading({}) == ("P1",), "the designs made before 1004 lead with P1"
    assert dex_check.leading({"plan": {"search": {"known_first": []}}}) == (), "190's design: none leads"
    controls = [{"label": "P1", "candidate_id": "p" * 64, "spec": CURVED}]
    assert Z.known_first(controls, done=set(), labels=()) is None
    assert Z.known_first(controls, done=set())["code"] == "P1"
