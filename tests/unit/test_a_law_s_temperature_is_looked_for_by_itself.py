from __future__ import annotations

import json
import math

import numpy as np
import pytest

from graph_scale_dynamics.research import race
from graph_scale_dynamics.research import temperature_profile as T
from graph_scale_dynamics.research import temperature_search as S

QUICK = {"walk": {"seeds": 24, "more": 48}, "profiles": {"rungs": [[20, 12], [5, 48]]}, "sure": {"seeds": 200}}


def _made_up(best: float, melts: float, gain: float = 1.0, spread: float = 0.9):
    def one(profile: dict, seed: int, longest: float) -> dict:
        draw = np.random.default_rng([T.key_of(64, "empty", T.name_of(profile), seed) % 2 ** 32, 5])
        beta, warm = profile["to_beta"], profile.get("from_beta", profile["to_beta"]) < profile["to_beta"] and profile["shape"] == T.STRAIGHT
        first = 1e6 * math.exp(min(60.0, 4.0 * (beta - best) ** 2) + spread * draw.standard_normal()) / (gain if warm else 1.0 if profile["shape"] == T.STEADY else 0.85)
        return {"n": 64, "start": "empty", "arm": T.name_of(profile), "profile": profile, "seed": seed, "first": first if first <= longest else None, "longest": longest, "ran": min(first, longest), "held": (0.99 if beta >= melts else 0.4) if first <= longest else None, "changes": 1, "seconds": 0.1}
    return one


def _to_the_end(one, own: float = 4.0, plan: dict = QUICK, rows=()) -> tuple[dict, list[dict], int]:
    rows, rounds = list(rows), 0
    while True:
        looked = T.Search(own, S.latest(rows), S.merged(T.PLAN, plan))
        card = looked.run()
        if not looked.asks:
            return card, rows, rounds
        named = [(T.name_of(ask["profile"]), ask["seed"], ask["longest"]) for ask in looked.asks]
        assert len(set(named)) == len(named)
        rows += [one(ask["profile"], ask["seed"], ask["longest"]) for ask in looked.asks]
        rounds += 1
        assert rounds < 60


@pytest.mark.parametrize("best", [3.0, 3.6, 4.0, 5.1])
def test_the_best_steady_temperature_of_a_made_up_law_is_found_on_either_side_of_its_own(best):
    card, _rows, _rounds = _to_the_end(_made_up(best, melts=1.0))
    assert card["phase"] == T.DONE and abs(card["steady"]["to_beta"] - best) <= 0.2
    assert card["chosen"] == "steady" and card["profile"] == card["steady"], "nothing that changes is faster here"


def test_a_temperature_that_gets_there_sooner_and_does_not_stay_is_not_taken():
    card, _rows, _rounds = _to_the_end(_made_up(3.0, melts=3.4))
    assert card["steady"]["to_beta"] >= 3.4 and card["sure"]["steady"]["held"] >= 0.9
    assert any(float(beta) < 3.4 and found["held"] < 0.9 for beta, found in card["walk"].items())


def test_a_changing_temperature_is_taken_where_it_is_faster_on_fresh_seeds_and_only_there():
    card, rows, _rounds = _to_the_end(_made_up(3.5, melts=1.0, gain=2.5))
    assert card["chosen"] == "moving" and card["profile"]["shape"] == T.STRAIGHT and card["profile"]["from_beta"] < card["profile"]["to_beta"]
    assert card["moving_beside_steady"]["slow_times"] > 1.5 and card["moving_beside_steady"]["p_sooner"] < 0.05
    fresh = {row["seed"] for row in rows if row["seed"] >= T.SURE_SEEDS}
    assert len(fresh) == 200 and card["sure"]["moving"]["seeds"] == 200


def test_a_law_that_no_temperature_brings_there_is_said_to_be_so():
    def never(profile, seed, longest):
        return dict(_made_up(3.0, 1.0)(profile, seed, longest), first=None, ran=longest, held=None)
    card, _rows, _rounds = _to_the_end(never)
    assert card["phase"] == T.NOT_THERE and "profile" not in card


