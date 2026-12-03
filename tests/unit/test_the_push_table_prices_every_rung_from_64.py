from __future__ import annotations

from graph_scale_dynamics.operations import push


def _ran(n: int, seconds: float, peak: int, runs: int = 3) -> dict:
    return {"n": n, "runs": runs, "seconds": seconds, "peak_bytes": peak, "edges": None}


def test_every_rung_is_a_row_from_64_the_four_of_the_base_block_named_automatic():
    found = [_ran(64, 2.0, 40_000_000), _ran(256, 6.0, 60_000_000), _ran(1024, 30.0, 150_000_000)]
    priced = push.cost(None, "law", found=found)
    rows = priced["sizes"]
    assert [row["n"] for row in rows] == [64, 256, 1024, 4096, 16384, 65536, 262144, 1048576, 4194304]
    assert [row["automatic"] for row in rows] == [True] * 4 + [False] * 5
    assert [row["run"] for row in rows] == [True, True, True] + [False] * 6
    assert rows[0]["core_hours_spent"] == round(3 * 2.0 / 3600.0, 2) and rows[2]["runs"] == 3
    assert rows[3]["seconds"] is not None, "a base rung a gate left unrun is priced like the rest"
    assert priced["base"] == [64, 256, 1024, 4096] and 16384 in priced["ladder"]
    assert "never skips" in priced["climb"]


def test_each_row_says_how_its_time_and_memory_grew_from_the_size_below():
    found = [_ran(64, 1.0, 10_000_000), _ran(256, 4.0, 40_000_000), _ran(1024, 32.0, 80_000_000)]
    rows = {row["n"]: row for row in push.cost(None, "law", found=found)["sizes"]}
    assert rows[64]["time_growth"] is None and rows[64]["memory_growth"] is None
    assert rows[256]["time_growth"] == 1.0 and rows[256]["memory_growth"] == 1.0
    assert rows[1024]["time_growth"] == 1.5 and rows[1024]["memory_growth"] == 0.5
    assert rows[4096]["time_growth"] == rows[4096]["growth"] == 1.5, "a priced size grows as it was priced"


def test_a_push_to_a_size_spends_its_whole_ladder_again_less_the_rungs_its_campaign_holds_whole():
    found = [_ran(n, s, 10_000_000 * i) for i, (n, s) in enumerate(((64, 1.0), (256, 4.0), (1024, 16.0), (4096, 64.0)), 1)]
    fresh = {row["n"]: row for row in push.cost(None, "law", found=found)["sizes"]}
    climbed = {row["n"]: row for row in push.cost(None, "law", found=found, climbed=[64, 256, 1024, 4096])["sizes"]}
    whole_ladder = 3 * (1.0 + 4.0 + 16.0 + 64.0 + fresh[16384]["seconds"]) / 3600.0
    assert fresh[16384]["push_core_hours"] == round(whole_ladder, 2)
    assert climbed[16384]["push_core_hours"] == fresh[16384]["core_hours"] == fresh[16384]["core_hours_from_here"]
    assert fresh[65536]["push_core_hours"] > fresh[16384]["push_core_hours"]


def test_a_law_never_run_here_still_shows_its_four_automatic_rungs_and_nothing_priced_above():
    rows = push.cost(None, "law", found=[])["sizes"]
    assert [(row["n"], row["automatic"], row["run"], row["seconds"]) for row in rows] == [
        (64, True, False, None), (256, True, False, None), (1024, True, False, None), (4096, True, False, None)]


def test_a_pushed_law_s_seeds_are_its_climb_in_the_push_s_campaign_where_it_has_one():
    rows = [{"campaign_id": "10", "n": 64, "seed": seed, "status": "done", "tried": 1, "spent": 2.0, "started": None}
            for seed in range(3)]
    rows += [{"campaign_id": "P7", "n": 64, "seed": 0, "status": "leased", "tried": 0, "spent": 0.0,
              "started": "2026-12-02T17:00:00Z"}]
    rows += [{"campaign_id": "10", "n": 256, "seed": seed, "status": "done", "tried": 1, "spent": 6.0, "started": None}
             for seed in range(3)]
    from datetime import datetime, timezone
    now = datetime(2026, 12, 2, 17, 0, 30, tzinfo=timezone.utc)
    found = push.runs(rows, now=now, prefer="P7")
    by = {size["n"]: size for size in found["sizes"]}
    assert [seed["campaign"] for seed in by[64]["seeds"]] == ["P7"] and by[64]["seeds"][0]["state"] == push.RUNNING
    assert [seed["state"] for seed in by[256]["seeds"]] == [push.WHOLE] * 3, "a size the push has not reached keeps its own runs"
    assert found["climbing"] == [64] and found["push_campaign"] == "P7"
    assert push.runs(rows, now=now)["sizes"][0]["whole"], "with no push campaign named, the best run of each seed"


