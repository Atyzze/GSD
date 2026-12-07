from __future__ import annotations

from graph_scale_dynamics.artifact_store import retention
from graph_scale_dynamics.operations import dex
from graph_scale_dynamics.operations import dex_history as DH
from graph_scale_dynamics.reporting import study_tables as T
from graph_scale_dynamics.scaleflow import certified

KEPT = {"full": "F", "empty": "E", "kept": "K", "a line": "L", "another": "A", "dark": "D"}


def test_a_run_s_compact_evidence_keeps_how_its_seed_ended():
    terminal = {"reason": "ceiling", "classification": "RELAXING_AT_CEILING", "passes_in_a_row": 0,
                "final_multiplier": 64, "wall_seconds": 12.0, "work": {"units": 5},
                "failures": [{"code": "NOT_AT_REST", "detail": "still improving"}]}
    kept = retention.kept_terminal(terminal)
    assert kept == {"reason": "ceiling", "classification": "RELAXING_AT_CEILING", "passes_in_a_row": 0,
                    "final_multiplier": 64, "failures": [{"code": "NOT_AT_REST"}]}
    assert retention.kept_terminal(None) is None and retention.COMPACT_SCHEMA in retention.COMPACT_SCHEMAS
    assert retention.compact_payload({"n": 64, "rung_terminal": terminal}, {})["rung_terminal"] == kept


def test_each_chain_row_says_whether_its_seed_is_certified_and_under_which_rule():
    assert T.seed_verdict({"rung_terminal": {"reason": "completed", "passes_in_a_row": 2}}) == {
        "seed_ended": "completed", "certified": True, "refused": None, "certified_under": certified.CONTRACT}
    refused = T.seed_verdict({"rung_terminal": {"reason": "ceiling", "failures": [{"code": "NOT_AT_REST"}]}})
    assert refused["certified"] is False and refused["refused"] == certified.NOT_AT_REST
    assert T.seed_verdict({}) == {"seed_ended": None, "certified": None, "refused": None, "certified_under": None}, (
        "a run from before 994 kept no end in its compact evidence: unknown, never called certified")
    assert {"recorded_utc", "seed_ended", "certified", "refused", "certified_under"} <= set(T.CHAIN_FIELDS)
    assert {"recorded_utc", "seed_ended", "certified", "refused", "certified_under"} <= set(dex.CHAIN_KEPT)


def test_a_verification_says_when_by_which_build_and_under_which_rule():
    check = dex._check("study 188's folder")
    assert check["rule"] == certified.CONTRACT and isinstance(check["build"], int) and check["at"].endswith("Z")


def _conditions(words: str) -> dict:
    names = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")
    back = {letter: word for word, letter in KEPT.items()}
    starts = {name: {"state": back[letter], "did": "a graph"} for name, letter in zip(names, words, strict=True)}
    return {"n": 4096, "starts": starts, "above": {"read": True, "n": 16384, "seeds": 1,
                                                   "states": {k: v["state"] for k, v in starts.items()}}}


def _row(law, n, chain, seed, utc, verdict):
    return {"law": law, "n": n, "chain": chain, "seed": seed, "ran": True, "recorded_utc": utc, "certified": verdict}


def test_the_history_is_a_tree_of_first_and_last_times_with_its_seeds_and_verifications():
    found = DH.tree({"made_utc": "2026-12-08T00:00:00Z", "chains": [
        _row("a", 4096, "empty", 0, "2026-12-07T10:00:00Z", True),
        _row("a", 4096, "empty", 1, "2026-12-07T12:00:00Z", True),
        _row("a", 4096, "given", 0, "2026-12-07T11:00:00Z", False),
        _row("b", 4096, "empty", 0, "2026-12-07T09:00:00Z", None),
        {"law": "a", "n": 4096, "chain": "square", "seed": 2, "ran": False, "recorded_utc": "2026-12-01T00:00:00Z"}],
        "laws": [{"law": "a", "conditions": _conditions("DDKKKKKK"),
                  "verified": [{"at": "2026-12-07T13:00:00Z", "agree": 3, "build": 994, "rule": certified.CONTRACT},
                               {"at": "2026-12-07T15:00:00Z", "agree": 1, "build": 995, "rule": certified.CONTRACT},
                               {"at": "2026-12-07T16:00:00Z", "agree": 0, "differ": 2}]},
                 {"law": "b", "conditions": _conditions("LLLLLLLL")}]})
    a = found["laws"]["a"]
    assert (a["first_utc"], a["last_utc"], a["runs"], a["seeds"], a["certified_seeds"]) == (
        "2026-12-07T10:00:00Z", "2026-12-07T12:00:00Z", 3, 2, 2), "a chain that never ran is no point of the tree"
    given = a["sizes"]["4096"]["starts"]["given"]
    assert (given["refused_seeds"], given["certified_seeds"]) == (1, 0)
    assert a["verified"] == {"times": 2, "first_verified_utc": "2026-12-07T13:00:00Z",
                             "last_verified_utc": "2026-12-07T15:00:00Z",
                             "by": [f"build 994 under {certified.CONTRACT}", f"build 995 under {certified.CONTRACT}"]}, (
        "a check that disagreed verified nothing")
    assert [held["class"] for held in found["classes"]] == [DH.class_of({"conditions": _conditions("LLLLLLLL")}),
                                                           DH.class_of({"conditions": _conditions("DDKKKKKK")})], (
        "the classes in the order they became known: b's first run came first")
    assert found["first_utc"] == "2026-12-07T09:00:00Z"
    assert DH.classes_in_order(found)[0][1:] == ["2026-12-07T09:00:00Z", 1]


def test_each_write_keeps_what_it_held_and_what_grew_since_the_one_before():
    first = DH.growth(None, {"laws": 10, "readings": 40, "zones": 2, "classes": 1, "chains": 300, "verified": 0},
                      utc="2026-12-07T10:00:00Z", path="dex_188_a.tar.zst")
    assert DH.since(first) is None
    second = DH.growth(first, {"laws": 14, "readings": 52, "zones": 3, "classes": 1, "chains": 420, "verified": 2},
                       utc="2026-12-07T11:00:00Z", path="dex_188_b.tar.zst")
    assert DH.since(second) == {"from_utc": "2026-12-07T10:00:00Z", "laws": 4, "readings": 12, "zones": 1,
                                "classes": 0, "chains": 120, "verified": 2}
    many = first
    for i in range(DH.KEPT_WRITES + 5):
        many = DH.growth(many, {"laws": i}, utc=f"t{i}", path="p")
    assert len(many) == DH.KEPT_WRITES and many[-1]["laws"] == DH.KEPT_WRITES + 4
