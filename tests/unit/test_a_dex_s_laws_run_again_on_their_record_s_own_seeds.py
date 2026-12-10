from __future__ import annotations

from graph_scale_dynamics.operations import recorded_seeds as S

LAW = "ab" * 32


def _row(n, seed, ran=True, law=LAW):
    return {"law": law, "n": n, "seed": seed, "ran": ran, "chain": "empty"}


def test_a_record_s_seeds_are_kept_size_by_size():
    rows = [_row(64, seed) for seed in (6, 7, 8)] + [_row(4096, seed) for seed in (3, 4, 5, 0, 1, 2)]
    rows += [_row(256, 9, ran=False), _row(256, None)]
    assert S.of_chains(rows) == {LAW: {"64": [6, 7, 8], "4096": [0, 1, 2, 3, 4, 5]}}


def test_a_rung_takes_the_record_s_own_seeds_and_the_campaign_s_only_where_the_record_ran_fewer():
    recorded = {LAW: {"64": [6, 7, 8], "256": [6, 7, 8], "1024": [0], "4096": [0, 1, 2, 3, 4, 5]}}
    assert S.for_rung(recorded, LAW, 64, 3, [0, 1, 2]) == [6, 7, 8], "study 190's dex ran every law on 6, 7 and 8"
    assert S.for_rung(recorded, LAW, 1024, 3, [0, 1, 2]) == [0, 1, 2], "one seed recorded: the campaign's fill the rung"
    assert S.for_rung(recorded, LAW, 4096, 3, [0, 1, 2]) == [0, 1, 2], "the lowest of the record's own first"
    assert S.for_rung(recorded, LAW, 16384, 3, [0, 1, 2]) == [6, 7, 8], (
        "a size the record never ran takes the seeds it ran at the most sizes")
    assert S.for_rung(recorded, "cd" * 32, 64, 3, [0, 1, 2]) is None, "a law the record does not hold keeps the campaign's"


def test_only_a_campaign_that_reads_a_record_again_takes_its_seeds():
    assert S.reads_a_record({"study_design": {"kind": "seed"}}), "the dex's own campaign"
    assert S.reads_a_record({"study_design": {"kind": "focus", "focus": {"part": "V"}}}), "the zones read again"
    assert not S.reads_a_record({"study_design": {"kind": "focus", "focus": {"part": "E"}}}), "the edges run other seeds"
    assert not S.reads_a_record({"study_design": {"kind": "blind"}})


def test_the_decision_store_buys_a_dex_law_s_rung_on_its_record_s_seeds(monkeypatch):
    from graph_scale_dynamics.db.decision_store import DecisionStore
    monkeypatch.setattr(S, "held", lambda _repo: {LAW: {"64": [6, 7, 8]}})
    seed_campaign = DecisionStore.__new__(DecisionStore)
    seed_campaign.repo, seed_campaign.spec = None, {"study_design": {"kind": "seed"}}
    assert seed_campaign.seeds_for(LAW, 64, 3) == [6, 7, 8]
    assert seed_campaign.seeds_for("cd" * 32, 64, 3) == [0, 1, 2]
    blind = DecisionStore.__new__(DecisionStore)
    blind.repo, blind.spec = None, {"study_design": {"kind": "blind", "first_seed": 9}}
    assert blind.seeds_for(LAW, 64, 3) == [9, 10, 11], "the blind draw keeps its design's seeds"