def test_a_seed_whose_chains_ended_is_probed_before_it_is_whole_with_what_is_left_and_an_end():
    from datetime import datetime, timezone
    now = datetime(2026, 12, 2, 18, 0, 0, tzinfo=timezone.utc)

    def row(seed, status, probe=None, wall=None, since=None, started=None, spent=0.0):
        return {"campaign_id": "10", "n": 65536, "seed": seed, "status": status, "tried": 1 if status == "done" else 0,
                "spent": spent, "started": started, "probe_status": probe, "probe_wall": wall, "probe_since": since}
    rows = [row(0, "done", "done", 50.0, spent=500.0), row(1, "done", "leased", since="2026-12-02T17:59:30Z", spent=520.0),
            row(2, "done", "queued", spent=540.0), row(3, "leased", started="2026-12-02T17:55:00Z")]
    found = push.runs(rows, now=now, probes={65536: 80.0})["sizes"][0]
    states = [seed["state"] for seed in found["seeds"]]
    assert states == [push.WHOLE, push.PROBING, push.TO_PROBE, push.RUNNING]
    by = {seed["seed"]: seed for seed in found["seeds"]}
    assert found["probe_seconds"] == 50.0, "a probe's time is its own seeds' where it has one, the price else"
    assert by[1]["probe_seconds"] == 30.0 and by[1]["probe_left_seconds"] == 20.0 and by[1]["left_seconds"] == 0.0
    assert by[2]["probe_left_seconds"] == 50.0 and by[2]["all_left_seconds"] == 50.0
    assert by[3]["seconds"] == 300.0 and by[3]["left_seconds"] == 220.0 and by[3]["all_left_seconds"] == 270.0, (
        "an evolving seed has its run left and then its probe")
    assert found["left_seconds"] == 270.0 and found["ends_utc"] == "2026-12-02T18:04:30Z"
    assert not found["whole"] and found["counts"] == {push.WHOLE: 1, push.PROBING: 1, push.TO_PROBE: 1, push.RUNNING: 1}
    done = push.runs([row(0, "done", "done", 50.0, spent=500.0)], now=now)["sizes"][0]
    assert done["whole"] and done["left_seconds"] is None


def test_three_more_seeds_are_an_action_of_the_law_page():
    from graph_scale_dynamics.operations import focus
    assert "more_seeds" in focus.DOS and push.MORE_SEEDS == 3


def test_more_seeds_are_as_many_as_fit_side_by_side_and_never_more_than_three():
    from graph_scale_dynamics.operations import push_reach
    host = {"total_bytes": 100 * 2 ** 30, "available_bytes": 96 * 2 ** 30, "reserve_bytes": 10 * 2 ** 30,
            "quarter_bytes": 25 * 2 ** 30}
    sizes = [{"n": 4096, "runs": 3, "peak_bytes": 2 ** 30, "seconds": 20.0},
             {"n": 16384, "runs": 3, "peak_bytes": 30 * 2 ** 30, "seconds": 90.0}]
    reach = push_reach.how_far(sizes, host, [4096, 16384, 65536])
    assert push.side_by_side(reach, 4096) == 3, "three fit side by side where a seed is small"
    assert push.side_by_side(reach, 16384) == 2 and min(push.MORE_SEEDS, push.side_by_side(reach, 16384)) == 2
    assert push.side_by_side(reach, 65536) == 0, "a size priced past the room fits none"
    assert push.side_by_side(reach, 1048576 * 64) is None, "a size the reading does not hold is not priced"
