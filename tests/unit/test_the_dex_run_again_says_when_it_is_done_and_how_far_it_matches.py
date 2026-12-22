from __future__ import annotations

from datetime import datetime, timezone

from graph_scale_dynamics.domain.campaign import StudyMembership
from graph_scale_dynamics.operations import dex_check, dex_groups, eta, focus, register

ROW = lambda cid, kind, study="194", status="active": {
    "campaign_id": cid, "status": status, "spec": {"name": "", "study_design": {"study": study, "kind": kind}}}


def test_home_takes_in_a_study_that_lists_its_laws_though_it_has_no_law_budget():
    rows = [ROW("1", "listed"), ROW("2", "focus"), ROW("3", "focus"), ROW("4", "seed"), ROW("5", "focus", "193")]
    assert StudyMembership.from_rows(rows).live_population() == ["1", "2", "3", "4"], (
        "1093: Home fell back to campaign 1 alone, whose laws wait for the dex, and showed nothing running")
    assert StudyMembership.from_rows([ROW("1", "listed", status="archived"), ROW("4", "seed")]).live_population() == []


def test_a_size_is_priced_by_what_its_seeds_took_here_once_enough_have_run_and_by_growth_or_the_record_before():
    sizes = [1024, 4096, 16384, 65536]
    each, guessed = eta.each_by_size(sizes, {1024: (10.0, 40), 4096: (40.0, 15), 16384: (30.0, 2)}, {16384: 100.0, 65536: 9000.0})
    assert guessed == [16384, 65536] and each[1024] == 10.0 and each[4096] == 40.0
    assert each[16384] == 40.0 * 4 ** eta.GROWTH, "two seeds are too few, and the record ran shorter than the growth says"
    assert each[65536] == 9000.0, "the record's time where it is the larger"
    small, _guessed = eta.each_by_size([64, 256, 65536], {64: (3.0, 40)}, {64: 0.5, 256: 1.0, 65536: 500.0})
    assert small == {64: 3.0, 256: 3.5, 65536: 502.5}, "a seed's fixed start-up is added once, not grown with N from the smallest size"
    assert eta.of_record({"a": {"64": 1.0, "256": 0.0}, "b": {"64": 3.0}}) == {64: 2.0}


def test_a_law_that_ended_has_no_seed_left_and_the_list_ends_after_the_dex(monkeypatch):
    cells = {("a", 64): {"done": 3}, ("a", 256): {"done": 1, "leased": 2}, ("b", 64): {"done": 3}}
    assert eta.seeds_left(["a", "b", "c"], [64, 256], 3, cells, {"b"}) == {64: 3, 256: 5}
    monkeypatch.setattr(eta, "timed", lambda _repo, _home: {64: (10.0, 20), 256: (100.0, 20)})
    monkeypatch.setattr(eta, "ended_laws", lambda _repo, campaign: {"b"} if campaign == "4" else set())
    monkeypatch.setattr(eta, "laws_of", lambda _repo, _campaign: ["x"])
    monkeypatch.setattr(eta, "workers_of", lambda _repo: 2)
    monkeypatch.setattr(dex_groups, "_cells", lambda _repo, _campaign: {})
    now = datetime(2026, 12, 16, 19, 0, tzinfo=timezone.utc)
    found = eta.read(None, home="4", laws=["a", "b", "c"], sizes=[64, 256], seeds=3, cells=cells, recorded={}, listed=["1"], now=now)
    assert found["dex_share"] == eta.share_done({64: 9, 256: 9}, {64: 3, 256: 5}, {}) == 0.4842, "6 of 9 runs at 64 and 4 of 9 at 256, each size by its work"
    assert found["dex_seconds"] == 530.0 and found["list_seconds"] == 330.0 and found["workers"] == 2
    assert found["dex_ends_utc"] == "2026-12-16T19:04:25Z" and found["list_ends_utc"] == "2026-12-16T19:07:10Z"


def test_a_law_is_compared_at_every_size_it_finishes_and_one_that_differs_is_named():
    sizes = [64, 256, 1024]
    assert dex_check.whole_to({64: {"done": 3}, 256: {"done": 3}}, sizes, 3) == 256
    assert dex_check.whole_to({64: {"done": 3, "queued": 1}, 256: {"done": 3}}, sizes, 3) is None
    check = {dex_check.SO_FAR: {"a": {"n": 256, "to": 256, "differ": 0}, "b": {"n": 1024, "to": 64, "differ": 0},
                                "c": {"n": 64, "to": None, "differ": 2}}}
    found = dex_check.run_so_far(check)
    assert found == {"laws": 3, "matching": 2, "differ": ["c"], "to": {"64": 3, "256": 2, "1024": 1}}
    assert dex_check.run_so_far({}) == {"laws": 0, "matching": 0, "differ": [], "to": {}}


def test_the_share_done_goes_by_the_record_s_times_so_it_never_goes_back_as_times_are_learned():
    record = {64: 1.0, 256: 3.0}
    assert eta.share_done({64: 10, 256: 10}, {64: 10, 256: 10}, record) == 0.0 and eta.share_done({64: 10, 256: 10}, {64: 0, 256: 10}, record) == 0.25
    assert eta.share_done({64: 10, 256: 10}, {64: 0, 256: 0}, record) == 1.0 and eta.share_done({}, {}, record) == 0.0


def test_a_class_on_top_says_how_many_of_its_laws_have_run_again_and_up_to_where(monkeypatch):
    laws = {letter: letter * 64 for letter in "abcde"}
    state = {"dex_check": {"so_far": {laws["a"]: {"n": 4096, "to": 4096, "differ": 0}, laws["b"]: {"n": 4096, "to": 64, "differ": 1}},
                           "laws": {laws["c"]: {"sizes": [64, 1024], "differ": 0, "verdict": "confirmed"}}}}
    monkeypatch.setattr(focus, "by_hand", lambda _state: True)
    monkeypatch.setattr(dex_check, "records", lambda _state: [{"laws": dict.fromkeys(laws.values())}])
    short = {letter: law[:register.MEMBER_LENGTH] for letter, law in laws.items()}
    found = {"zones": [{"members": [short["a"]]}], "unclassed": [{"members": [short["d"], "f" * 16]}],
             "classes": [{"zones": [{"members": [short["a"], short["b"]]}, {"members": [short["c"], short["e"]]}]}]}
    shown = register.with_progress(found, state)
    assert shown["classes"][0]["run_again"] == {"laws": 4, "n": 4096, "at": 2, "ended": 1, "matched_to": 4096, "differ": 1}
    assert shown["unclassed_run_again"] == {"laws": 1, "n": None, "at": 0, "ended": 0, "matched_to": None, "differ": 0}, (
        "a listed law is no law of the dex: it is not counted as one to run again")
    assert "members" not in shown["zones"][0] and "members" not in shown["classes"][0]["zones"][0]
    monkeypatch.setattr(focus, "by_hand", lambda _state: False)
    plain = register.with_progress({"classes": [{"zones": [{"members": [short["a"]]}]}]}, state)
    assert plain["classes"][0]["run_again"] is None, "a study that takes zones keeps its page as it was"
