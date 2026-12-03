from __future__ import annotations

import json
from dataclasses import replace

from graph_scale_dynamics.decisions import engine as E
from graph_scale_dynamics.decisions.decider import decision_inputs
from graph_scale_dynamics.decisions.engine import Policy, Rung, Seed
from graph_scale_dynamics.decisions.replay import replay
from graph_scale_dynamics.observability import child_diagnostics as D
from graph_scale_dynamics.operations.failure_repair import seed_is_the_fleets

POLICY = replace(Policy(dense_cap=32.0), work_budgets=((256, 10 ** 9), (1024, 10 ** 9), (4096, 10 ** 9),
                                                       (16384, 10 ** 9)))


def _rung(n: int, per_move: float, moves: int = 1000) -> Rung:
    seed = Seed(first_chunk_units=int(per_move * moves), first_chunk_moves=moves, first_multiplier=1)
    return Rung(n=n, mean_degree=4.0, connected_fraction=1.0, seeds=(seed, seed, seed))


def test_one_size_below_prices_as_before_and_more_sizes_add_their_growth():
    one = E.first_chunk_prediction([_rung(1024, 100.0)], POLICY, 4096)
    assert one["predicted"] == 100 * 1000 * 4 and one["growth"] == 0.0 and one["from_sizes"] == [1024], (
        "a law read at one size is priced as it was: its cost a move held, its moves grown with N")
    two = E.first_chunk_prediction([_rung(256, 50.0), _rung(1024, 100.0)], POLICY, 4096)
    assert two["growth"] == 0.5 and two["predicted"] == 100 * 2 * 1000 * 4 and two["from_sizes"] == [256, 1024]
    three = E.first_chunk_prediction([_rung(64, 25.0), _rung(256, 50.0), _rung(1024, 100.0), _rung(16, 1.0)],
                                     POLICY, 4096)
    assert three["from_sizes"] == [64, 256, 1024] and three["growth"] == 0.5, "the last three sizes, fitted"
    bent = E.first_chunk_prediction([_rung(64, 10.0), _rung(256, 40.0), _rung(1024, 80.0)], POLICY, 4096)
    assert 0.5 < bent["growth"] < 1.0, "a law whose cost a move grows faster at first is fitted between"
    falling = E.first_chunk_prediction([_rung(256, 200.0), _rung(1024, 100.0)], POLICY, 4096)
    assert falling["growth"] == 0.0 and falling["predicted"] == one["predicted"], (
        "a cost a move that falls is priced as one held: never below the price of 942")
    same = E.first_chunk_prediction([_rung(256, 50.0), _rung(1024, 100.0)], POLICY, 1024, same_size=True,
                                    multiplier=4)
    assert same["growth"] == 0.0 and same["predicted"] == 100 * 1000 * 4, "a longer chain at its size has no growth"


def test_a_seed_past_its_budget_before_a_whole_chunk_parks_its_law_over_budget_where_it_ran_past():
    rungs = [_rung(64, 10.0), _rung(256, 20.0)]
    decision = E.decide("law", rungs, POLICY, past_budget_seeds={1024: 2})
    assert (decision.action, decision.rule, decision.at_n, decision.next_n) == (E.STOP, E.OVER_BUDGET, 1024, None)
    assert decision.facts == {"past_budget_seeds": {1024: 2}} and "before a whole chunk" in decision.reason
    assert E.decide("law", rungs, POLICY, past_budget_seeds={4096: 1, 1024: 1}).at_n == 1024, "the first size"
    failing = E.decide("law", rungs, POLICY, past_budget_seeds={1024: 1}, failed_seeds={1024: 1})
    assert failing.rule == E.OVER_BUDGET, "a seed past its budget says why the rung will not be whole"
    inputs = decision_inputs("law", rungs, POLICY, past_budget_seeds={1024: 2})
    assert json.loads(json.dumps(inputs))["past_budget_seeds"] == {"1024": 2}
    again = replay(json.loads(json.dumps(inputs)))
    assert (again.action, again.rule, again.reason) == (decision.action, decision.rule, decision.reason)
    assert "past_budget_seeds" not in decision_inputs("law", rungs, POLICY), "a law with none records none"


def test_a_seed_past_its_budget_is_its_law_s_and_never_tried_again():
    diagnostics = {"classification": "python_exception", "returncode": 1,
                   "terminal_receipt": {"status": "failure", "error_class": D.PAST_BUDGET_CLASS,
                                        "exception_type": "PastBudgetBeforeAWholeChunk", "message": D.PAST_BUDGET_TEXT}}
    assert D.failure_class(diagnostics) == D.PAST_BUDGET_CLASS
    error = D.concise_failure(diagnostics)
    assert D.PAST_BUDGET_TEXT in error
    assert not seed_is_the_fleets("failed", error, [D.PAST_BUDGET_CLASS]), "the fleet gives back none of it"


def test_the_prices_are_judged_on_what_each_law_s_next_size_cost():
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("first_chunk_prices", Path(__file__).resolve().parents[2]
                                                  / "tools" / "first_chunk_prices.py")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)

    def row(law, from_n, cost, budget=10 ** 6, moves=1000):
        facts = {"first_chunk": {"from_n": from_n, "units_a_move": cost, "predicted": int(cost * moves),
                                 "budget": budget, "growth": 0.0}}
        return {"campaign_id": "1", "candidate_id": law, "next_n": from_n * 4, "facts_json": json.dumps(facts)}
    rows = [row("steady", 64, 100.0), row("steady", 256, 100.0), row("steady", 1024, 100.0),
            row("rising", 64, 100.0), row("rising", 256, 400.0), row("rising", 1024, 1600.0)]
    found = tool.judged(rows)["rules"]
    assert found["one size below"] == {"pairs": 4, "over_in_fact": 1, "started_and_ran_past": 1,
                                       "parked_though_it_fit": 0}, "a cost a move that quadruples a size runs past"
    assert found["two sizes, the latest growth"]["started_and_ran_past"] == 0
    assert found["three sizes, fitted, never below no growth (943)"]["parked_though_it_fit"] == 0
