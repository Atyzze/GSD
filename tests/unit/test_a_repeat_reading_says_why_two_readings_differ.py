from __future__ import annotations

from tools import repeat_reading as R

LAW = "law".ljust(64, "0")


def _reading(folder, campaign, seeds, d_s, n=1024, law=LAW):
    return {"law": law, "n": n, "folder": folder, "campaign_id": campaign, "seeds": seeds, "d_s": d_s}


def _chain(folder, campaign, seed, moves, *, start="empty", n=1024, law=LAW, again=(), seconds=1.0):
    return {"law": law, "n": n, "folder": folder, "campaign_id": campaign, "seed": seed, "chain": start,
            "moves": moves, "ran": True, "seconds": seconds, "again": list(again)}


def test_two_readings_on_other_seeds_are_two_runs_not_a_repeat():
    dex = {"rungs": [_reading("f1", "8", 3, 2.1), _reading("f1", "264", 1, 2.4)],
           "chains": [_chain("f1", "8", seed, 100) for seed in (1, 2, 3)] + [_chain("f1", "264", 1, 100)]}
    found = R.reading(dex)
    assert (found["repeated"], found["differ"], found["why"]) == (1, 1, {"another number of seeds": 1})
    assert not found["does_not_reproduce"]


def test_the_same_seeds_run_longer_is_another_run_length():
    dex = {"rungs": [_reading("f1", "8", 1, 2.1), _reading("f2", "9", 1, 2.3)],
           "chains": [_chain("f1", "8", 1, 100), _chain("f2", "9", 1, 400)]}
    assert R.reading(dex)["why"] == {"the same seeds, another run length": 1}


def test_a_chain_seen_again_counts_in_each_folder_it_was_seen_in():
    seen = [{"folder": "f2", "campaign_id": "9"}]
    dex = {"rungs": [_reading("f1", "8", 1, 2.1), _reading("f2", "9", 1, 2.3)],
           "chains": [_chain("f1", "8", 1, 100, again=seen)]}
    found = R.reading(dex)
    assert found["why"] == {"the same moves: does not reproduce": 1}
    assert found["does_not_reproduce"] == [{"law": LAW, "n": 1024, "campaigns": ["8", "9"]}]
    assert "does not reproduce: 1" in R.said(found)


def test_readings_that_agree_are_not_counted_and_untimed_chains_are():
    dex = {"rungs": [_reading("f1", "8", 1, 2.1), _reading("f2", "9", 1, 2.1)],
           "chains": [_chain("f1", "8", 1, 100), _chain("f2", "9", 1, 100, seconds=0.0)]}
    found = R.reading(dex)
    assert (found["repeated"], found["differ"], found["untimed"], found["ran"]) == (1, 0, 1, 2)
    assert found["untimed_by"] == [["9", 1024, 1]]
