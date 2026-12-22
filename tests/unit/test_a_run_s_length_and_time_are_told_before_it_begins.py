from __future__ import annotations

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.observability import course
from graph_scale_dynamics.operations import push, start_costs, told_ahead
from graph_scale_dynamics.research import run_forecast as RF
from tools import told_ahead as T

LAW = dsl.normalize({"dsl_version": 1, "init": "empty", "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 1.0, "scale": "one"}}],
                     "dynamics": {"kind": "equilibrium", "beta": 1.0, "zero_temperature": True, "sweeps": 30, "move_mix": {"add": 0.5, "delete": 0.5, "swap": 0.0}}})


def _run(n: int, moves_a_node: float = 960.0, us: float = 0.5, *, degree: float = 4.0, certified=True, settled=None, seed=1, at="2026-12-22T01:00:00Z",
         began="2026-12-22T00:30:00Z", start="bcc", law="a", multiplier=1, accepted=5) -> dict:
    return {"candidate_id": law, "n": n, "seed": seed, "start": start, "at": at, "began": began, "moves": int(moves_a_node * n), "moves_a_node": moves_a_node,
            "accepted_moves": accepted, "certified": certified, "settled": settled, "seconds": us * 1e-6 * moves_a_node * n, "edges": int(degree * n / 2),
            "multiplier": multiplier}


def test_the_length_is_the_most_a_smaller_size_needed_and_the_time_is_that_length_at_the_price_of_a_move():
    runs = [_run(1024, 960), _run(4096, 1920, settled=960), _run(4096, 960, settled=480), _run(4096, 960, settled=480), _run(16384, 7680)]
    told = RF.tell(runs, 16384, {})
    grown = RF.table()["16384"][RF.density(2 * 4096, 4096)]
    assert told["reason"] == RF.TOLD and told["moves_a_node"] == 1920 and told["settled"] == 960 and told["from_n"] == 4096, "its own size's runs tell nothing of it"
    assert told["seconds"] == pytest.approx(960 * 16384 * 0.5e-6 * grown) and told["basis"] == RF.STUDY, "the typical length, a move dearer as study 195 found"
    assert RF.tell(runs, 16384, {}, at_least=3840)["moves_a_node"] == 3840 == RF.least(30, 64), "no run of the size ends before its second check"


def test_a_start_s_settling_is_told_only_where_a_later_look_agreed_at_every_smaller_run():
    assert RF.tell([_run(4096, 960, settled=480), _run(1024, 960, settled=120)], 16384, {})["settled"] == 480
    assert RF.tell([_run(4096, 960, settled=480), _run(4096, 1920, settled=1920)], 16384, {})["settled"] is None, "one still changed at its last look"
    assert RF.tell([_run(4096, 960), _run(1024, 960, settled=120)], 16384, {})["settled"] == 120, "a run that recorded no look says nothing"


def test_where_it_cannot_be_told_the_reason_is_said():
    assert RF.tell([_run(4096)], 4096, {})["reason"] == RF.FIRST and RF.tell([], 64, {})["seconds"] is None
    unsure = RF.tell([_run(1024, certified=False)], 4096, {})
    assert unsure["reason"] == RF.UNCERTIFIED and unsure["moves_a_node"] is None and unsure["seconds"] > 0, "a time as if it took as long again, and no length"
    assert RF.tell([dict(_run(1024), seconds=0.0)], 4096, {})["reason"] == RF.UNTIMED
    assert set(RF.REASONS) == {RF.TOLD, RF.FIRST, RF.UNCERTIFIED, RF.UNTIMED}


def test_the_growth_of_a_move_s_price_is_learned_from_this_folder_once_enough_runs_have_said_it():
    prices: dict = {}
    for seed in range(RF.LEAST - 1):
        RF.learn(prices, [_run(4096, us=0.5)], _run(16384, us=1.5, seed=seed))
    at = RF.density(2 * 16384, 16384)
    assert list(prices) == [f"16384|{at}"] and RF.growth(prices, 16384, at)[1] == RF.STUDY
    RF.learn(prices, [_run(4096, us=0.5)], _run(16384, us=1.5))
    assert RF.growth(prices, 16384, at) == (3.0, RF.HERE) and RF.growth(prices, 16384, 0) == (3.0, RF.EVERY_DENSITY)
    RF.learn(prices, [_run(4096, certified=False)], _run(16384))
    RF.learn(prices, [_run(4096)], _run(16384, certified=False))
    assert len(prices[f"16384|{at}"]) == RF.LEAST, "a run that ended without a certificate teaches nothing"
    for _ in range(2 * RF.KEPT):
        RF.learn(prices, [_run(4096, us=0.5)], _run(16384, us=0.5))
    assert len(prices[f"16384|{at}"]) == RF.KEPT and RF.growth(prices, 16384, at)[0] == 1.0, "the last runs count, on this machine as it is now"
    last = RF.table()[str(max(map(int, RF.table())))][at]
    assert RF.growth({}, 4 ** 10, at) == (last, RF.BEYOND)