def test_a_search_cut_anywhere_asks_for_what_is_missing_and_ends_the_same():
    one = _made_up(3.4, melts=1.0)
    whole, rows, _rounds = _to_the_end(one)
    for cut in (1, 30, len(rows) // 3, len(rows) - 1):
        again, more, _rounds = _to_the_end(one, rows=rows[:cut])
        assert again == whole and len(more) == len(rows), "no run is made twice"


def test_what_won_at_a_smaller_size_goes_first_at_the_next_in_units_of_its_best_steady_temperature():
    card, _rows, _rounds = _to_the_end(_made_up(3.5, melts=1.0, gain=2.5))
    carried = S.carried_over([card])
    assert 0 < len(carried) <= S.CARRIED and carried[0]["shape"] == card["moving"]["shape"]
    field = T.drawn_profiles(T.steady(4.0), 1e9, S.plan_of(256), carried)
    assert len(field) == S.plan_of(256)["profiles"]["rungs"][0][0]
    assert field[0]["to_beta"] / 4.0 == pytest.approx(card["moving"]["to_beta"] / card["steady"]["to_beta"], rel=1e-3) and field[0]["over_sweeps"] == pytest.approx(carried[0]["over"] * 1e9, rel=1e-3)


def test_a_profile_is_its_stages():
    straight = T.stages(T.moving(T.STRAIGHT, 2.0, 4.0, 3200))
    assert straight[0] == (100.0, 2.0 + 2.0 * 0.5 / 32) and straight[-1] == (None, 4.0) and straight[-2][0] == 3200
    assert T.stages(T.moving(T.ONE_STEP, 2.0, 4.0, 10)) == [(10.0, 2.0), (None, 4.0)] and T.stages(T.steady(3.25)) == [(None, 3.25)]
    doublings = T.moving(T.DOUBLINGS, 2.0, 4.0, 1024)
    assert T.beta_at(doublings, 0.5) == 2.0 and T.beta_at(doublings, 32 * 1.01) == pytest.approx(3.0, abs=0.06) and T.beta_at(doublings, 2000) == 4.0
    factors = [beta for _until, beta in T.stages(T.moving(T.FACTORS, 2.0, 4.0, 100))][:-1]
    assert np.allclose(np.diff(np.log(factors)), math.log(2.0) / 32)
    again = T.moving(T.AGAIN, 2.0, 4.0, 100)
    assert T.beta_at(again, 99) > 3.8 and T.beta_at(again, 101) < 2.2 and T.beta_at(again, 299) > 3.8 and T.beta_at(again, 301) < 2.2, "each round twice as long as the one before"
    for shape in T.MOVING:
        ends = [until for until, _beta in T.stages(T.moving(shape, 4.0, 2.0, 77))]
        assert ends[-1] is None and all(one < other for one, other in zip(ends[:-2], ends[1:-1], strict=True))
    with pytest.raises(ValueError):
        T.moving("sideways", 2.0, 4.0, 10)


def test_fast_is_the_slowest_quarter_and_a_seed_that_was_cut_is_as_long_as_it_ran():
    rows = [{"first": 10.0 ** at, "ran": 10.0 ** at, "held": 1.0, "changes": 1, "seconds": 0} for at in range(7)] + [{"first": None, "ran": 1e7, "held": None, "changes": 1, "seconds": 0}]
    found = T.told(rows, sure=True)
    assert found["slow"] == pytest.approx(10 ** 6.5) and found["there"] == 7 and found["seeds"] == 8 and not T.serves(found, T.PLAN["bars"])
    assert found["slow_in"][0] <= found["slow"] <= found["slow_in"][1]
    curve = T.bottom([2.0, 2.5, 3.0, 3.5, 4.0, 4.5], [np.exp((beta - 3.2) ** 2) * np.ones(20) for beta in (2.0, 2.5, 3.0, 3.5, 4.0, 4.5)])
    assert curve["beta"] == pytest.approx(3.2, abs=0.01)


def test_a_law_s_file_is_read_as_its_page_saves_it_and_a_law_with_nothing_to_look_for_says_why(tmp_path):
    law = race.law("a283415b")
    for name, held in (("bare", law), ("saved", {"contract": "x", "candidate_id": "y", "spec": law}), ("list", {"laws": [{"spec": law}]})):
        (tmp_path / f"{name}.json").write_text(json.dumps(held))
        assert S.law_in(tmp_path / f"{name}.json") == law
    for name, held, why in (("other", {}, "list of laws"), ("two", {"laws": [{"spec": law}, {"spec": law}]}, "holds 2 laws")):
        (tmp_path / f"{name}.json").write_text(json.dumps(held))
        with pytest.raises(ValueError, match=why):
            S.law_in(tmp_path / f"{name}.json")
    assert S.refused(law, 64) is None and S.refused(law, 256) is None
    assert "zero temperature" in S.refused(dict(law, dynamics=dict(law["dynamics"], zero_temperature=True)), 64)
    unknown = dict(law, terms=[{"op": "square_count", "params": {}, "coeff": {"c0": -1.0, "scale": "one"}}])
    assert S.refused(unknown, 64) is not None


def test_the_queue_goes_from_a_law_s_file_to_its_card_and_goes_on_after_a_stop(tmp_path):
    law = race.law("a283415b")
    (tmp_path / "babe.json").write_text(json.dumps(law))
    plan = {"walk": {"seeds": 4, "more": 6, "step": 0.2}, "profiles": {"rungs": [[5, 3]]}, "sure": {"seeds": 6}, "bars": {"there": 0.5, "held": 0.5}}
    said: list[str] = []
    [card] = S.queue([tmp_path / "babe.json"], tmp_path / "rows", cores=2, sizes=(36,), plan=plan, say=said.append)
    [size] = card["sizes"]
    assert size["phase"] == T.DONE and size["profile"] == size[size["chosen"]] and "times sooner than at beta 4 as drawn" in said[-1]
    path = tmp_path / "rows" / f"{card['law'][:16]}.jsonl"
    rows = S.kept(path)
    assert all(row["closed"] for row in rows if row["first"] is not None) and all(row["contract"] == T.ROW for row in rows)
    path.write_text("\n".join(path.read_text().split("\n")[:-4]) + '\n{"n": 36, "sta')
    [again] = S.queue([tmp_path / "babe.json"], tmp_path / "rows", cores=1, sizes=(36,), plan=plan, say=said.append)
    drop = lambda one: json.loads(json.dumps({key: value for key, value in one.items()}, default=float), parse_float=lambda text: round(float(text), 6))
    for held in (size, again["sizes"][0]):
        for found in (*held["walk"].values(), *held["sure"].values()):
            found.pop("seconds")
    named = lambda held: {(row["arm"], row["seed"]) for row in held}
    assert drop(again["sizes"][0]) == drop(size) and named(S.kept(path)) == named(rows)
