from __future__ import annotations

from graph_scale_dynamics.operations import dex_changes as DC
from graph_scale_dynamics.operations import dex_groups as G
from graph_scale_dynamics.operations import focus, law_place


def _starts(**states) -> dict:
    names = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")
    out = {}
    for name in names:
        state = states.get(name, "dark")
        out[name] = {"state": state, "did": "untouched" if state == "kept" else "thinned",
                     "reads": {"kept": "its own", "another": "another", "a line": "a line"}.get(state, "nothing"),
                     "d": 2.0 if state in ("kept", "another") else None, "flags": []}
    return {"contract": "gsd-conditions-1", "n": 4096, "starts": out}


def test_a_row_shows_the_centre_searched_then_the_law_read_deepest_then_the_best_score():
    laws, codes = ["a", "b", "c"], {"a": "S178-C11-G820", "b": "S176-C11-G94", "c": "S176-C11-G37"}
    by_score = G.shown(laws, codes, {}, {"a": 4096, "b": 4096, "c": 4096}, {"a": 27, "b": 12, "c": 3})
    assert (by_score["law"], by_score["why"]) == ("a", "its best score") and by_score["order"] == ["a", "b", "c"]
    deeper = G.shown(laws, codes, {}, {"a": 4096, "b": 4096, "c": 65536}, {"a": 27, "b": 12, "c": 3})
    assert (deeper["law"], deeper["why"]) == ("c", "read to N=65,536, the deepest of its laws")
    assert deeper["order"] == ["c", "a", "b"] and deeper["read_to"] == 65536
    centre = G.shown(laws, codes, {"b": "the centre being searched now"}, {"c": 65536}, {"a": 27})
    assert (centre["law"], centre["code"], centre["why"]) == ("b", "S176-C11-G94", "the centre being searched now"), (
        "class 25 of study 182 showed S178-C11-G820 while the search stood on S176-C11-G94")
    assert centre["order"] == ["b", "c", "a"], "the centre, then the deepest, then the best score"
    assert G.shown(["z"], {}, {}, {}, {})["why"] == "its one law" and G.shown([], {}, {}, {}, {}) is None
    assert G.shown(["y", "x"], {"x": "B", "y": "A"}, {}, {}, {})["why"] == "the first of its laws by code"


def test_the_dex_page_s_reading_carries_what_each_zone_and_class_shows():
    state = {"study": "182", "current": {"law": "b", "search": {"stage": "edges"}, "stage": "neighbourhood"},
             "aside": [{"law": "d", "label": "S176-C11-G55", "search": {"stage": "confirming"}}],
             "zones": [{"centre": "e", "stage": "mapped", "members": [], "region": "Z1"}],
             "depths": {"c": {"deepest": 65536}, "x": {"deepest": None}},
             "dex_check": {"laws": {"a": {"sizes": [64, 4096], "score": 27}, "b": {"sizes": [4096], "score": 12},
                                    "c": {"sizes": [4096]}, "d": {"sizes": [4096]}, "e": {"sizes": [4096]}}},
             "dex_groups": {"contract": G.CONTRACT, "zones": [
                 {"number": 4, "class": 25, "laws": ["a", "b", "c"], "codes": {"a": "G820", "b": "G94", "c": "G37"}},
                 {"number": 5, "class": 25, "laws": ["d"], "codes": {"d": "G55"}},
                 {"number": 6, "class": 26, "laws": ["e", "f"], "codes": {"e": "G7", "f": "G8"}}],
                 "classes": [{"number": 25, "name": "changes square"}, {"number": 26, "name": "changes cubic"}]}}
    assert G.depths_known(state) == {"a": 4096, "b": 4096, "c": 65536, "d": 4096, "e": 4096}
    assert G.centres_of(state) == {"e": "the centre its zone was searched around",
                                   "d": "the centre whose edges are being read", "b": "the centre being searched now"}
    found = G.reading(state)
    zones = {zone["number"]: zone for zone in found["zones"]}
    assert zones[4]["show"]["law"] == "b" and zones[4]["status"] == G.SEARCHING
    assert zones[5]["status"] == G.SEARCHING and zones[5]["show"]["why"] == "the centre whose edges are being read", (
        "a zone whose search stepped aside is still being searched")
    assert zones[6]["status"] == G.SEARCHED and zones[6]["show"]["law"] == "e"
    classes = {entry["number"]: entry for entry in found["classes"]}
    assert classes[25]["show"]["order"] == ["b", "d", "c", "a"], "a class shows over all its zones: both centres first"
    assert classes[26]["show"]["why"] == "the centre its zone was searched around"
    assert state["dex_groups"]["classes"][0].get("show") is None, "the kept state is not written on by a reading"


