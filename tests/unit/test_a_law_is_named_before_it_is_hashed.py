from __future__ import annotations

from graph_scale_dynamics.operations import register

LAW = "5e555264" + "0" * 56


def test_a_whole_code_is_kept_and_a_hashed_one_gives_way_to_the_folder_s_name_then_to_any_whole_code():
    assert register.shown_name(LAW, "S176-C11-G43", ["S176-C11-G43"], {LAW: "S185-Z33-G0"}) == "S176-C11-G43"
    assert register.shown_name(LAW, "S178-C11-5e555264", ["S178-C11-5e555264"], {LAW: "S185-Z33-G0"}) == "S185-Z33-G0"
    assert register.shown_name(LAW, "S178-C11-5e555264", ["S178-C11-5e555264", "S180-C8-G12"], {}) == "S180-C8-G12"
    assert register.shown_name(LAW, None, ["S178-C11-5e555264"], {}) == "S178-C11-5e555264", "with nothing better, its code"
    assert register.shown_name(LAW, None, [], {}) is None
    assert register.whole_code("S185-Z33-G0") is False, "a zone name is not a campaign's code, and is only taken by name"


def test_the_register_read_now_takes_the_names_the_folder_has_given_since_it_was_written():
    row = {"law": LAW, "label": "S178-C11-5e555264", "codes": ["S178-C11-5e555264"]}
    stored = {"zones": [dict(row)], "unclassed": [], "classes": [{"zones": [dict(row)], "central": dict(row)}]}
    named = register.named_now(stored, {"names": {LAW: "S185-Z33-G0"}})
    assert named["zones"][0]["label"] == named["classes"][0]["zones"][0]["label"] == "S185-Z33-G0"
    assert named["classes"][0]["central"]["label"] == "S185-Z33-G0"
    assert register.named_now(None, {}) is None
    kept = register.named_now({"zones": [{"law": LAW, "label": "S182-C8-G94"}]}, {"names": {LAW: "S185-Z33-G0"}})
    assert kept["zones"][0]["label"] == "S182-C8-G94"


def test_a_law_known_only_by_hex_strings_wants_the_code_this_folder_gave_it_and_a_zone_name_does_not():
    assert register.hashed("S182-C5-8a9800ee") and not register.hashed("S182-C5-G12") and not register.hashed("S185-Z3-G0")
    assert register.hashed_only(["S182-C5-8a9800ee", "S181-C5-8a9800ee"]) and register.hashed_only([])
    assert not register.hashed_only(["S183-Z3-G0", "S184-Z2-G0"]), "a zone name is a name"
    assert not register.hashed_only(["S182-C5-8a9800ee", "S186-C5-G12"])
    assert register.first_named(["S182-C5-8a9800ee", "S186-C5-G12"]) == "S186-C5-G12"
    assert register.first_named(["S184-Z2-G0", "S185-C5-G265"]) == "S184-Z2-G0", "a name kept first stays first"
    assert register.first_named(["S182-C5-8a9800ee"]) == "S182-C5-8a9800ee" and register.first_named([], "8a9800ee") == "8a9800ee"
