from __future__ import annotations

import random

from graph_scale_dynamics.operations import dex_check, dex_groups

SIZES = [64, 256, 1024, 4096]


def _chain(law: str, n: int, seed: int, seconds: float, source: str, start: str = "empty") -> dict:
    return {"law": law, "n": n, "seed": seed, "replicate": 0, "chain": 0, "init": start, "ran": True, "seconds": seconds,
            "source": source}


def test_a_law_s_recorded_seconds_at_a_size_are_one_seed_s_chains_summed_and_averaged_over_seeds_and_sources():
    rows = {"a": [_chain("a", 4096, seed, 10.0, "study 182's folder", start) for seed in (0, 1, 2) for start in ("empty", "bcc")]
            + [_chain("a", 4096, 0, 40.0, "study 178's folder")]
            + [dict(_chain("a", 4096, 5, 99.0, "study 178's folder"), ran=False)]
            + [dict(_chain("a", 64, 0, 1.0, "study 182's folder"), seconds=None)],
            "b": []}
    assert dex_check.seconds_of(rows) == {"a": {"4096": 30.0}}, (
        "two chains of ten seconds a seed in one source, one of forty in another: twenty and forty, thirty; a chain "
        "that did not run or holds no time counts for nothing")


def _world(laws: int, rng: random.Random):
    recorded, truth = {}, {}
    for index in range(laws):
        law = f"law{index}"
        heavy = rng.choice([0.2, 1.0, 1.0, 6.0, 40.0])
        recorded[law] = {str(n): round(heavy * (n / 64) ** 1.3 * 0.01, 4) for n in SIZES}
        truth[law] = {n: 1.8 + 1.35 * recorded[law][str(n)] * rng.uniform(0.8, 1.25) for n in SIZES}
    return recorded, truth


def test_what_a_check_has_left_is_within_a_factor_of_two_of_what_it_then_takes_from_its_first_seed_to_its_last():
    rng = random.Random(919)
    recorded, truth = _world(120, rng)
    laws, seeds = sorted(recorded), 3
    order = [(law, n) for n in SIZES for law in laws]
    whole = sum(truth[law][n] * seeds for law, n in order)
    for share in (0.0, 0.1, 0.3, 0.6, 0.9):
        done = order[:int(share * len(order))]
        cells = {(law, n): {"done": seeds} for law, n in done}
        walls = {(law, n): truth[law][n] for law, n in done}
        typical = {}
        rows = dex_groups._by_size(laws, SIZES, cells, typical, seeds, recorded, walls)
        told = sum(row["left_seconds"] for row in rows)
        left = whole - sum(truth[law][n] * seeds for law, n in done)
        assert 0.5 <= told / left <= 2.0, (share, round(told), round(left))
        assert not any(row["rough"] for row in rows), "nothing is guessed where the record holds every law's time"
        assert sum(row["by_record"] for row in rows) == (len(order) - len(done)) * seeds
    by_typical = dex_groups._by_size(laws, SIZES, {}, {64: 2.0}, seeds)
    assert by_typical[0]["left_seconds"] == 2.0 * len(laws) * seeds and not by_typical[0]["rough"]
    assert by_typical[3]["rough"] and by_typical[3]["by_record"] == 0, "with no record and no run at a size, the time is a guess and says so"


def test_the_ratio_of_this_host_s_wall_time_to_the_record_is_learned_size_by_size_from_five_laws_on():
    recorded = {f"l{i}": {"64": 0.05, "4096": 100.0} for i in range(8)}
    walls = {(f"l{i}", 64): 2.0 for i in range(8)}
    walls.update({(f"l{i}", 4096): 150.0 for i in range(4)})
    assert dex_groups.wall_ratio(64, walls, recorded) == 40.0, "a small size is all overhead: forty times its chains' seconds"
    assert dex_groups.wall_ratio(4096, walls, recorded) == 1.0, "four laws are too few to learn from: the record as it is"
    walls[("l4", 4096)] = 150.0
    assert dex_groups.wall_ratio(4096, walls, recorded) == 1.5
    assert dex_groups.wall_ratio(1024, walls, recorded) == 1.0


def test_the_check_the_second_size_and_the_zoning_are_one_timeline_each_with_its_time_so_far_and_left():
    check = {"done": 289, "of": 289, "by_n": [{"n": 4096, "running": 0, "left_seconds": 0.0, "rough": False, "by_record": 0}]}
    state = {"dex_check": {"began_utc": "2026-12-01T12:44:59Z", "done_utc": "2026-12-01T14:29:00Z"},
             "dex_groups": {"second": {"n": 16384, "wanted": 138, "read": 136, "gave_up": {"x": "why", "y": "why"}, "waiting": 0,
                                       "since_utc": "2026-12-01T13:48:10Z", "done_utc": "2026-12-01T14:29:00Z"}},
             "zoning": {"zones": {"offered": 28, "searched": 3, "passed_over": 0, "mapped": 3, "left": 25}, "done": False,
                        "since_utc": "2026-12-01T14:29:00Z", "hours": 2.16, "zones_an_hour": 1.39, "hours_left": 16.5,
                        "said": "the zoning: 224 parked"}}
    found = dex_groups.timeline(state, check, now="2026-12-01T16:38:20Z")
    assert [(p["key"], p["done"], p["of"], p["finished"]) for p in found] == [
        ("check", 289, 289, "2026-12-01T13:48:10Z"), ("second", 138, 138, "2026-12-01T14:29:00Z"), ("zoning", 3, 28, None)]
    assert [p["elapsed_seconds"] for p in found] == [3791.0, 2450.0, 7760.0]
    assert [p["left_seconds"] for p in found] == [0.0, 0.0, 59400.0]
    assert found[2]["zones_an_hour"] == 1.39 and found[2]["mapped"] == 3
    running = {"done": 40, "of": 289, "by_n": [{"n": 4096, "running": 16, "left_seconds": 48000.0, "rough": True, "by_record": 700}]}
    early = dex_groups.timeline({"dex_check": {"began_utc": "2026-12-01T12:44:59Z"}}, running, now="2026-12-01T12:54:59Z")
    assert len(early) == 1 and early[0]["finished"] is None and early[0]["elapsed_seconds"] == 600.0
    assert early[0]["left_seconds"] == 3000.0 and early[0]["workers_seconds_left"] == 48000.0 and early[0]["rough"], (
        "what the workers have left, over the runs on it now")
    waiting = dict(state, dex_groups={"second": {"n": 16384, "wanted": 138, "read": 46, "waiting": 92,
                                                 "since_utc": "2026-12-01T13:48:10Z"}}, zoning={})
    second = dex_groups.timeline(waiting, check, now="2026-12-01T14:08:10Z")[1]
    assert second["finished"] is None and second["left_seconds"] == 2400.0, "92 left at 46 in twenty minutes: forty more"
    assert dex_groups.timeline({}, {"done": 0, "of": 0, "by_n": []}, now="2026-12-01T14:08:10Z")[0]["elapsed_seconds"] is None
