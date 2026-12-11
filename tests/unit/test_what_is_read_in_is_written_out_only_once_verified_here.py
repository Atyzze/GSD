from __future__ import annotations

from graph_scale_dynamics.operations import dex_export as X
from graph_scale_dynamics.operations import register

A, B, C, D = ("a" * 64, "b" * 64, "c" * 64, "d" * 64)
OWN = "study 188's folder"


def _imported() -> dict:
    return {"name": "dex_187.tar.zst", "kind": "dex",
            "laws": {law: {"law": law, "seen": [{"source": "dex_187.tar.zst", "score": 30}]} for law in (A, B, C)},
            "chains": [{"law": law, "n": 4096, "seed": seed, "run": f"r{law[0]}{seed}", "via": "dex_187.tar.zst"}
                       for law in (A, B, C) for seed in (1, 2)],
            "rungs": [{"law": law, "n": 4096} for law in (A, B, C)],
            "zones": [{"zone": 1, "laws": {A: {}, B: {}}}, {"zone": 2, "laws": {C: {}}}],
            "regions": [{"holders": [A]}, {"holders": [C]}],
            "lucky": [{"law": C}],
            "executions": {f"r{law[0]}{seed}": {"key": f"r{law[0]}{seed}"} for law in (A, B, C) for seed in (1, 2)}}


def _own() -> dict:
    return {"name": OWN, "kind": "folder",
            "laws": {B: {"law": B, "seen": [{"source": "dex_187.tar.zst", "score": 30}]},
                     C: {"law": C, "seen": [{"source": "dex_187.tar.zst", "score": 30}]},
                     D: {"law": D, "seen": [{"source": OWN, "score": 12}]}},
            "chains": [{"law": C, "n": 4096, "seed": 9}], "rungs": [{"law": C, "n": 4096}],
            "regions": [{"holders": [B, D]}], "lucky": []}


def test_only_laws_verified_here_cross_from_what_was_read_in_into_what_is_written():
    state = {register.KEY: {"verified": {A: {"how": register.WITHIN_TOLERANCE, "here": True},
                                         C: {"how": register.OTHERWISE, "here": False}}}}
    full = {"register": {"zones": [{"verified": {"here": False}, "laws": {A: {}, B: {}}}]}}
    differ = X.differing(state, {})
    keep = X.verified_laws(full, state, {}) - set(differ)
    assert differ == [C] and keep == {A}, "a law read here within the probes' tolerances is adopted; one apart is not"
    part = X.kept_part(_imported(), keep)
    assert set(part["laws"]) == {A} and {row["law"] for row in part["chains"] + part["rungs"]} == {A}
    assert [set(z["laws"]) for z in part["zones"]] == [{A}] and part["regions"] == [{"holders": [A]}]
    assert part["lucky"] == [] and set(part["executions"]) == {"ra1", "ra2"}, "only the runs of what is kept"
    own = X.kept_own(_own(), keep)
    assert set(own["laws"]) == {C, D}, "a seeded law with nothing of this folder's goes; one read here stays"
    assert own["laws"][C]["seen"] == [], "the record's sighting of a law read here apart from it is not carried"
    assert own["regions"] == [{"holders": [D]}]
    gone = X.held_back([_imported(), _own()], [part, own], differ)
    assert gone["laws"] == 1 and gone["law_ids"] == [B[:12]], "the law read here apart is written, as read here"
    assert gone["chains"] == 4 and gone["zones"] == 1 and gone["differ"] == [C[:12]] and gone["differ_count"] == 1
    said = X.words(gone)
    assert said[0].startswith("1 law read in and not verified here held back") and "4 chains" in said[0]
    assert said[1].startswith("1 law read here apart from the record")


def test_a_zone_verified_here_carries_every_law_of_it_and_a_counter_check_counts():
    full = {"register": {"zones": [{"verified": {"here": True}, "laws": {A: {}, B: {}}}]}}
    checks = {C: {"agree": 4, "differ": 0, "conflicts": 0}, D: {"agree": 1, "differ": 2}}
    assert X.verified_laws(full, {}, checks) == {A, B, C}
    assert X.differing({}, checks) == [D], "bits apart and no probe verdict here: not adopted"
    noted = {register.KEY: {"verified": {D: {"how": register.WITHIN_TOLERANCE, "here": True}}}}
    assert X.differing(noted, checks) == [], "bits apart but within the probes' tolerances: adopted"


def test_nothing_held_back_says_nothing():
    assert X.words(X.held_back([_imported()], [_imported()], [])) == []


def test_every_law_held_back_is_carried_with_its_spec_code_source_and_why():
    imported = _imported()
    imported["laws"][B]["spec"] = {"terms": [{"op": "ollivier_curvature"}]}
    imported["laws"][B]["codes"] = ["S176-C15-G7"]
    imported["held"] = [{"law": "e" * 64, "code": "S170-C1-G1", "spec": {"terms": []}, "from": "dex_170.tar.zst",
                         "why": "carried from the dex read in"},
                        {"law": A, "code": "S1", "spec": {}, "from": "dex_170.tar.zst", "why": "verified since"}]
    kept = [X.kept_part(imported, {A}), X.kept_own(_own(), {A})]
    gone = X.held_back([imported, _own()], kept, [], {B: "cannot run here: operator 'ollivier_curvature' is not "
                                                       "whitelisted for this campaign"})
    held = {one["law"]: one for one in gone["held"]}
    assert set(held) == {B, "e" * 64} and gone["laws"] == 2, (
        "a law held back here and one a dex read in carried as held back are both named; one written is not")
    assert held[B]["spec"] == {"terms": [{"op": "ollivier_curvature"}]} and held[B]["code"] == "S176-C15-G7"
    assert held[B]["from"] == "dex_187.tar.zst" and held[B]["why"].startswith("cannot run here: operator")
    assert held["e" * 64]["why"] == "carried from the dex read in", "a carried reason stays as it was given"
    plain = X.held_back([_imported(), _own()], [X.kept_part(_imported(), {A}), X.kept_own(_own(), {A})], [])
    assert plain["held"][0]["why"] == X.WHY and plain["held"][0]["spec"] is None
