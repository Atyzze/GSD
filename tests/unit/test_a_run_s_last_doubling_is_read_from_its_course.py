from __future__ import annotations

from graph_scale_dynamics.observability import doubling as D


def _chain(law: str, seed: int, edges: list[int], *, n: int = 4096, start: str = "empty", sweeps=(240, 480, 960),
           certified: bool = True, cap: bool = False, along=None, accepted=None, loops=None) -> dict:
    course = [{"edges": e, "sweeps": s} for e, s in zip(edges, sweeps[-len(edges):], strict=True)]
    for name, values in (("accepted", accepted), ("cycle_rank", loops)):
        for point, value in zip(course, values or (), strict=False):
            point[name] = value
    return {"candidate_id": law, "n": n, "seed": seed, "chain": start, "certified": certified, "held_back": False,
            "ended_at_cap": cap, "final_edges": edges[-1], "course": course, "along": along}


def test_a_cell_made_no_move_kept_its_count_was_rearranged_or_moved_over_its_last_doubling():
    rows = ([_chain("still", seed, [8192, 8192, 8192], accepted=[40, 40, 40], loops=[9, 9, 9]) for seed in (0, 1, 2)]
            + [_chain("kept", seed, [8192, 8192, 8192], accepted=[40, 40, 40 + seed], loops=[9, 9, 9]) for seed in (0, 1, 2)]
            + [_chain("rearranged", seed, [8192, 8192, 8192], accepted=[40, 50, 60], loops=[9, 9, 9 + seed]) for seed in (0, 1, 2)]
            + [_chain("unsaid", seed, [8192, 8192, 8192]) for seed in (0, 1, 2)]
            + [_chain("coarsening", seed, [9000 + seed, 8600 + seed, 8400 + seed]) for seed in (0, 1, 2)]
            + [_chain("noise", seed, [8200, end - step, end]) for seed, step, end in ((0, 3, 8200), (1, -2, 8230), (2, 0, 8170))])
    found = D.reading(rows)
    cells = {cell["law"]: cell for cell in found["most"]}
    assert found["cells"] == {"cells": 6, "no_move": 1, "count_unchanged": 4, "rearranged": 1, "same_way": 1, "past_its_seeds": 1}, (
        "a course that does not say how many moves were accepted is not said to have made none")
    assert found["by_size"]["4096"]["moves_a_node"] == 960
    moved = cells["coarsening"]
    assert moved["same_way"] and moved["past_its_seeds"] and not moved["count_unchanged"]
    assert abs(moved["moved"] - 2 * (-200) / 4096) < 1e-12, "the move is the mean degree at the end less at half the moves"
    assert abs(moved["moved_before"] - 2 * (-400) / 4096) < 1e-12, "and the doubling before it is read where it is on record"
    assert set(cells) == {"coarsening"}, "only a cell whose every seed moved the same way is named"


def test_only_a_certified_chain_off_the_cap_with_an_exact_doubling_to_its_end_counts():
    rows = ([_chain("uncertified", seed, [9000, 8000], certified=False) for seed in (0, 1, 2)]
            + [_chain("capped", seed, [9000, 8000], cap=True) for seed in (0, 1, 2)]
            + [_chain("cut", seed, [9000, 8000], sweeps=(480, 700)) for seed in (0, 1, 2)]
            + [_chain("two seeds", seed, [9000, 8000]) for seed in (0, 1)])
    stale = _chain("stale", 0, [9000, 8000])
    stale["final_edges"] = 7000
    assert D.last_doubling(stale) is None, "a course that does not end where its chain ended is not its last doubling"
    assert D.reading(rows + [stale])["cells"]["cells"] == 0


def test_a_probe_read_at_both_ends_of_the_doubling_is_compared_with_its_seeds():
    def along(first: float, last: float) -> list[dict]:
        blank = [None, None, False]
        return [{"sweeps": 480, "multiplier": 16, "d_V": [first, 0.02, True], "d_s": blank, "d_B": blank, "d_w": blank},
                {"sweeps": 960, "multiplier": 32, "d_V": [last, 0.02, True], "d_s": blank, "d_B": blank, "d_w": blank}]
    rows = [_chain("line", seed, [5000, 4990], along=along(1.40 + 0.01 * seed, 1.19 + 0.01 * seed)) for seed in (0, 1, 2)]
    small = [_chain("small", seed, [500, 499], n=256, along=along(1.4, 1.2)) for seed in (0, 1, 2)]
    found = D.reading(rows + small)["probes"]
    assert set(found) == {"d_V"} and found["d_V"]["cells"] == 1, "a probe is compared from 1,024 nodes up"
    assert found["d_V"]["past_its_seeds"] == 1 and found["d_V"]["by_a_tenth"] == 1
    assert abs(found["d_V"]["most"][0]["moved"] + 0.21) < 1e-9
    assert "read at both ends of the last doubling" in D.said(D.reading(rows))


def test_the_dex_carries_each_chain_s_course_and_its_write_counts_the_last_doubling():
    from graph_scale_dynamics.operations import dex
    rows = [_chain("coarsening", seed, [9000 + seed, 8600 + seed, 8400 + seed]) for seed in (0, 1, 2)]
    kept = [dex._chain(row, row["candidate_id"], "this folder", "science", "193") for row in rows]
    assert all(chain["course"] == row["course"] for chain, row in zip(kept, rows, strict=True)), (
        "a chain row of the dex keeps its course, so the dex alone can say whether a cell had settled")
    found = dex.doubling_of({"chains": kept + [dict(kept[0], course=None, along=None, law="other")]})
    assert found["cells"] == {"cells": 1, "no_move": 0, "count_unchanged": 0, "rearranged": 0, "same_way": 1, "past_its_seeds": 1}
    assert found["by_size"]["4096"]["same_way"] == 1 and found["most"][0]["law"] == "coarsening"
    assert dex.doubling_of({"chains": [dict(kept[0], course=None, along=None)]})["cells"] is None, (
        "a dex written before 1063 says it carries no course, and claims nothing")
