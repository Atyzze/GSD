from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.research import proof_rehearsal as PR
from graph_scale_dynamics.research import study_compare as SC

A, B, C, D = ("a" * 64, "b" * 64, "c" * 64, "d" * 64)


def _conditions(numbers: dict) -> dict:
    return {"n": 4096, "numbers": numbers}


def _run(law: str, study: str, sweeps: int) -> dict:
    return {"law": law, "n": 4096, "seed": 0, "chain": "empty", "study": study, "source": f"study {study}'s folder",
            "sweeps_multiplier": sweeps, "ran": True}


def test_each_start_apart_is_given_the_cause_it_has_and_none_is_excused():
    held = {"square": {"mean_degree": [4.0, 0.01]}}
    moved = {"square": {"mean_degree": [4.2, 0.01]}}
    was = {"name": "dex_185_2026-12-04T07-55-10Z",
           "laws": {A: {"conditions": _conditions(held)},
                    B: {"conditions": _conditions({"square": {"mean_degree": [4.0, None]}})},
                    C: {"conditions": _conditions(held)},
                    D: {"conditions": _conditions(held)}},
           "rungs": [{"law": A, "n": 4096, "study": "185"}, {"law": B, "n": 4096, "study": "185"},
                     {"law": D, "n": 4096, "study": "185"}]}
    new = {"laws": {law: {"conditions": _conditions(moved)} for law in (A, B, C, D)},
           "chains": [_run(A, "186", 16), _run(A, "185", 128), _run(B, "186", 16), _run(B, "185", 16),
                      _run(C, "186", 16), _run(C, "182", 16), _run(D, "186", 16), _run(D, "185", 16)]}
    assert SC.study_of_dex(was) == "185"
    found = SC.numbers(new, was, new_study="186", own_study=SC.study_of_dex(was))
    causes = {row["law"]: row["cause"] for row in found["apart"]}
    assert causes == {A: SC.SHORTER, B: SC.ONE_SEED, C: SC.ANOTHER_RUN, D: SC.OTHERWISE}
    assert found["otherwise_count"] == 1 and found["causes"][SC.SHORTER] == {"laws": 1, "starts": 1}
    assert found["laws_by_cause"][SC.SHORTER] == [A], "every law of a cause is named, for the rehearsal's --law"
    whole = SC.judged({"P1": {"compared": 1, "apart_count": 0},
                       "P2": {"numbers": found, "rungs": {"compared": 0, "apart_count": 0}},
                       "P3": {"compared": 1, "apart_count": 0}, "P4": {"compared": 1, "apart_count": 0},
                       "P5": {"compared": 1, "centres_same": 1, "edges_further_count": 0}})
    assert whole["holds"]["P2"] is False, "a cause is said beside the verdict, and the criterion's verdict stands"
    plain = SC.numbers(new, was)
    assert {row["cause"] for row in plain["apart"]} == {SC.ONE_SEED, SC.OTHERWISE}, (
        "with no study named, no run is called shorter and no law another study's")


def _zone(centre: str, lo: float, hi: float, *, name: str = "keeps square", core=None, terms=None) -> dict:
    zone = {"class": {"name": name}, "centre": centre,
            "edges": {"term 1 c0 +": {"param": "term 1 c0", "sign": 1, "lo": lo, "hi": hi, "held": True}}}
    if core is not None:
        zone["core"] = list(core)
        zone["terms"] = sorted(core)
    if terms is not None:
        zone["terms"] = list(terms)
    return zone


def test_a_zone_the_new_study_mapped_is_read_against_the_old_study_s_own_first_then_its_dex():
    here = [_zone(A, 0.5, 0.75, core=["edge_count"]),
            _zone(B, 0.5, 0.75, name="keeps bcc", core=["wedge_count"]),
            _zone(C, 0.5, 0.75, name="keeps fcc", core=["square_count"]),
            _zone(D, 0.5, 0.75, name="makes a line", core=["triangle_count"])]
    bundle = [_zone(A, 0.5, 0.75, core=["edge_count"])]
    in_dex = [_zone(A, 5.0, 5.25, terms=["degree_anchor k=7", "edge_count"]),
              _zone(B, 0.5, 0.75, name="keeps bcc", terms=["degree_anchor k=3", "wedge_count"]),
              _zone("e" * 64, 0.5, 0.75, name="keeps fcc", terms=["square_count"])]
    found = SC.mapped(here, bundle, in_dex)
    assert found["matched_by_pool"] == [1, 2], "a zone the old bundle mapped is read against it before the dex"
    assert (found["compared"], found["centres_same"], found["edges_further_count"]) == (3, 2, 0)
    assert found["centres_apart"] == [{"class": "keeps fcc", "terms": ["square_count"], "here": C, "was": "e" * 64}]
    assert found["mapped_here_alone_count"] == 1 and found["mapped_here_alone"][0]["class"] == "makes a line"


def test_the_bundles_read_p5_on_the_zones_each_focus_mapped_with_the_old_dex_behind(tmp_path):
    def bundle(root: Path, zones: list[dict]) -> Path:
        root.mkdir(parents=True)
        (root / "focus.json").write_text(json.dumps({"zones": [dict(zone, stage="mapped") for zone in zones]}))
        return root
    new_root = bundle(tmp_path / "186", [_zone(A, 0.5, 0.75, core=["edge_count"]),
                                         _zone(B, 0.5, 0.75, name="keeps bcc", core=["wedge_count"])])
    was_root = bundle(tmp_path / "185", [_zone(A, 0.5, 0.75, core=["edge_count"])])
    dex = {"zones": [_zone(B, 0.5, 0.75, name="keeps bcc", terms=["wedge_count"])]}
    found = SC.zones_read(new_root, {"zones": []}, dex, was_root)
    assert (found["compared"], found["centres_same"], found["matched_by_pool"]) == (2, 2, [1, 1])
    assert "the old bundle's focus mapped, else the old dex's zone" in found["read_from"]
    only_dexes = SC.zones_read(tmp_path / "none", {"zones": dex["zones"]}, dex, None)
    assert only_dexes["read_from"] == "every zone both dexes hold" and only_dexes["compared"] == 1
    assert SC.zones_read(tmp_path / "none", {"zones": []}, None, None)["read"] is False


def test_the_rehearsal_runs_the_laws_it_is_named_and_says_which_it_cannot():
    usable = {A: {"source": "s"}, B: {"source": "s"}}
    assert PR.named_of(usable, ["aaaa", "ffff"]) == ([A], ["ffff"])
    assert PR.named_of(usable, ["a", "b"]) == ([A, B], [])
