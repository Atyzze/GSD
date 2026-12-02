from __future__ import annotations

from tests.unit import test_classes_are_found_by_what_the_instrument_cannot_tell_apart as T
from tests.unit import test_the_register_holds_zones_only_each_with_every_reading_by_its_size as RT


def _zones():
    flat = T._conditions(empty=("empty",), square=("kept", 2.0, 2.0, 2.0), bcc=("kept", 3.0, 3.0, None),
                         above={"empty": "empty", "square": "kept", "bcc": "kept"})
    full = T._conditions(empty=("full",), square=("full",), bcc=("full",),
                         above={"empty": "full", "square": "full", "bcc": "full"})
    conds = {"a": flat, "b": flat, "c": full}
    zones = [{"number": 1, "laws": ["a", "b"], "terms": ["x"]}, {"number": 2, "laws": ["c"], "terms": ["y"]}]
    return zones, conds


def test_an_outcome_and_a_class_keep_their_names_when_a_new_one_comes_first_by_rank():
    from graph_scale_dynamics.operations import names as N
    from graph_scale_dynamics.operations import universality as U
    zones, conds = _zones()
    registry = N.empty()
    before = U.found(zones, conds, registry)
    names_before = {entry["said"]: entry["name"] for entry in before["outcomes"]}
    classes_before = dict(before["zone_class"])
    assert all(name.startswith("O") and not name[1:].isdigit() for name in names_before.values()), (
        "an outcome is named from what it ends as and its exponents, not from its rank")
    assert all(name.startswith("K") and not name[1:].isdigit() for name in classes_before.values())
    many = T._conditions(empty=("empty",), square=("empty",), bcc=("empty",),
                         above={"empty": "empty", "square": "empty", "bcc": "empty"})
    grown = zones + [{"number": 3, "laws": [f"e{k}" for k in range(6)], "terms": ["z"]}]
    after = U.found(grown, dict(conds, **{f"e{k}": many for k in range(6)}), registry)
    names_after = {entry["said"]: entry["name"] for entry in after["outcomes"]}
    assert all(names_after[said] == name for said, name in names_before.items()), "the outcomes keep their names"
    assert {key: after["zone_class"][key] for key in classes_before} == classes_before, (
        "the zones' classes keep their names though a larger class now comes first by its laws")
    assert after["classes"][0]["laws"] == 6 and after["classes"][0]["name"] not in classes_before.values()
    ranked = U.found(grown, dict(conds, **{f"e{k}": many for k in range(6)}))
    assert ranked["classes"][0]["name"] == "K1" and ranked["zone_class"]["1"] == "K2", (
        "with no registry the names are ranks, as before 932: K1 would have become K2")
    again = N.empty()
    U.found(zones, conds, again)
    assert again[N.CLASS] == {key: value for key, value in registry[N.CLASS].items() if key in again[N.CLASS]}, (
        "the same outcomes give the same names in a folder that starts from nothing")


def test_a_zone_keeps_its_number_and_two_registers_written_apart_name_every_zone_alike():
    from graph_scale_dynamics.operations import names as N
    from graph_scale_dynamics.operations import register as R
    D, dex, state, law = RT._made()
    dex[N.KEY] = N.empty()
    first = R.of(dex, state, dex.get("zones_read_in"))
    numbers = {zone["key"]: zone["zone"] for zone in first["zones"]}
    assert sorted(numbers.values()) == list(range(1, len(numbers) + 1))
    state["dex_groups"]["zones"] = list(reversed(state["dex_groups"]["zones"]))
    second = R.of(dex, state, dex.get("zones_read_in"))
    assert {zone["key"]: zone["zone"] for zone in second["zones"]} == numbers, (
        "the zones come in another order and keep their numbers")
    assert {law: number for law, number in second["zone_of_law"].items()} == first["zone_of_law"]
    moved = N.merged(N.empty(), dex[N.KEY])
    assert moved[N.ZONE] == dex[N.KEY][N.ZONE]
    clash = N.merged(dex[N.KEY], {N.ZONE: {"class:another|x|y": 1}})
    assert clash[N.ZONE]["class:another|x|y"] == max(dex[N.KEY][N.ZONE].values()) + 1, (
        "a number another writer took for another zone is not taken twice")
    plain = R.of(dict(dex, **{N.KEY: None}), state, dex.get("zones_read_in"))
    assert [zone["zone"] for zone in plain["zones"]] == list(range(1, len(plain["zones"]) + 1))


def test_the_top_page_lists_every_class_with_its_zones_and_the_zones_no_class_holds_apart():
    from graph_scale_dynamics.operations import register as R
    rows = [{"zone": 1, "found": "Kaa", "laws": 3, "class": "keeps bcc", "status": R.MAPPED, "deepest": 4096,
             "recorded_to": 4096, "here_to": None, "central": True, "law": "l1", "verified": {"here": False}},
            {"zone": 2, "found": "Kaa", "laws": 2, "class": "keeps bcc", "status": R.MAPPED, "deepest": 65536,
             "recorded_to": 65536, "here_to": 16384, "central": True, "law": "l2", "verified": {"here": True}},
            {"zone": 3, "found": "Kbb", "laws": 1, "class": "keeps a lattice", "status": R.PARKED, "deepest": 1048576,
             "recorded_to": 1048576, "here_to": None, "central": False, "law": "l3", "verified": {}},
            {"zone": 4, "found": None, "laws": 1, "class": None, "status": R.ONE_READING, "deepest": 64,
             "recorded_to": 64, "here_to": None, "central": False, "law": "l4", "verified": {}}]
    classes, loose = R.by_class(rows, [{"name": "Kaa", "said": "a lattice kept", "reaches": ["O1"]},
                                       {"name": "Kbb", "said": "nothing left", "reaches": ["O2"]}])
    assert [entry["name"] for entry in classes] == ["Kaa", "Kbb"], "a parked class after the classes searched"
    first = classes[0]
    assert (first["laws"], first["deepest"], first["here_to"], first["verified"], first["mapped"]) == (5, 65536, 16384, 1, 2)
    assert first["central"]["law"] == "l2" and first["central"]["zone"] == 2, (
        "its central law is the deepest verified central among its zones")
    assert classes[1]["parked"] and classes[1]["central"] is None and [row["zone"] for row in loose] == [4]
