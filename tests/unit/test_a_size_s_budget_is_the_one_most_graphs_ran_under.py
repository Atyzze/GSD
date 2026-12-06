from __future__ import annotations

from graph_scale_dynamics.services.api.study_scope import merge_ladder

G, T = 10 ** 9, 10 ** 12


def test_the_ladder_shows_the_budget_most_graphs_of_a_size_ran_under():
    study = {"n": 64, "completed": 375, "work_budget": 400 * G, "budget_seconds": 60.0, "work_units_most": 110 * G}
    blind = {"n": 64, "completed": 0, "work_budget": 400 * G, "budget_seconds": 60.0, "work_units_most": None}
    controls = {"n": 64, "completed": 0, "work_budget": 96 * T, "budget_seconds": 14400.0, "work_units_most": None}
    merged = merge_ladder([[study], [blind], [controls]])[0]
    assert (merged["work_budget"], merged["budget_seconds"]) == (400 * G, 60.0), (
        "the standing controls' four hours, with no graph run yet, is not the size's limit")
    assert merged["work_units_most"] == 110 * G
    assert merge_ladder([[blind], [controls], [dict(blind)]])[0]["work_budget"] == 400 * G, "nothing ran: most campaigns"
    assert merge_ladder([[blind], [controls]])[0]["work_budget"] == 400 * G, "a tie: the lower"
    assert merge_ladder([[dict(controls, completed=15)], [blind]])[0]["work_budget"] == 96 * T
    assert merge_ladder([[{"n": 64, "completed": 3}]])[0].get("work_budget") is None
