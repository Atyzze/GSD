from __future__ import annotations

from graph_scale_dynamics.classes import reader
from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.operations import names


def _found(words: str) -> dict:
    return {"starts": {start: {} for start in C.ORDER}, "words": words}


def _numbered(monkeypatch, registry, conditions, first=None):
    monkeypatch.setattr(reader, "settled_words", lambda found: [found["words"]])
    return names.numbered_laws(registry, conditions, first)


def test_a_law_s_first_sighting_is_the_earliest_study_campaign_and_graph_it_was_seen_in():
    entry = {"seen": [{"code": "S178-C15-G7"}, {"code": "S177-C12-G1573"}, {"code": "S177-C12-G1574"},
                      {"code": "not a code"}, "nothing"]}
    assert names.first_known(entry) == (177, 12, 1573)
    assert names.first_known({"seen": [{"code": "S9-C1"}]}) is None and names.first_known(None) is None


def test_classes_take_their_numbers_in_the_order_their_laws_were_first_found(monkeypatch):
    conditions = {"aaaa": _found("tesseract dark"), "bbbb": _found("a line"), "cccc": _found("a line"),
                  "dddd": _found("kept")}
    first = {"aaaa": (178, 15, 7), "cccc": (177, 12, 1573), "bbbb": (177, 12, 1574)}
    numbers = _numbered(monkeypatch, names.empty(), conditions, first)
    assert numbers == {"cccc": 1, "bbbb": 1, "aaaa": 2, "dddd": 3}, (
        "the class first found is C1; a law no record saw comes after every law a record saw")
    assert _numbered(monkeypatch, names.empty(), conditions) == {"aaaa": 1, "bbbb": 2, "cccc": 2, "dddd": 3}, (
        "with no sightings the laws are taken in the order of their hashes, as before 1015")


def test_a_number_already_given_is_kept_whatever_was_found_first(monkeypatch):
    registry = names.empty()
    registry[names.NUMBERED] = {names.class_key(["kept"]): 1}
    conditions = {"aaaa": _found("a line"), "dddd": _found("kept")}
    numbers = _numbered(monkeypatch, registry, conditions, {"aaaa": (177, 1, 1), "dddd": (180, 1, 1)})
    assert numbers == {"aaaa": 2, "dddd": 1}
    partial = {"eeee": {"starts": {"empty": {}}, "words": "a line"}}
    assert _numbered(monkeypatch, names.empty(), partial, {"eeee": (177, 1, 1)}) == {}, "a law not read at every start"


def test_a_record_s_classes_are_numbered_before_any_law_of_it_is_read_again(monkeypatch):
    from graph_scale_dynamics.operations import dex_groups
    monkeypatch.setattr(reader, "settled_words", lambda found: [found["words"]])
    recorded = {"aaaa": _found("tesseract dark"), "bbbb": _found("a line"), "cccc": _found("kept")}
    first = {"aaaa": (187, 10, 1213), "bbbb": (176, 3, 28), "cccc": (177, 12, 1252)}
    read_here = {"aaaa": _found("another"), "cccc": _found("kept"), "eeee": _found("a line")}
    registry = names.empty()
    numbers = dex_groups.numbers_of(registry, recorded, read_here, first)
    assert numbers == {"cccc": 2, "eeee": 1, "aaaa": 4}, (
        "the record's three classes take 1 to 3 by when they were first found; a law read here takes its class's "
        "number, and a law that reads another word here a new one")
    assert len(registry[names.NUMBERED]) == 4 and names.class_number(registry, ["tesseract dark"]) == 3
    assert dex_groups.numbers_of(names.empty(), {}, read_here, {}) == {"aaaa": 1, "cccc": 2, "eeee": 3}, (
        "a folder with no record numbers its own laws as before")