def test_the_law_in_focus_says_its_candidate_zone_its_class_and_the_region_searched_again():
    state = {"dex_groups": {"zones": [{"number": 4, "class": 25, "name": "changes square and cubic, keeps bcc",
                                       "role": "changes", "parked": None, "laws": ["b"]}]}}
    summary = {"law": "b", "search": {"imported": {"study": "178", "region": "Z6"}, "class": {"name": "another name"}}}
    place = focus.placed(state, summary)["place"]
    assert place == {"zone": 4, "class": 25, "class_name": "changes square and cubic, keeps bcc", "role": "changes",
                     "region": "Z6", "region_study": "178",
                     "words": "zone 4 of the Dex and Top pages, class 25 (changes square and cubic, keeps bcc), "
                              "study 178's Z6, searched again"}
    found = dict(state["dex_groups"], found={"zone_class": {"4": "K3f9a1c"}})
    words = focus.placed({"dex_groups": found}, summary)["place"]["words"]
    assert words.startswith("zone 4 of the Dex and Top pages, class K3f9a1c (changes square and cubic, keeps bcc)"), (
        "932: a law names the class found for its zone, by its name that does not move")
    alone = focus.placed({}, {"law": "q", "search": {"class": {"name": "keeps bcc"}}})["place"]
    assert alone["zone"] is None and alone["words"] == "class: keeps bcc", "a law of no dex zone still says its class"
    assert focus.placed({}, None) is None
    one = {"aside": [{"label": "S176-C11-G55", "search": {"confirm_n": 16384}}]}
    assert focus.aside_words(one) == "; beside it S176-C11-G55 has its edges read at N=16,384"
    two = {"aside": one["aside"] + [{"label": "S176-C11-G7", "search": {"confirm_n": 16384}}]}
    assert focus.aside_words(two) == "; beside it S176-C11-G55, S176-C11-G7 have their edges read at N=16,384"
    assert focus.aside_words({}) == ""


def _dex(laws: dict, chains=(), regions=()) -> dict:
    return {"laws": [dict(entry, law=law) for law, entry in laws.items()], "chains": list(chains), "regions": list(regions)}


def test_two_dexes_are_compared_law_by_law_and_part_by_part():
    kept, changed = _starts(bcc="kept"), _starts(bcc="kept", square="another")
    before = DC.view(_dex({"a": {"codes": ["S176-C11-G94"], "spec": {"terms": []}, "verified": [], "seen": [{"s": 1}]},
                           "b": {"codes": ["S176-C11-G37"], "spec": {"terms": []}, "conditions": kept,
                                 "verified": [{"agree": 24, "differ": 0}]},
                           "gone": {"codes": ["S170-C1-G1"], "spec": {}}},
                          chains=[{"law": "a", "n": 4096}, {"law": "b", "n": 4096}, {"law": "b", "n": 64}]), name="dex_181")
    after = DC.view(_dex({"a": {"codes": ["S176-C11-G94"], "spec": {"terms": []}, "conditions": changed, "fingerprint": {"x": 1},
                                "verified": [{"agree": 24, "differ": 0}], "seen": [{"s": 1}, {"s": 2}]},
                          "b": {"codes": ["S176-C11-G37"], "spec": {"terms": []}, "conditions": changed,
                                "verified": [{"agree": 24, "differ": 0}, {"agree": 0, "differ": 3}]},
                          "new": {"codes": ["S182-C5-G1"], "spec": {"terms": []}}},
                         chains=[{"law": "a", "n": 4096}, {"law": "a", "n": 16384}, {"law": "b", "n": 4096},
                                 {"law": "new", "n": 65536}, {"law": "new", "n": 262144, "ran": False}],
                         regions=[{"name": "Z1", "study": "182", "zones": [{"centre": "a", "label": "S176-C11-G94",
                                                                             "stage": "mapped", "edges": {"x": {}}}]}]),
                    name="dex_182")
    assert before["laws"]["b"]["class"] == "keeps bcc" and before["laws"]["a"]["class"] is None
    assert after["laws"]["new"]["deepest"] == 65536, "a chain that did not run reads no size"
    found = DC.between(before, after)
    assert found["contract"] == DC.CONTRACT and found["since"] == "dex_181"
    assert (found["laws_new"], found["laws_gone"]) == (["S182-C5-G1"], ["S170-C1-G1"])
    assert found["read_deeper"] == [{"code": "S176-C11-G94", "from": 4096, "to": 16384}]
    assert found["class_changed"] == [{"code": "S176-C11-G37", "was": "keeps bcc", "now": after["laws"]["b"]["class"]},
                                      {"code": "S176-C11-G94", "was": None, "now": after["laws"]["a"]["class"]}]
    assert found["classed_first"] == 1 and found["verified_more"] == 1, "a check that differs verifies nothing"
    assert found["zones_new"] == ["S176-C11-G94"] and found["counts"]["zones"] == [0, 1]
    assert found["counts"]["laws"] == [3, 3] and found["counts"]["chains"] == [3, 5]
    assert found["bytes"]["conditions"][1] > found["bytes"]["conditions"][0] > 0 and "fingerprint" in found["bytes"]
    said = " | ".join(found["words"])
    for wanted in ("since dex_181: 3 laws then, 3 now (1 new, 1 gone); 0 zones then, 1 now; 3 chains then, 5 now",
                   "new laws: S182-C5-G1", "new zones around: S176-C11-G94",
                   "1 laws read to a larger size, the deepest S176-C11-G94 from 4,096 to 16,384",
                   "1 laws verified once more, chain by chain",
                   "1 laws classed for the first time, 1 moved to another class", "written compactly, went from"):
        assert wanted in said, (wanted, said)
    first = DC.between(None, after)
    assert first["since"] is None and "nothing was read in" in first["words"][0]
    assert DC.between(after, after)["words"] == ["since dex_182: 3 laws then, 3 now (0 new, 0 gone); 1 zones then, 1 now; "
                                                 "5 chains then, 5 now"], "nothing changed: one line"