def test_a_start_is_settled_from_the_first_look_after_which_its_graph_no_longer_changes():
    def look(sweeps, edges, giant=1.0, kept=0):
        return {"sweeps": sweeps, "edges": edges, "giant": giant, "kept": kept, "cycle_rank": 0}
    assert course.settled([look(30, 9000), look(60, 4200), look(120, 4110), look(240, 4100)], 4096) == 120
    assert course.settled([look(30, 4100), look(60, 6000), look(120, 4100)], 4096) == 120, "back where it was is not settled before"
    assert course.settled([look(30, 4100, 0.5), look(60, 4100)], 4096) == 60 and course.settled([], 4096) is None
    compact = {"n": 4096, "course": {"points": [{"sweeps": 30, "chains": {"bcc": look(30, 4100)}}, {"sweeps": 60, "chains": {"bcc": look(60, 4100)}}]}}
    looks = course.looks_of_chain(compact, "bcc")
    assert looks == [look(30, 4100), look(60, 4100)] and course.settled(looks, 4096) == 30 and course.looks_of_chain(compact, "fcc") == []


def test_every_run_is_told_only_from_what_had_ended_before_it_began_and_set_beside_what_it_took():
    early = [_run(4096, 960, seed=seed, at="2026-12-22T00:10:00Z", settled=480) for seed in range(3)]
    late = _run(4096, 3840, seed=4, at="2026-12-22T00:40:00Z", settled=480)
    runs = sorted([*early, late, _run(16384, 1920, seed=1, settled=960), _run(16384, 960, seed=2, settled=240, at="2026-12-22T01:00:01Z")], key=lambda run: run["at"])
    found = T.read(runs, {"a": LAW})
    held = found["sizes"]["16384"]
    assert (held["runs"], held["short"], held["settled"], held["settled_late"]) == (2, 1, 2, 1), "the seed of 3,840 ended after these began, and tells them nothing"
    assert found["untold"] == {RF.FIRST: 4} and sum(held["off"].values()) == 2
    assert found["forecast_said"].startswith("N=16,384: 2 runs told, 1 needed longer, their time off by a factor of ")
    again = told_ahead.compared([_run(16384, 960, seed=3)], {"a": LAW}.get, lambda _law, _start: early, found)
    assert again["sizes"]["16384"]["runs"] == 3, "added to what was counted before"
    assert told_ahead.compared([_run(4096, certified=None)], {"a": LAW}.get, lambda _law, _start: [])["untold"] == {}, "a run recorded before 1129 does not say how it ended"


def test_the_typical_error_is_read_from_its_bins():
    assert told_ahead.typical_off({}) is None and told_ahead.typical_off({"0": 9, "20": 1}) == 1.02
    assert told_ahead.typical_off({"0": 8, "20": 2}, 0.9) == 2.03


def test_the_committed_prices_are_made_as_the_tool_makes_them():
    runs = [_run(n, 960, 0.5 * factor, seed=seed, law=str(law)) for law in range(RF.LEAST) for seed in range(3) for n, factor in ((4096, 1.0), (16384, 1.1), (65536, 1.98))]
    made = T.prices(runs)
    at = RF.density(2 * 4096, 4096)
    assert set(made["growth"]) == {"16384", "65536"} and made["growth"]["16384"][at] == 1.1 and made["growth"]["65536"] == [1.8] * (len(RF.DENSITIES) + 1)
    assert set(RF.table()) == {"256", "1024", "4096", "16384", "65536"} and all(len(row) == len(RF.DENSITIES) + 1 for row in RF.table().values())


def test_a_seed_under_way_has_the_time_left_of_its_own_start():
    row = {"n": 16384, "seed": 1, "start": "bcc", "status": "queued", "campaign_id": "1", "spent": 0.0, "job_id": "j"}
    costs = {"starts": [{"start": "bcc", "sizes": [{"n": 16384, "told": {"seconds": 90.0}}, {"n": 4096, "told": None}]}]}
    assert start_costs.told_seconds(costs) == {(16384, "bcc"): 90.0} and start_costs.told_seconds(None) == {}
    own = push.runs([row], {16384: 7.0}, told=start_costs.told_seconds(costs))["sizes"][0]["seeds"][0]
    other = push.runs([row], {16384: 7.0})["sizes"][0]["seeds"][0]
    assert own["typical_seconds"] == 90.0 and other["typical_seconds"] == 7.0