def test_the_parts_read_in_are_viewed_as_one_dex_before_the_folder_adds_its_own():
    parts = [{"name": "dex_181", "laws": {"a": {"spec": {}, "codes": ["G1"], "seen": [{"s": 1}], "verified": []}},
              "chains": [{"law": "a", "n": 1024}], "rungs": [1, 2], "regions": [], "sources": [{}]},
             {"name": "study_180", "laws": {"a": {"spec": {}, "codes": ["G1", "H1"], "seen": [{"s": 2}],
                                                  "conditions": _starts(bcc="kept")},
                                            "b": {"spec": {}, "codes": ["G2"]}},
              "chains": [{"law": "a", "n": 4096}], "rungs": [3], "regions": [], "sources": [{}, {}]}]
    found = DC.view_of_parts(parts)
    assert found["name"] == "dex_181, study_180" and set(found["laws"]) == {"a", "b"}
    assert found["laws"]["a"]["codes"] == ["G1", "H1"] and found["laws"]["a"]["seen"] == 2
    assert found["laws"]["a"]["deepest"] == 4096 and found["laws"]["a"]["class"] == "keeps bcc"
    assert (found["rungs"], found["sources"], found["chains"]) == (3, 3, 2)
    assert DC.view_of_parts([]) is None, "nothing read in: the dex written is the folder's first"


def test_a_law_s_place_is_its_class_its_zone_s_ranges_and_where_its_push_stands():
    found = law_place.class_of(_starts(bcc="kept", square="another"))
    assert found["role"] == "changes" and found["parked"] is None and found["at_n"] == 4096
    assert [row[:2] for row in found["starts"]][2] == ["square", "another"] and len(found["starts"]) == 8
    keeper = law_place.class_of(_starts(bcc="kept"))
    assert keeper["name"] == "keeps bcc" and keeper["parked"].startswith("a lattice kept"), "a keeper says it is parked"
    assert law_place.class_of(None) is None
    zone = {"box": {"term 1 c0": {"path": ["terms", 0, "c0"], "from": 0.0115, "down": 0.325, "up": 0.55},
                    "term 2 c0": {"path": ["terms", 1, "c0"], "from": -5.9, "down": 0.0, "up": 0.0, "inessential": True}},
            "edges": {"term 1 c0 -": {"held": True}, "term 1 c0 +": {"held": False}}}
    ranges = law_place.ranges_of(zone)
    assert ranges[0]["low"] == 0.0115 * 0.675 and ranges[0]["high"] == 0.0115 * 1.55
    assert (ranges[0]["edge_down"], ranges[0]["edge_up"]) == (True, False) and ranges[1]["inessential"]
    state = {"events": [], "pushed": [{"law": "c", "of": "5", "label": "S182-C5-G1", "by": "zone S176-C11-G94",
                                       "until": 65536, "since": "2026-11-29T11:18:21Z"}],
             "pushed_done": [{"law": "d", "at_n": 1048576, "rule": "ceiling", "ended_utc": "2026-11-29T05:28:36Z"}]}
    assert law_place.pushed_of(state, "c") == {"listed": True, "to": 65536, "by": "zone S176-C11-G94",
                                               "since": "2026-11-29T11:18:21Z"}
    assert law_place.pushed_of(state, "d") == {"listed": False, "ended_at": 1048576, "rule": "ceiling",
                                               "ended_utc": "2026-11-29T05:28:36Z"}
    assert law_place.pushed_of(state, "e") is None
